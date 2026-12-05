"""Annotate the shared-camera scene using projected native world positions."""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
import argparse,json,textwrap
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];OUT=ROOT/'.local/renders/batch7'
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--draft',action='store_true');a=ap.parse_args();suffix='_draft' if a.draft else ''
 data=json.loads((HERE/('combined_lineup'+suffix+'.json')).read_text());raw=Image.open(OUT/('all_turrets_and_buildings_scale_lineup_raw'+suffix+'.png')).convert('RGBA')
 scale=raw.width/9600;header=round(180*scale);footer=round(115*scale)
 im=Image.new('RGB',(raw.width,raw.height+header+footer),(234,239,238));im.paste(raw,(0,header),raw);d=ImageDraw.Draw(im)
 font=lambda size:ImageFont.truetype(FONT,max(8,round(size*scale)))
 d.text((round(65*scale),round(30*scale)),'PHASE 3 / ALL TURRETS + ALL FACILITIES',font=font(53),fill=(24,39,48))
 d.text((round(65*scale),round(103*scale)),'BATCH 7 v3 + BATCH 8 v2   •   One scene, one orthographic camera. Every grid square = 1 RimWorld cell. No per-model resizing.',font=font(30),fill=(65,84,92))
 rows=['ROW 1  /  ALL 21 TURRET & SHIELD BINDINGS','ROW 2  /  ALL 18 FACILITY BINDINGS — ALL 17 MESHES / STATES']
 for title,(x,y) in zip(rows,data['row_banner_pixels']):d.text((x,y+header),title,font=font(31),fill=(38,57,68))
 for e in data['entries']:
  x,y=e['label_pixel'];y+=header;lx,ly=e['leader_pixel'];ly+=header
  if y>ly+round(25*scale):d.line((lx,ly,x,y-round(14*scale)),fill=(143,157,159),width=max(1,round(scale)))
  label=e['id']+'  '+e['label'];lines=textwrap.wrap(label,width=19,break_long_words=False,break_on_hyphens=False)
  lines.append(f"{e['size'][0]:g} × {e['size'][1]:g} cells")
  f=font(25)
  for j,line in enumerate(lines):
   bb=d.textbbox((0,0),line,font=f);tx=x-(bb[2]-bb[0])/2;ty=y+j*round(32*scale)
   d.rounded_rectangle((tx-round(7*scale),ty-round(3*scale),tx+bb[2]-bb[0]+round(7*scale),ty+round(30*scale)),radius=max(1,round(4*scale)),fill=(239,243,240))
   d.text((tx,ty),line,font=f,fill=(28,46,57))
 d.text((round(65*scale),im.height-round(83*scale)),'Shared appearances remain separate and labeled: player / cluster / scripted turrets, high / ability shields, radio / shield marrow, capsule and server states.',font=font(25),fill=(58,78,86))
 d.text((round(65*scale),im.height-round(44*scale)),'Native fit applied to the 3×3 AutoMortar (1.5×). Facilities retain their authored builtFor sizes, including 6×4 aircraft facility and 11×10 central recharger.',font=font(25),fill=(58,78,86))
 path=OUT/('all_turrets_and_buildings_scale_lineup'+suffix+'.png');im.save(path)
 print('COMBINED_COMPOSED',path,im.size)
if __name__=='__main__':main()
