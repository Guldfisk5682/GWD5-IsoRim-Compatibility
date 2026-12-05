"""Read installed Expansion art, masks and XML; write only Batch 10A evidence."""
from pathlib import Path
import json, hashlib, xml.etree.ElementTree as ET
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];OUT=ROOT/'.local/renders/batch10a'
MOD=Path('/mnt/h/Steam/steamapps/workshop/content/294100/3550578949');TEX=MOD/'Cont/Textures'
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',18)
rows=[];audit=[]
for key in ['KnightLegionary','PhoenixTesseron','GrenadierPikeman','LegionHermitCrab','BayonetHermitCrab','QCWF_PitTruck']:
 rows.append((key,[TEX/f'{key}_{v}.png' for v in ['south','east','north']]))
for key in ['KnightLegionary','PhoenixTesseron','GrenadierPikeman','LegionHermitCrab','BayonetHermitCrab']:
 rows.append((key+' Ancient',[next(TEX.glob(f'{key}Ancient_{v}*.png')) for v in ['south','east','north']]))
for key in ['KnightLegionary','PhoenixTesseron','GrenadierPikeman','LegionHermitCrab','BayonetHermitCrab','PitTruck']:
 rows.append((key+' R mask',[TEX/f'Mech_{key}_{v}.png' for v in ['south','east','north']]))
for key in ['QCWF_BLancer','QCWF_BLegionary','QCWF_BScyther','QCWF_BTesseron','QCWF_BApocriton']:
 rows.append((key,[TEX/f'{key}_{v}.png' for v in ['south','east','north']]))
w=['QCWFNailgun','PhoenixImpact','BigSniper','QCWF_ChargeLanceCannon','QCWF_IceAge','NeedleGun','miaomiaogongju']
for i in range(0,len(w),3):rows.append(('Weapons',[(TEX/'Things/Rangeweapon'/f'{x}.png') for x in w[i:i+3]]))
cane=Path('/mnt/h/Steam/steamapps/workshop/content/294100/3550544871/Cont/Textures/BlackCane.png')
if not cane.exists():
 cane=next(Path('/mnt/h/Steam/steamapps/workshop/content/294100/3550544871').rglob('BlackCane.png'),None)
if cane:rows.append(('QCWF_BlackCane',[cane]))
# Separate readable sheets: six targets and weapons; ancillary art all inspected as well.
def sheet(rows,path):
 im=Image.new('RGB',(1180,65+len(rows)*235),(29,34,40));d=ImageDraw.Draw(im);d.text((20,15),'Batch 10A | Installed Expansion art | South / East / North',font=F,fill='white')
 for i,(name,files) in enumerate(rows):
  y=65+i*235;d.text((12,y+12),name,font=F,fill=(216,225,234))
  for j,p in enumerate(files):
   if not p.exists():d.text((280+j*295,y+90),'MISSING '+p.name,font=F,fill='orange');continue
   a=Image.open(p).convert('RGBA');bbox=a.getbbox();audit.append(dict(file=str(p),size=a.size,bbox=bbox,sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
   if 'R mask' in name:
    r=a.getchannel('R');a=Image.merge('RGBA',(r,r,r,a.getchannel('A')))
   # Consistent transparent canvas, crop only extra whitespace.
   if bbox:a=a.crop(bbox)
   a.thumbnail((240,180),Image.Resampling.NEAREST);im.paste(a,(280+j*295+(240-a.width)//2,y+35+(180-a.height)//2),a)
   d.text((280+j*295,y+211),p.stem.replace('Things/Rangeweapon/',''),font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',12),fill=(170,190,200))
 im.save(path)
sheet(rows[:6]+rows[-4:],OUT/'ref_sheet.png')
sheet(rows[6:-4],OUT/'ref_ancient_masks_reuse.png')
xml=[]
for p in (MOD/'1.7/Cont/Defs').rglob('*.xml'):
 if any(s in p.name for s in ['KnightLegionary','PhoenixTesseron','GrenadierPikeman','March','PitTruck','BlackLancer','BlackLegionary','BlackScyther','BlackTesseron','BlackNotircopa','Notircopa','HermitCrab','BuildingDestroyer','BlackCane','LegionWeapons']):
  r=ET.parse(p).getroot();xml.append({'file':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'nodes':[{'type':n.tag,'defName':n.findtext('defName'),'name':n.get('Name'),'parent':n.get('ParentName'),'graphics':[ET.tostring(x,encoding='unicode') for x in n.findall('.//bodyGraphicData')+n.findall('graphicData')],'weaponTags':[x.text for x in n.findall('weaponTags/li')]} for n in r]})
(HERE/'reference_audit.json').write_text(json.dumps({'sprites':audit,'xml':xml,'masks_note':'No *m.png files; maskPath explicitly names Mech_*_{south,east,north}.png.','placeholder':'miaomiaogongju: 256x256 RGBA; all alpha=0'},indent=2))
print('Reference sheets saved',len(audit),'sprites inspected; cane',cane)
