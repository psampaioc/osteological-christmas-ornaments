#!/usr/bin/env python3
"""Compare archived and reinforced infant STL attachment renders."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parent
name='infant_cranium_13_months'
old=Image.open(R/'revisions/2026-12-05-v41-micro-eyelet/closeups'/f'{name}_attachment.png').convert('RGB')
new=Image.open(R/'renders/infant_reinforced'/f'{name}_attachment.png').convert('RGB')
def scaled(im,w=1400):return im.resize((w,round(im.height*w/im.width)),Image.Resampling.LANCZOS)
old,new=scaled(old),scaled(new);canvas=Image.new('RGB',(1400,old.height+new.height+80),'white');draw=ImageDraw.Draw(canvas);font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',24)
draw.text((12,8),'Infant cranium: previous v4.1 (top) and local reinforcement (bottom)',font=font,fill='#222')
canvas.paste(old,(0,40));canvas.paste(new,(0,40+old.height));out=R/'revisions/2026-12-05-infant-reinforcement/infant_attachment_before_after.png';out.parent.mkdir(parents=True,exist_ok=True);canvas.save(out)
