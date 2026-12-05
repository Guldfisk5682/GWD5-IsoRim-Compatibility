"""Write the seven staged Api 69 bindings; never writes production XML."""
from pathlib import Path
import xml.etree.ElementTree as ET
HERE=Path(__file__).resolve().parent
TARGETS=[('Exostrider','GD_Exostrider','exostrider_hull'),
 ('ExostriderMain','Artillery_Exostrider','exostrider_cannon_main'),
 ('ExostriderSub','Artillery_Exostrider_Sub','exostrider_cannon_sub'),
 ('ExostriderCharge','Artillery_Exostrider_Charge','exostrider_cannon_charge'),
 ('PuzzlePillarTrue','PuzzlePillar_True','bldg_gwd5_puzzle_pillar'),
 ('PuzzlePillarFalse','PuzzlePillar_False','bldg_gwd5_puzzle_pillar'),
 ('PuzzlePillarCenter','PuzzlePillar_Center','bldg_gwd5_puzzle_pillar_lit')]

def main():
 defs=ET.Element('Defs');patch=ET.Element('Patch')
 gate=ET.SubElement(patch,'Operation',Class='IsoRimPackGate.PatchOperation_IfIsoRimApi');ET.SubElement(gate,'minVersion').text='69'
 ops=ET.SubElement(ET.SubElement(gate,'apply',Class='PatchOperationSequence'),'operations')
 for suffix,thing,stem in TARGETS:
  d=ET.SubElement(defs,'IsoRim.ModelDef');dn='R3D_GWD5_'+suffix
  ET.SubElement(d,'defName').text=dn;ET.SubElement(d,'model').text='Models/'+stem+'.obj';ET.SubElement(d,'scale').text='1'
  if thing=='GD_Exostrider':
   ET.SubElement(d,'builtFor').text='(9, 9)';ET.SubElement(d,'ignoreRotation').text='true'
   ET.SubElement(d,'topModel').text='Models/exostrider_cannon_main.obj';ET.SubElement(d,'topHeight').text='4.64'
   state=ET.SubElement(ET.SubElement(d,'byState'),'li');ET.SubElement(state,'state').text='gwd5_exostrider_wounded';ET.SubElement(state,'model').text='Models/exostrider_hull_wounded.obj'
  elif thing.startswith('PuzzlePillar'):
   ET.SubElement(d,'builtFor').text='(1, 1)';ET.SubElement(d,'ignoreRotation').text='true'
   state=ET.SubElement(ET.SubElement(d,'byState'),'li');ET.SubElement(state,'state').text='gwd5_puzzle_lit';ET.SubElement(state,'model').text='Models/bldg_gwd5_puzzle_pillar_lit.obj'
  else:
   ET.SubElement(d,'rotation').text='-18';ET.SubElement(d,'layFlat').text='true';ET.SubElement(d,'overArt').text='true'
  op=ET.SubElement(ops,'li',Class='PatchOperationAdd');ET.SubElement(op,'xpath').text='/Defs/IsoRim.ModelDef[defName="'+dn+'"]'
  value=ET.SubElement(op,'value');ET.SubElement(value,'thingDef').text=thing;ET.SubElement(value,'smoothShading').text='true'
 for name,node in [('GWD5_Models_batch9.xml',defs),('GWD5_Patches_batch9.xml',patch)]:
  ET.indent(node);ET.ElementTree(node).write(HERE/name,encoding='utf-8',xml_declaration=True)
 print('BATCH9_STAGED_XML: 7 explicit bindings, Api 69 gate')

if __name__=='__main__':main()
