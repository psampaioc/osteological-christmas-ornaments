#!/usr/bin/env python3
"""Side-by-side root closeups: preserved v4 vs refined v4.1 exports."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parent
out=R/'renders'/'v41_comparison';out.mkdir(parents=True,exist_ok=True)
for name in ('femur','sacrum','talus'):
 old=Image.open(R/'revisions'/'2026-12-04-v4-micro-eyelet'/'closeups'/f'{name}_attachment.png').convert('RGB')
 new=Image.open(R/'renders'/'v41_closeups'/f'{name}_attachment.png').convert('RGB')
 width=1400
 def scaled(im):
  height=round(im.height*width/im.width)
  return im.resize((width,height),Image.Resampling.LANCZOS)
 old,new=scaled(old),scaled(new);panel=Image.new('RGB',(width,old.height+new.height+90),'white');d=ImageDraw.Draw(panel)
 font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',24)
 d.text((12,8),f'{name}: v4 (2.4 mm, upper) vs v4.1 (2.0 mm, lower)',font=font,fill='#222222')
 panel.paste(old,(0,45));panel.paste(new,(0,45+old.height));panel.save(out/f'{name}_eyelet_v4_vs_v41.png')
