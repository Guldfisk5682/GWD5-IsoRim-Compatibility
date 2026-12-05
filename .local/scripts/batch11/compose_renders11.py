"""Readable side-by-side source/reference and world-scale review sheets."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common11 import *
from PIL import Image,ImageDraw,ImageFont
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
F=ImageFont.truetype(FONT,17);SM=ImageFont.truetype(FONT,13);TITLE=ImageFont.truetype(FONT,25)
BG=(37,45,53)
def paste(im,p,box,crop=False):
 x,y,w,h=box
 src=Image.open(p).convert('RGBA')
 if crop:src=src.crop(src.getchannel('A').point(lambda a:255 if a>10 else 0).getbbox())
 src.thumbnail((w,h),Image.Resampling.LANCZOS);im.paste(src,(x+(w-src.width)//2,y+(h-src.height)//2),src)
def sheet(name,keys,title):
 cw=290;rh=310;im=Image.new('RGB',(5*cw,len(keys)*rh+100),BG);d=ImageDraw.Draw(im)
 d.text((18,12),title,font=TITLE,fill='white')
 d.text((18,46),'Original meshes / Api 82 SmoothFigures + native hull / matte Kd / each row framed independently',font=F,fill=(174,195,207))
 for i,col in enumerate(['2D source','Hero','Top','Front (view from South)','Side (view from East)']):d.text((i*cw+12,76),col,font=F,fill='white')
 stats=json.loads((HERE/'verify_geometry.json').read_text())['assets']
 for j,key in enumerate(keys):
  y=100+j*rh;size,ref=ASSETS[key]
  label=key.replace('_',' ')+f'   {size[0]}x{size[1]}   {stats[key]["triangles"]:,} tris'
  d.rectangle((0,y,5*cw,y+29),fill=(49,61,69));d.text((10,y+5),label,font=F,fill='white')
  if ref:paste(im,TEX/(ref+'.png'),(10,y+40,cw-20,245),True)
  else:
   d.text((18,y+102),'Original vanilla-inspired',font=F,fill='white');d.text((18,y+130),'No proprietary mesh used',font=SM,fill=(174,195,207))
  for i,view in enumerate(['hero','top','front','side'],1):paste(im,OUT/(key+'_'+view+'.png'),(i*cw,y+30,cw,275))
 im.save(OUT/name)
def rotations():
 cw=350;rh=275;im=Image.new('RGB',(4*cw,3*(2*rh+44)+90),BG);d=ImageDraw.Draw(im)
 d.text((18,12),'Batch 11 / cardinal sprite and model comparison',font=TITLE,fill='white')
 d.text((18,48),'Fixed camera looking North; native yaw N=0 / E=90 / S=180 / W=270. Footprint turns with facing.',font=F,fill=(174,195,207))
 keys=['precision_battery','shortwave_receiver','rooleeah']
 for j,key in enumerate(keys):
  y=90+j*(2*rh+44);d.rectangle((0,y,4*cw,y+35),fill=(49,61,69));d.text((12,y+7),key.replace('_',' '),font=F,fill='white')
  stem=ASSETS[key][1].removesuffix('_north')
  for i,(face,yaw) in enumerate(zip(['north','east','south','west'],[0,90,180,270])):
   d.text((i*cw+12,y+38),face.upper()+f' / {yaw} deg',font=F,fill='white')
   paste(im,TEX/(stem+'_'+face+'.png'),(i*cw+30,y+65,cw-60,rh-50),True)
   paste(im,OUT/(key+f'_facing_{yaw}.png'),(i*cw,y+rh+34,cw,rh))
 im.save(OUT/'exp11_multidir_rotations.png')
def lineup():
 im=Image.open(OUT/'scale_lineup_raw.png').convert('RGB');d=ImageDraw.Draw(im)
 d.rectangle((0,0,2400,94),fill=BG)
 d.text((24,15),'Batch 11 / absolute world scale',font=TITLE,fill='white')
 d.text((24,53),'1 x 1 world-cell grid | same camera and scale for all models | colonist height 1.70 cells',font=F,fill=(185,206,215))
 for item in json.loads((HERE/'lineup_labels.json').read_text()):
  x,y=item['xy'];label=item['key'].replace('_',' ');size=item['size'];second='1.70 cells tall' if item['key']=='colonist' else f'{size[0]} x {size[1]}'
  b=d.textbbox((0,0),label,font=F);w=b[2]+16
  d.rectangle((x-w/2,y,x+w/2,y+43),fill=BG)
  d.text((x,y+2),label,font=F,fill='white',anchor='mt');d.text((x,y+23),second,font=SM,fill=(180,205,215),anchor='mt')
 im.save(OUT/'exp11_scale_lineup.png')
if __name__=='__main__':
 sheet('exp11_power_and_tech.png',list(ASSETS)[:8],'Batch 11 / power and technology')
 sheet('exp11_capsules_and_assemblers.png',list(ASSETS)[8:],'Batch 11 / deployment capsules and assemblers')
 rotations();lineup();print('BATCH11_COMPARISON_SHEETS_READY',OUT)
