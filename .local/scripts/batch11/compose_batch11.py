"""Stage Api69 fragments, then append without rewriting any existing XML entry."""
from pathlib import Path
import sys,copy,xml.etree.ElementTree as ET
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common11 import *

def add(n,k,v):ET.SubElement(n,k).text=str(v)
def main():
 defs=ET.Element('Defs');patch=ET.Element('Patch')
 gate=ET.SubElement(patch,'Operation',Class='IsoRimPackGate.PatchOperation_IfIsoRimApi')
 add(gate,'minVersion',69);apply=ET.SubElement(gate,'apply',Class='PatchOperationSequence');ops=ET.SubElement(apply,'operations')
 base=ET.parse(ROOT/'Defs/GWD5_Models.xml').getroot()
 for thing,key in {**BINDINGS,**REUSE}.items():
  node=ET.SubElement(defs,'IsoRim.ModelDef');dn='R3D_GWD5_Exp11_'+thing;add(node,'defName',dn)
  if thing in REUSE:
   src=next(x for x in base if x.findtext('model')==f'Models/{key}.obj')
   # Copy only the static base's exact metadata; unfinished foundations have no topModel.
   for field in ['model','builtFor','rotation','ignoreRotation','surfaceHeight']:
    if src.find(field) is not None:node.append(copy.deepcopy(src.find(field)))
  else:
   add(node,'model',f'Models/{PREFIX}{key}.obj');add(node,'builtFor',str(ASSETS[key][0]))
   if key=='small_capsule_closed':add(node,'emptyModel',f'Models/{PREFIX}small_capsule_open.obj')
   if thing=='QCWF_ShieldGenerator':add(node,'scale','1')
   if thing=='QCWF_AbilityShieldProjector':add(node,'scale','0.7')
   add(node,'surfaceHeight','0.22' if key=='band_node' else '0')
   add(node,'rotation','0')
   # Matches MK3expand.Graphic_MechCapsuleNorth + drawRotated=false.
   if key.startswith('tyrant_capsule'):add(node,'ignoreRotation','true')
  op=ET.SubElement(ops,'li',Class='PatchOperationAdd');add(op,'xpath',f'/Defs/IsoRim.ModelDef[defName="{dn}"]')
  value=ET.SubElement(op,'value');add(value,'thingDef',thing);add(value,'smoothShading','true')
 for root,name in [(defs,'GWD5_Expanded_Models_11.xml'),(patch,'GWD5_Expanded_Patches_11.xml')]:
  ET.indent(root,space='  ');ET.ElementTree(root).write(HERE/name,encoding='utf-8',xml_declaration=True)
 for rel,backup,closing,elements,depth in [
  ('1.7/Expanded/Defs/GWD5_Expanded_Models.xml','original_defs.xml','</Defs>',defs,2),
  ('1.7/Expanded/Patches/GWD5_Expanded_Models.xml','original_patches.xml','</operations>',ops,8)]:
  p=ROOT/rel;b=HERE/backup
  if not b.exists():b.write_bytes(p.read_bytes())
  original=b.read_text();idx=original.rindex(closing)
  # Leave every original byte before the closing marker intact, including indentation.
  parts=[]
  for n in elements:
   n=copy.deepcopy(n);ET.indent(n,space='  ',level=depth//2);n.tail=None
   parts.append(' '*depth+ET.tostring(n,encoding='unicode'))
  p.write_text(original[:idx]+'<!-- Batch 11: remaining Expanded buildings -->\n'+'\n'.join(parts)+'\n'+' '*(depth-2)+original[idx:])
 print('BATCH11_XML_MERGED 28 + 26 = 54 defs and Api69 apply patch operations')
if __name__=='__main__':main()
