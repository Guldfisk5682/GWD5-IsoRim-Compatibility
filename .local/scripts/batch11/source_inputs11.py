"""Resolve installed definition inheritance independently of our model manifest."""
from pathlib import Path
import sys,re,json,xml.etree.ElementTree as ET,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common11 import *

def main():
 sources=json.loads((HERE/'source_definitions.json').read_text())
 nodes=[ET.fromstring(r['xml']) for group in sources.values() for r in group]
 # Vanilla abstract definitions supply assembler/default building metadata.
 vanilla=Path('/mnt/h/Steam/steamapps/common/RimWorld/Data/Core/Defs/ThingDefs_Buildings')
 for f in ['Buildings_Base.xml','Buildings_Mech.xml']:nodes+=list(ET.parse(vanilla/f).getroot())
 parents={n.attrib['Name']:n for n in nodes if 'Name' in n.attrib}
 things={n.findtext('defName'):n for n in nodes if n.tag=='ThingDef' and n.find('defName') is not None}
 def get(n,path,default=None):
  v=n.find(path)
  if v is not None:return v.text
  parent=n.attrib.get('ParentName')
  return get(parents[parent],path,default) if parent in parents else default
 rows=[]
 for name in [*BINDINGS,*REUSE]:
  n=things[name];size=list(map(int,re.findall(r'\d+',get(n,'size','(1,1)'))))
  row=dict(thing=name,size=size,rotatable=get(n,'rotatable','true').lower()=='true',graphicClass=get(n,'graphicData/graphicClass'),texPath=get(n,'graphicData/texPath'),drawSize=get(n,'graphicData/drawSize'),drawRotated=get(n,'graphicData/drawRotated','true').lower()=='true')
  if name in BINDINGS:assert size==list(ASSETS[BINDINGS[name]][0]),(name,size)
  rows.append(row)
 (HERE/'source_inputs.json').write_text(json.dumps(rows,indent=2))
 equality={}
 for stem in ['Power/PrecisionArmouredBattery','QCWF_ShortWaveReceiver','QCWF_RooLeeAh']:
  from PIL import Image
  equality[stem]={face:hashlib.sha256(Image.open(TEX/(stem+'_'+face+'.png')).convert('RGBA').tobytes()).hexdigest() for face in ['north','east','south','west']}
 assert len(set(equality['QCWF_RooLeeAh'].values()))==1
 (HERE/'sprite_pixel_hashes.json').write_text(json.dumps(equality,indent=2))
 print('BATCH11_SOURCE_INPUTS',len(rows),'resolved installed ThingDefs; RooLeeAh cardinal sprites have identical pixels')
if __name__=='__main__':main()
