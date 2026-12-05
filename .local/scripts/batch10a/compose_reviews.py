from pathlib import Path
import json
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];OUT=ROOT/'.local/renders/batch10a';TEX=Path('/mnt/h/Steam/steamapps/workshop/content/294100/3550578949/Cont/Textures')
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
def font(n):return ImageFont.truetype(FONT,n)
def tile(im,p,box,sprite=False):
 if not p.exists():return
 a=Image.open(p).convert('RGBA')
 if sprite and a.getbbox():a=a.crop(a.getbbox())
 x,y,w,h=box;a.thumbnail((w,h),Image.Resampling.NEAREST if sprite else Image.Resampling.LANCZOS);im.paste(a,(x+(w-a.width)//2,y+(h-a.height)//2),a)
def comparison(keys,name):
 im=Image.new('RGB',(2240,80+len(keys)*380),(29,34,40));d=ImageDraw.Draw(im)
 d.text((24,16),'Batch 10A | Source sprites and exported 3D | South / East / North | Front / Side / Back / Hero',font=font(25),fill='white')
 for i,(key,tex,label) in enumerate(keys):
  y=80+i*380;d.text((24,y),label,font=font(22),fill='white')
  for j,v in enumerate(['south','east','north']):tile(im,TEX/f'{tex}_{v}.png',(20+j*220,y+45,205,280),True)
  for j,v in enumerate(['03_front','04_side_right','06_back','01_iso_front_right']):tile(im,OUT/key/(v+'.png'),(700+j*380,y+35,360,320))
  mf=json.loads((HERE/f'manifest_{key}.json').read_text());d.text((24,y+346),str(mf['total_triangles'])+' triangles | ivory ceramic / charcoal mechanics | Api 82 staged rig',font=font(17),fill=(162,188,201))
 im.save(OUT/name)
def main():
 comparison([('exp_knight','KnightLegionary','Knight Legionary'),('exp_phoenix','PhoenixTesseron','Phoenix Tesseron'),('exp_grenadier','GrenadierPikeman','Grenadier Pikeman')],'exp10a_walkers_comparison.png')
 comparison([('exp_hermit','LegionHermitCrab','Legion Hermit Crab + Construction variant'),('exp_bayonet','BayonetHermitCrab','Bayonet Hermit Crab'),('exp_pit_truck','QCWF_PitTruck','Pit Truck')],'exp10a_crabs_truck_comparison.png')
 im=Image.new('RGB',(1800,1700),(29,34,40));d=ImageDraw.Draw(im);d.text((24,18),'Batch 10A | Notircopa and bespoke Expansion weapons',font=font(26),fill='white')
 for j,v in enumerate(['south','east','north']):tile(im,OUT/'references'/('Apocriton_'+v+'.png'),(20+j*215,120,200,290),True)
 for j,v in enumerate(['03_front','04_side_right','01_iso_front_right']):tile(im,OUT/'exp_notircopa'/(v+'.png'),(680+j*370,85,350,420))
 count=json.loads((HERE/'manifest_exp_notircopa.json').read_text())['total_triangles']
 d.text((24,540),'Notircopa | vanilla Apocriton 2D / independent 3D | '+str(count)+' triangles',font=font(21),fill='white')
 for i,(k,tex) in enumerate([('nailgun','QCWFNailgun'),('deathrays','PhoenixImpact'),('big_sniper','BigSniper'),('ice_age','QCWF_IceAge')]):
  y=600+i*245;d.text((24,y),tex,font=font(21),fill='white');tile(im,TEX/'Things/Rangeweapon'/f'{tex}.png',(20,y+32,350,190),True)
  # Standalone muzzle +X: side view from -Y is the broad illustrated face.
  for j,v in enumerate(['03_front','06_back','01_iso_front_right']):tile(im,OUT/('exp_weapon_'+k)/(v+'.png'),(420+j*440,y+12,420,220))
 im.save(OUT/'exp10a_weapons_and_notircopa.png')
 if (OUT/'scale_lineup_raw.png').exists():
  raw=Image.open(OUT/'scale_lineup_raw.png').convert('RGB');line=Image.new('RGB',(2600,800),(29,34,40));line.paste(raw,(0,60));dd=ImageDraw.Draw(line);dd.text((24,18),'Batch 10A | Common cell scale | Grid = 1 cell | Colonist footprint 1x1, height 1.50 cells | Vanilla Lancer / Scyther reference models',font=font(24),fill='white')
  layout=json.loads((HERE/'lineup_layout.json').read_text())
  for item in layout['items']:
   x=int(item['projected_x']*2600);text=item['key'].replace('vanilla_','Vanilla ').replace('_',' ').title();w=dd.textbbox((0,0),text,font=font(20))[2];dd.text((x-w/2,730),text,font=font(20),fill='white')
  line.save(OUT/'exp10a_scale_lineup.png')
 # Every raw preview PNG appears, labelled and at readable review size.
 for p in sorted(HERE.glob('manifest_exp_*.json')):
  key=p.stem.removeprefix('manifest_');files=sorted((OUT/key).glob('*.png'))
  if not files:continue
  cols=4;h=60+((len(files)+cols-1)//cols)*320;sheet=Image.new('RGB',(1440,h),(29,34,40));dr=ImageDraw.Draw(sheet);dr.text((20,12),key+' | all generated previews',font=font(25),fill='white')
  for i,f in enumerate(files):
   x=(i%cols)*360;y=60+(i//cols)*320;tile(sheet,f,(x,y,360,284));dr.text((x+6,y+290),f.stem,font=font(14),fill=(201,214,220))
  sheet.save(OUT/(key+'_all_views.png'))
if __name__=='__main__':main()
