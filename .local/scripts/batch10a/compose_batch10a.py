"""Compose standalone staged Api >=69 XML. No shared XML or runtime writes."""
from pathlib import Path
import copy,json,xml.etree.ElementTree as ET
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
MODELS='GWD5_Expanded_Models_10a.xml';PATCHES='GWD5_Expanded_Patches_10a.xml'
def add(p,k,v):
 n=ET.SubElement(p,k)
 if isinstance(v,list):
  for x in v:add(n,'li',x)
 else:n.text=str(v)
 return n

def main():
 defs=ET.Element('Defs');patch=ET.Element('Patch');gate=ET.SubElement(patch,'Operation',Class='IsoRimPackGate.PatchOperation_IfIsoRimApi');add(gate,'minVersion',69);match=ET.SubElement(gate,'apply',Class='PatchOperationSequence');ops=add(match,'operations','')
 manifests=[json.loads(p.read_text()) for p in sorted(HERE.glob('manifest_exp_*.json'))]
 bindings=[]
 for mf in manifests:
  d=add(defs,'IsoRim.ModelDef','');add(d,'defName',mf['defName']);add(d,'model',mf['body'])
  if mf['centered_weapon']:
   add(d,'rotation',-18);add(d,'layFlat','true');add(d,'anyArt','true')
  else:
   add(d,'mech','true');add(d,'scale',1);add(d,'outlineMinSize',.025)
   if mf['factionMaterials']:add(d,'factionMaterials',mf['factionMaterials'])
   parts=add(d,'mechParts','')
   for p in mf['parts']:
    li=add(parts,'li','')
    for k,v in p.items():add(li,k,'('+', '.join(f'{x:g}' for x in v)+')' if k=='pivot' else v)
  bindings.append((mf['defName'],mf['thingDef']))
  if mf['thingDef']=='Mech_LegionHermitCrab':
   clone=copy.deepcopy(d);clone.find('defName').text='R3D_GWD5_Exp10A_ConstructionLegionHermitCrab';defs.append(clone);bindings.append((clone.findtext('defName'),'QCWF_ConstructionLegionHermitCrab'))
 # Already shipped geometry: clone XML only, preserving all original parent/pivot fields.
 original=ET.parse(ROOT/'Defs/GWD5_Models.xml').getroot()
 for family,td,scale in [('Scyther','Mech_BlackScyther_player',1.066667),('Lancer','Mech_BlackLancer_player',1.066667),('Legionary','Mech_BlackLegionary_player',.9333333),('Tesseron','Mech_BlackTesseron_player',.9333333),('Apocriton','Mech_BlackNotircopa',1)]:
  old=next(d for d in original if d.findtext('defName')=='R3D_GWD5_Black'+family);d=copy.deepcopy(old);name='R3D_GWD5_Exp10A_'+td;d.find('defName').text=name
  if d.find('scale') is None:add(d,'scale',scale)
  else:d.find('scale').text=str(scale)
  for p in d.findall('mechParts/li'):
   if p.findtext('motion')=='weapon':
    if family in ('Lancer','Legionary'):
     # Alias guns have identical approved art: unkeyed single slot supports both names.
     w=p.find('weapon')
     if w is not None:p.remove(w)
    # Tesseron keeps the single native slot; QCWF_IceAge mismatch uses its own 3D ModelDef at this mount.
   if family=='Apocriton' and p.findtext('model')=='Models/black_apocriton_cane.obj':
    p.find('motion').text='weapon';p.find('pivot').text='(0.55, 1, 0.39)';add(p,'weapon','QCWF_BlackCane')
  defs.append(d);bindings.append((name,td))
 for td,obj in [('QCWF_Gun_HighChargeLance','weapon_high_charge_lance'),('QCWF_NailgunBlack','weapon_needle_launcher_defence'),('QCWF_BlackCane','black_apocriton_cane')]:
  name='R3D_GWD5_Exp10A_'+td;d=add(defs,'IsoRim.ModelDef','');add(d,'defName',name);add(d,'model','Models/'+obj+'.obj');add(d,'rotation',-18);add(d,'layFlat','true');add(d,'anyArt','true');bindings.append((name,td))
 for name,thing in bindings:
  li=ET.SubElement(ops,'li',Class='PatchOperationAdd');add(li,'xpath',f'/Defs/IsoRim.ModelDef[defName="{name}"]');value=add(li,'value','');add(value,'thingDef',thing);add(value,'smoothShading','true')
 for x,f in [(defs,MODELS),(patch,PATCHES)]:
  ET.indent(x,space='  ');ET.ElementTree(x).write(HERE/f,encoding='utf-8',xml_declaration=True)
 print('STAGED',len(bindings),'explicit ModelDef bindings; geometry reuse stays in same RootDir')
if __name__=='__main__':main()
