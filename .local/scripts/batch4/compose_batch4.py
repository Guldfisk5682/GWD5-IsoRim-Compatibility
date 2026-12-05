"""Reference-to-render review cards. Source renders remain full 512px PNGs."""
from pathlib import Path
import json
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];OUT=ROOT/'.local/renders/batch4';MECH=OUT/'cataphract_centipede'
BG=(27,31,37);TILE=(65,69,76);INK=(230,235,240);MUTED=(157,184,205);YELLOW=(223,235,54)
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
def font(n):return ImageFont.truetype(FONT,n)
def label(im,xy,text,n=18,color=INK):ImageDraw.Draw(im).text(xy,text,font=font(n),fill=color)
def tile(im,source,box,background=TILE):
 x,y,w,h=box
 image=source.copy() if isinstance(source,Image.Image) else Image.open(source)
 image=image.convert('RGBA');image.thumbnail((w,h),Image.Resampling.LANCZOS)
 layer=Image.new('RGBA',(w,h),background+(255,));layer.alpha_composite(image,((w-image.width)//2,(h-image.height)//2));im.paste(layer.convert('RGB'),(x,y))

def main():
 mf=json.loads((HERE/'manifest_cataphract_centipede.json').read_text())
 ref=Image.open(ROOT/'.local/refs/batch4/cataphract_centipede_ref.png')
 w=320;pad=16;width=6*w+7*pad
 im=Image.new('RGB',(width,2290),BG)
 revision=mf.get('revision','v2').upper()
 label(im,(pad,18),'CATAPHRACT CENTIPEDE  |  BATCH 4 / '+revision,30)
 label(im,(pad,61),'2D reference and exported 3D geometry  /  SOUTH - EAST - NORTH  /  unarmed views',18,MUTED)
 for c,name in enumerate(('2D SOUTH','2D EAST','2D NORTH','3D SOUTH','3D EAST','3D NORTH')):label(im,(pad+c*(w+pad),101),name,18)
 for row,(title,mode) in enumerate((('YOUNG / WILD','young'),('CONTROLLED / CYAN AT 0.5','faction'),('R-CHANNEL FACTION MASK','mask'),('ANCIENT / 100+ WITH STAGED AGE FIX','old'))):
  y=138+row*390;label(im,(pad,y),title,21,YELLOW if mode=='mask' else MUTED)
  for c,name in enumerate(('south','east','north')):
   crop=ref.crop((14+c*270,56+row*292,270+c*270,312+row*292))
   tile(im,crop,(pad+c*(w+pad),y+36,w,w),(0,0,0) if mode=='mask' else TILE)
   tile(im,MECH/f'{mode}_{name}.png',(pad+(c+3)*(w+pad),y+36,w,w),(0,0,0) if mode=='mask' else TILE)
 y=1718;detailw=(width-5*pad)//4
 for c,(title,name) in enumerate((('FY EQUIPPED','fy_mounted_iso'),('SR EQUIPPED','sr_mounted_iso'),('FACE + COMMAND BRIDGE','face_bridge_closeup'),('CLOSED / GROUNDED UNDERSIDE','underside'))):
  label(im,(pad+c*(detailw+pad),y),title,19,MUTED);tile(im,MECH/(name+'.png'),(pad+c*(detailw+pad),y+34,detailw,detailw-20))
 label(im,(pad,2250),'Blender 4.5.16  |  512 px / 32 samples / 4 threads  |  Api 82 + staged runtime preview; in-game visual review pending',17,MUTED)
 im.save(MECH/'review_comparison.png')

 width=1840;w=440;pad=16
 im=Image.new('RGB',(width,1168),BG);label(im,(pad,18),'CATAPHRACT ARSENAL  |  FY / SR',30)
 label(im,(pad,61),'V3 FY: four flush-mounted fuel cells and a straight rail. SR unchanged. Mounted copies retain their 1.15x factor.' if revision=='V3' else 'Approved standalone geometry preserved. Mounted copies use +15% uniform scale; standalone native +X / layFlat frame.',18,MUTED)
 for c,title in enumerate(('2D REFERENCE','3D FLAT SIDE','3D THREE-QUARTER','3D GROUND / DROPPED')):label(im,(pad+c*(w+pad),104),title,19)
 for row,kind in enumerate(('fy','sr')):
  y=144+row*478
  wm=json.loads((HERE/f'manifest_weapon_cataphract_{kind}.json').read_text())
  label(im,(pad,y),f'{kind.upper()}  /  {wm["total_triangles"]:,} TRIANGLES  /  drawSize 3.0',21,MUTED)
  r=Image.open(ROOT/f'.local/refs/batch4/cataphract_{kind}_ref.png').crop((16,34,400,418))
  tile(im,r,(pad,y+35,w,w))
  for c,view in enumerate(('side','iso','ground'),1):tile(im,OUT/f'weapon_{kind}_{view}.png',(pad+c*(w+pad),y+35,w,w))
 label(im,(pad,1130),'Closed manifold solids  |  Red thermal stacks + orange fuel drums  /  White accelerator rails + pale blue core',18,MUTED)
 im.save(OUT/'weapons_showcase.png')

 im=Image.new('RGB',(1440,1050),BG)
 label(im,(28,20),'CATAPHRACT CENTIPEDE / '+revision,40);label(im,(30,74),'GWD5 IsoRim Compatibility  /  Batch 4  /  drawSize 8.0  /  bodySize 12.8',21,MUTED)
 for c,kind in enumerate(('fy','sr')):
  tile(im,MECH/f'{kind}_mounted_iso.png',(28+c*706,126,678,660))
  label(im,(45+c*706,795),f'{kind.upper()} EQUIPPED  /  {mf["equipped_triangles"][kind.upper()]:,} TRIS',26,YELLOW)
 for row,text in enumerate(('13 exported OBJ parts / weapons  |  Closed meshes, outward normals, zero self intersections',
  'Both weapon variants: zero BVH overlaps across 360 yaw / recoil / lateral stress poses each',
  'Six paint-bearing armor parts  |  Untinted command bridge  |  Native lime / red / orange / blue glow',
  'Api 82 native load + proposed dual-slot selection verified  |  Staged for merge; no production DLL replaced')):
  label(im,(30,875+row*35),text,19,MUTED)
 im.save(OUT/'batch4_overview.png')
 if revision=='V3':
  print('COMPOSED v3 review_comparison.png, weapons_showcase.png, batch4_overview.png; accepted body views retained.');return
 # Keep the accepted v1 views next to v2 for the three requested polish areas.
 im=Image.new('RGB',(1072,1840),BG)
 label(im,(16,16),'BATCH 4 / SURGICAL V2 POLISH',28)
 label(im,(16,60),'V1 / ACCEPTED BASELINE',19,MUTED);label(im,(544,60),'V2 / REFINED CARAPACE',19,YELLOW)
 for row,(title,name) in enumerate((('FRONT COLLAR / CYAN CHEEK BANDS','faction_south'),('CONTINUOUS BACK ARCH / LOW SLOPED BRIDGE','young_east'),('ROUND TAIL / REAR PAINT PATCH','faction_north'))):
  y=106+row*568;label(im,(16,y),title,20,MUTED)
  tile(im,OUT/'v1_approved/cataphract_centipede'/f'{name}.png',(16,y+34,512,512))
  tile(im,MECH/f'{name}.png',(544,y+34,512,512))
 label(im,(16,1812),'Approved face, tail and standalone weapon files are byte-identical. Mounted copies: 1.15x.',17,MUTED)
 im.save(OUT/'v2_polish_before_after.png')
 print('COMPOSED review_comparison.png, weapons_showcase.png, batch4_overview.png')

if __name__=='__main__':main()
