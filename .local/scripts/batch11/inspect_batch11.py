"""Read-only source inventory, sprite atlas, and protected-file baseline."""
from pathlib import Path
import hashlib, json, subprocess, xml.etree.ElementTree as ET
from PIL import Image, ImageDraw, ImageFont

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
OUT=ROOT/'.local/renders/batch11'
EXP=Path('/mnt/h/Steam/steamapps/workshop/content/294100/3550578949')
TEX=EXP/'Cont/Textures/Things/Building'
OUT.mkdir(parents=True,exist_ok=True)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',15)
small=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',12)
files=sorted(TEX.rglob('*.png'))
sheet=Image.new('RGB',(1500,((len(files)+4)//5)*310),(38,44,51));d=ImageDraw.Draw(sheet)
refs=[]
for i,p in enumerate(files):
 im=Image.open(p).convert('RGBA');bb=im.getchannel('A').point(lambda a:255 if a>10 else 0).getbbox()
 refs.append(dict(path=str(p),size=list(im.size),alpha_bounds=bb))
 crop=im.crop(bb);crop.thumbnail((274,240),Image.Resampling.LANCZOS)
 x=(i%5)*300+(300-crop.width)//2;y=(i//5)*310+14
 sheet.paste(crop,(x,y),crop)
 name=p.stem
 # Preserve the full file stem over two lines.
 if len(name)>29:
  n=29;name=name[:n]+'\n'+name[n:]
 d.text(((i%5)*300+8,(i//5)*310+250),name,font=font,fill='white')
 d.text(((i%5)*300+8,(i//5)*310+292),f'{im.width}x{im.height} / bounds {bb}',font=small,fill=(170,190,198))
sheet.save(OUT/'ref_buildings_sheet.png')
(HERE/'references.json').write_text(json.dumps(refs,indent=2))
sources={}
names=['BandNode','ClusterConstruction','LegionMechAssemblers','March','MechCapsule','MechanicalContainer','PrecisionArmourPlate']
for n in names:
 p=EXP/f'1.7/Cont/Defs/ThingDefs_Buildings/Buildings_{n}.xml'
 tree=ET.parse(p)
 sources[p.name]=[dict(attrs=e.attrib,defName=e.findtext('defName'),xml=ET.tostring(e,encoding='unicode')) for e in tree.getroot()]
(HERE/'source_definitions.json').write_text(json.dumps(sources,indent=2))
for f,defs in sources.items():
 print(f)
 for e in defs:
  x=ET.fromstring(e['xml'])
  relevant={k:x.findtext(k) for k in ['defName','size','rotatable','thingClass','graphicData/texPath','graphicData/graphicClass','graphicData/drawSize','graphicData/drawRotated'] if x.find(k) is not None}
  print(e['attrs'],relevant)
baseline=HERE/'protected_baseline.json'
if not baseline.exists():
 tracked=subprocess.check_output(['git','ls-files','-z'],cwd=ROOT).decode().split('\0')
 baseline.write_text(json.dumps({p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in tracked if p and (ROOT/p).is_file()},indent=2))
print('REFERENCE_SHEET',len(files),OUT/'ref_buildings_sheet.png')
