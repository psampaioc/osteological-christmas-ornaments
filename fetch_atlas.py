#!/usr/bin/env python3
"""Acquire selected original BoneHub STLs; strict lookup, no guessed URLs."""
from pathlib import Path, PurePosixPath
from hashlib import sha256
from datetime import datetime, timezone
from urllib.parse import quote
import argparse, csv, json, re, shutil, sys
ROOT = Path(__file__).resolve().parent
REPO = 'BoneHub/visible-human-3d-models'
PREFIX = 'visible_human_3d_models/CT/Mesh/'
# Exact alternate labels confirmed in the pinned dataset README/tree.
EXPLICIT_PATHS = {
    '10': PREFIX+'01_Male/SKULL/SKULL_MANDIBLE.stl',
    '11': PREFIX+'01_Male/SKULL/SKULL_CRANIAL_MAXILLA.stl',
    '12': PREFIX+'01_Male/LOWER_EXTREMITY_LEFT/HIP_LEFT.stl',
}

def norm(s):
    return re.sub(r'[^A-Z0-9]', '', s.upper())

def match(row, paths):
    if row['id'] in EXPLICIT_PATHS:
        candidate=EXPLICIT_PATHS[row['id']]
        return [candidate] if candidate in paths else []
    prefix=PREFIX+row['subject']+'/'
    folder=norm(row['folder'])
    expected=norm(row['label'])
    side = 'LEFT' if folder.endswith('LEFT') else 'RIGHT' if folder.endswith('RIGHT') else ''
    tokens={expected}
    if side: tokens.update([expected+side, expected+side[0], side+expected, side[0]+expected])
    # Rib 1 requires side-specific label; do not choose arbitrary side.
    if row['id']=='14': tokens={expected+'LEFT',expected+'L','LEFT'+expected,'L'+expected}
    return [p for p in paths if p.startswith(prefix) and p.lower().endswith('.stl')
            and norm(PurePosixPath(p).parent.name)==folder and norm(PurePosixPath(p).stem) in tokens]

def main():
    from huggingface_hub import HfApi, hf_hub_download
    import trimesh
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--only', action='append', default=[], metavar='NAME',
                        help='acquire only this collection name (repeatable), e.g. --only femur')
    args=parser.parse_args()
    rows=list(csv.DictReader((ROOT/'collection.csv').open()))
    if args.only:
        wanted={x.strip().lower() for x in args.only}
        rows=[r for r in rows if r['name'].lower() in wanted]
        found={r['name'].lower() for r in rows}
        missing=wanted-found
        if missing: parser.error('unknown collection name(s): '+', '.join(sorted(missing)))
    qa=ROOT/'qa'; qa.mkdir(exist_ok=True)
    originals=ROOT/'input'/'originals'; originals.mkdir(exist_ok=True)
    api=HfApi(); rev=api.repo_info(REPO,repo_type='dataset').sha
    if not rev: raise RuntimeError('No pinned revision')
    paths=api.list_repo_files(REPO,repo_type='dataset',revision=rev)
    report={}
    for r in rows:
        if r['source']!='BoneHub': continue
        key=r['id']+'_'+r['name']; candidates=match(r,paths)
        if len(candidates)!=1:
            report[key]={'status':'BLOCKED','candidates':candidates,'reason':'exact label unresolved; check live file tree and explicitly map'}; continue
        p=candidates[0]
        try:
            src=Path(hf_hub_download(repo_id=REPO,filename=p,repo_type='dataset',revision=rev))
            dest=originals/(key+'.stl')
            h=sha256(src.read_bytes()).hexdigest()
            if dest.exists() and sha256(dest.read_bytes()).hexdigest()!=h: raise RuntimeError('Existing original differs; do not overwrite')
            if not dest.exists(): shutil.copyfile(src,dest)
            m=trimesh.load(dest,force='mesh')
            if len(m.faces)==0: raise ValueError('No triangles')
            report[key]={'status':'ACQUIRED_NOT_PRINT_VALIDATED','path':p,'url':f'https://huggingface.co/datasets/{REPO}/resolve/{rev}/{quote(p)}','sha256':h,'bytes':dest.stat().st_size,'revision':rev,'dimensions_native':m.extents.tolist(),'units':'mm; STL exported from CT segmentation in 3D Slicer physical coordinate space','license':'CC BY 4.0','license_evidence':'dataset README.md and repository card at this revision','license_url':f'https://huggingface.co/datasets/{REPO}/blob/{rev}/README.md','downloaded_utc':datetime.now(timezone.utc).isoformat()}
        except Exception as e: report[key]={'status':'BLOCKED','path':p,'reason':str(e)}
        print(key,report[key]['status'],flush=True)
    (qa/'acquisition.json').write_text(json.dumps(report,indent=2))
    return int(any(x['status']=='BLOCKED' for x in report.values()))
if __name__=='__main__': sys.exit(main())
