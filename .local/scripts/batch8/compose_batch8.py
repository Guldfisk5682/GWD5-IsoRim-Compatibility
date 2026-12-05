"""Staging only: compose Batch 8 defs and Api69 gated bindings, no shared writes."""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import *
import xml.etree.ElementTree as ET

def main():
 defs=ET.Element('Defs');patch=ET.Element('Patch');gate=ET.SubElement(patch,'Operation',{'Class':'IsoRimPackGate.PatchOperation_IfIsoRimApi'});ET.SubElement(gate,'minVersion').text='69';match=ET.SubElement(gate,'match',{'Class':'PatchOperationSequence'});ops=ET.SubElement(match,'operations')
 for thing,key in BINDINGS.items():
  node=ET.SubElement(defs,'IsoRim.ModelDef');dn='R3D_GWD5_'+thing
  ET.SubElement(node,'defName').text=dn;ET.SubElement(node,'model').text='Models/'+PREFIX+key+'.obj'
  size=next(size for k,size,ref,g in ASSETS if k==key);ET.SubElement(node,'builtFor').text=str(tuple(size));ET.SubElement(node,'surfaceHeight').text=f'{SURFACES[key]:.2f}'
  # Geometry is authored for North: native yaw N/E/S/W = 0/90/180/270.
  ET.SubElement(node,'rotation').text='0'
  op=ET.SubElement(ops,'li',{'Class':'PatchOperationAdd'});ET.SubElement(op,'xpath').text=f'/Defs/IsoRim.ModelDef[defName="{dn}"]';value=ET.SubElement(op,'value');ET.SubElement(value,'thingDef').text=thing;ET.SubElement(value,'smoothShading').text='true'
 for root,name in [(defs,'GWD5_Models_batch8.xml'),(patch,'GWD5_Patches_batch8.xml')]:
  ET.indent(root,space='  ');ET.ElementTree(root).write(HERE/name,encoding='utf-8',xml_declaration=True)
 print('BATCH8_STAGED',len(BINDINGS),'defs and bindings; no shared files changed')
if __name__=='__main__':main()
