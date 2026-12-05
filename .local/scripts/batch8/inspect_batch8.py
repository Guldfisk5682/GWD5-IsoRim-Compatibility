import sys
sys.dont_write_bytecode=True
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import xml.etree.ElementTree as ET
import json,hashlib
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[2]; OUT=ROOT/'.local/renders/batch8'
GWD=Path('/mnt/h/Steam/steamapps/workshop/content/294100/3550544871'); TEX=GWD/'Cont/Textures/Buildings'
TARGETS=['GD_BandNode','GD_CommunicationStation','CentralRecharger','GiantChargeEnhancer','GiantPlasmaEnhancer','GD_ShortWaveReceiver','LargeMechCapsule','LargeMechCapsule_Empty','MechAircraftFacility','GD_MechanicalContainer','PsychicRadio','PsychicShieldMarrow','PsychicSuppressionMarrow','PsychicBerserkMarrow','ArchoTrap_BoobyMine','MechServer_Normal','MechServer_True','MechServer_False']
paths=list((GWD/'1.7').rglob('*.xml'))+list(Path('/mnt/h/Steam/steamapps/common/RimWorld/Data').rglob('*.xml'))
named={};defs={}
for p in paths:
 try:r=ET.parse(p).getroot()
 except (ET.ParseError,UnicodeError):continue
 for e in r:
  if e.tag!='ThingDef':continue
  if e.get('Name'):named[e.get('Name')]=(p,e)
  if e.findtext('defName') in TARGETS:defs[e.findtext('defName')]=(p,e)
fields=['size','rotatable','interactionCellOffset','hasInteractionCell','thingClass','drawerType','defaultPlacingRot','graphicData','comps']
def chain(e):
 p=e.get('ParentName');return (chain(named[p][1]) if p in named else [])+[e]
def find(e,k):
 matches=[(a.find(k),a.get('Name') or a.findtext('defName')) for a in chain(e) if a.find(k) is not None]
 if k=='comps':
  result=[]
  for a,_ in matches:
   if a.get('Inherit','').lower()=='false':result=[]
   result.extend([ET.tostring(c,encoding='unicode').strip() for c in a])
  return result
 if matches:
  a,source=matches[-1];return {'value':(a.text or '').strip() if len(a)==0 else ET.tostring(a,encoding='unicode').strip(),'source':source}
 return None
result={}
for name in TARGETS:
 p,e=defs[name]; result[name]={'file':str(p),'chain':[a.get('Name') or a.findtext('defName') for a in chain(e)],**{k:find(e,k) for k in fields}}
 print(name,json.dumps(result[name],ensure_ascii=False))
(HERE/'ground_truth.json').write_text(json.dumps(result,indent=2))
refs=['GDBandNode','GD_MechbandDish','GD_CommunicationStation_north','GD_CommunicationStation_south','GD_CommunicationStation_west','AnnihilatorCharger','GiantMechTurret/GiantChargeEnhancer','GiantMechTurret/GiantPlasmaEnhancer','GiantMechTurret/ShortWaveReceiver','GiantMechTurret/ShortWaveReceiver_north','GiantMechTurret/ShortWaveReceiver_east','GiantMechTurret/ShortWaveReceiver_south','GiantMechTurret/ShortWaveReceiver_west','GiantMechTurret/MechanicalContainer','GiantMechTurret/ArchoBoobyMine','LargeMechCapsule','LargeMechCapsule_empty','AircraftFacility','PsychicRadio','PsychicSuppressionMarrow','PsychicBerserkMarrow']+[f'Fortress/Server_{s}{upper}' for s in ['normal','true','false'] for upper in ['', '_upper']]
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',14)
w,h=320,320; sheet=Image.new('RGB',(w*5,h*6),(30,35,43));d=ImageDraw.Draw(sheet)
for i,ref in enumerate(refs):
 p=TEX/(ref+'.png');im=Image.open(p).convert('RGBA');crop=im.getbbox();im=im.crop(crop);im.thumbnail((w-24,h-52));x=(i%5)*w;y=(i//5)*h
 d.rectangle((x+3,y+3,x+w-3,y+h-3),fill=(45,52,62),outline=(70,80,95));sheet.paste(im,(x+(w-im.width)//2,y+36+(h-48-im.height)//2),im)
 label=ref.split('/')[-1];d.text((x+10,y+10),label,font=font,fill=(228,234,241))
 d.text((x+10,y+h-22),f'{Image.open(p).size}  alpha crop {crop}',font=font,fill=(150,166,182))
sheet.save(OUT/'ref_sheet.png')
(HERE/'references.json').write_text(json.dumps({ref: {'path':str(TEX/(ref+'.png')),'sha256':hashlib.sha256((TEX/(ref+'.png')).read_bytes()).hexdigest()} for ref in refs},indent=2))
print('REFERENCE_SHEET',len(refs),'sprites',OUT/'ref_sheet.png')
