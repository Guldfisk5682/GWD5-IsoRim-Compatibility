"""Clean PIL contact sheets; source sprites are read from Workshop only."""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from compose_batch7 import roster
from reference_batch7 import GWD
from PIL import Image,ImageDraw,ImageFont
import json
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];OUT=ROOT/'.local/renders/batch7'
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
def font(size):return ImageFont.truetype(FONT,size)
def paste_fit(sheet,im,box,pad=15):
 im=im.convert('RGBA');bb=im.getbbox()
 if bb:im=im.crop(bb)
 x,y,w,h=box;factor=min((w-pad*2)/im.width,(h-pad*2)/im.height);im=im.resize((max(1,round(im.width*factor)),max(1,round(im.height*factor))),Image.Resampling.LANCZOS)
 sheet.paste(im,(int(x+(w-im.width)/2),int(y+(h-im.height)/2)),im)
def sheet(name,title,names,refs=True):
 lookup={e['thing']:e for e in roster()};cols=4 if refs else 3;cw=410;rh=420;head=115
 im=Image.new('RGB',(cw*cols,head+rh*len(names)),(224,230,233));d=ImageDraw.Draw(im)
 d.text((24,18),title,fill=(23,35,45),font=font(25))
 headers=['Original 2D / family','3D / TOP','3D / SIDE','3D / HERO'] if refs else ['3D / TOP','3D / SIDE','3D / HERO']
 for j,label in enumerate(headers):d.text((j*cw+24,70),label,fill=(70,88,102),font=font(18))
 for i,key in enumerate(names):
  e=lookup[key];y=head+i*rh
  label=key.replace('PlayerTurret_','').replace('Turret_','').replace('GD_','')
  actual=3 if key=='PlayerTurret_AutoMortar' else e['builtFor'][0]
  d.text((20,y+8),f'{label}   /   {actual}×{actual} cells',fill=(30,43,54),font=font(20))
  for j in range(cols):d.rounded_rectangle((j*cw+9,y+42,(j+1)*cw-9,y+rh-9),radius=8,fill=(245,246,242))
  if refs and e['reference']:
   paths=[e['reference']]
   base={'giant':'GiantMechTurret/GiantMechTurretBase'+('_Charge.png' if 'Blaster' in key else '_Inferno.png' if 'Inferno' in key else '.png')}.get(e['group'])
   if 'EMP' in key:base='EMPArtillery_base.png'
   if 'AntiAir' in key:base='AntiAirTurret_Base.png'
   if base:paths=[base]+paths
   if key=='PlayerTurret_AutoMiniTurret':paths=['vanilla/TurretMechMini_Base.png']+paths
   for k,p in enumerate(paths):
    source=OUT/'references'/Path(p).name if p.startswith('vanilla/') else GWD/'Cont/Textures/Buildings'/p
    paste_fit(im,Image.open(source),(12,y+48+k*(rh-60)/len(paths),cw-24,(rh-60)/len(paths)),12)
  for j,view in enumerate(['top','side','hero']):
   col=j+(1 if refs else 0)
   paste_fit(im,Image.open(OUT/(key+'_'+view+'.png')),(col*cw+10,y+47,cw-20,rh-60),6)
 im.save(OUT/name)
 return im
def main():
 sheet('turrets_giant_comparison.png','BATCH 7 v3 / GIANT MECH CLUSTER', ['Turret_GiantChargeBlaster','Turret_GiantChargeInferno','Turret_GiantAutoMortar'])
 heavy=['PlayerTurret_EMPArtillery','PlayerTurret_AntiAirMachineGun','PlayerTurret_AntiAirRocketPod','PlayerTurret_ChargeSleetTurret','PlayerTurret_RailgunTurret','PlayerTurret_ArcTurret','PlayerTurret_LandingAutoMortar','PlayerTurret_Broken']
 sheet('turrets_player_heavy_comparison.png','BATCH 7 v3 / PLAYER ARTILLERY & SPECIALISTS',heavy)
 sheet('turrets_mech_and_shields.png','BATCH 7 v3 / MECH TURRETS & VANILLA BROADSHIELDS',['PlayerTurret_AutoMiniTurret','PlayerTurret_AutoChargeBlaster','PlayerTurret_AutoInferno','PlayerTurret_AutoMortar','GD_FullAngelShieldProjector','GD_LowAngelShieldProjector'],True)
 raw=Image.open(OUT/'lineup_raw.png');im=Image.new('RGB',(3000,870),(237,241,241));d=ImageDraw.Draw(im)
 d.text((35,20),'BATCH 7 v3 / 1:1 CELL SCALE LINEUP',font=font(32),fill=(24,38,50));d.text((35,65),'One shared camera and world scale. Each grid square = 1 RimWorld cell. Barrels aim +X.',font=font(22),fill=(70,90,100))
 im.paste(raw,(0,105),raw)
 labels=['Mini / 1×1','Shield / 1×1','AA / 2×2','Railgun / 2×2','Arc / 2×2','EMP / 3×3','Giant charge / 4×4','Giant inferno / 4×4','Siege mortar / 5×5']
 coords=json.loads((HERE/'lineup_labels.json').read_text());width=sum(q['width']+1 for q in coords)*.99
 for label,q in zip(labels,coords):
  x=1500+q['world_x']/width*3000;bb=d.textbbox((0,0),label,font=font(20));d.text((x-(bb[2]-bb[0])/2,816),label,font=font(20),fill=(25,40,50))
 im.save(OUT/'turrets_scale_lineup.png')
 print('Wrote four final contact sheets.')
if __name__=='__main__':main()
