"""Write isolated staged Api 69 ModelDefs and bindings for all named targets."""
import sys
sys.dont_write_bytecode=True
import json
from pathlib import Path
import xml.etree.ElementTree as ET
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]

def entry(thing,base,size,top=None,height=0,ref=None,group='heavy'):
 return dict(thing=thing,defName='R3D_GWD5_'+thing,base='Models/'+base+'.obj',builtFor=[size,size],top='Models/'+top+'.obj' if top else None,topHeight=height,surfaceHeight=0,reference=ref,group=group)

def roster():
 e=[]
 for thing in ['Turret_GiantChargeBlaster','PlayerTurret_GiantChargeBlaster']:
  e.append(entry(thing,'turret_gwd5_giant_base_charge',4,'turret_gwd5_giant_top_charge',1.535,'GiantMechTurret/GiantMechTurret_Charge.png','giant'))
 e.append(entry('Turret_GiantChargeInferno','turret_gwd5_giant_base_inferno',4,'turret_gwd5_giant_top_inferno',1.535,'GiantMechTurret/GiantMechTurret_Inferno.png','giant'))
 for thing in ['Turret_GiantAutoMortar','Turret_GiantAutoMortar_Script']:
  e.append(entry(thing,'turret_gwd5_giant_base_mortar',5,'turret_gwd5_giant_top_mortar',1.815,'GiantMechTurret/GiantMortarTurret.png','giant'))
 e += [entry('PlayerTurret_EMPArtillery','turret_gwd5_emp_artillery_base',3,'turret_gwd5_emp_artillery_top',1.115,'EMPArtillery_Top.png'),
       entry('PlayerTurret_AntiAirMachineGun','turret_gwd5_aa_base',2,'turret_gwd5_aa_mg_top',.975,'AntiAirMachineGun.png'),
       entry('PlayerTurret_AntiAirRocketPod','turret_gwd5_aa_base',2,'turret_gwd5_aa_rocket_top',.975,'AntiAirRocketPod.png'),
       entry('PlayerTurret_ChargeSleetTurret','turret_gwd5_mech_base_2x2',2,'turret_gwd5_charge_sleet_top',.915,'ChargeSleetTurret_Top.png'),
       entry('PlayerTurret_RailgunTurret','turret_gwd5_mech_base_2x2',2,'turret_gwd5_railgun_top',.915,'RailgunTurret_Top.png'),
       entry('PlayerTurret_ArcTurret','turret_gwd5_mech_base_2x2',2,'turret_gwd5_arc_top',.915,'ArcThrower_Top.png')]
 for thing in ['Turret_LandingAutoMortar','PlayerTurret_LandingAutoMortar']:
  e.append(entry(thing,'turret_gwd5_landing_mortar_base',2,'turret_gwd5_mech_mortar_top',.875,'MortarMechLarge_Base.png'))
 e.append(entry('PlayerTurret_Broken','turret_gwd5_broken',2,ref='BrokenTurret.png'))
 e += [entry('PlayerTurret_AutoMiniTurret','turret_gwd5_mech_base_1x1',1,'turret_gwd5_mech_mini_top',.835,group='mech'),
       entry('PlayerTurret_AutoChargeBlaster','turret_gwd5_mech_base_2x2',2,'turret_gwd5_mech_charge_top',.915,group='mech'),
       entry('PlayerTurret_AutoInferno','turret_gwd5_mech_base_2x2',2,'turret_gwd5_mech_inferno_top',.915,group='mech'),
       # Native size=(3,3) / builtFor=(2,2) scales BOTH base and head by 1.5.
       entry('PlayerTurret_AutoMortar','turret_gwd5_mech_base_2x2',2,'turret_gwd5_mech_mortar_top',.915,group='mech')]
 for thing,stem in [('GD_FullAngelShieldProjector','high'),('GD_LowAngelShieldProjector','low'),('GD_AbilityShieldProjector','high')]:
  e.append(entry(thing,'shield_gwd5_'+stem+'_angle',1,group='mech'))
 references={'PlayerTurret_AutoMiniTurret':'vanilla/TurretMechMini_Top.png',
  'PlayerTurret_AutoChargeBlaster':'GiantMechTurret/GiantMechTurret_Charge.png',
  'PlayerTurret_AutoInferno':'GiantMechTurret/GiantMechTurret_Inferno.png',
  'PlayerTurret_AutoMortar':'GiantMechTurret/GiantMortarTurret.png'}
 for row in e:
  if row['thing'].startswith('GD_'):row['reference']='vanilla/BroadshieldProjector.png'
  elif row['thing'] in references:row['reference']=references[row['thing']]
 return e

def main():
 entries=roster();defs=ET.Element('Defs');patch=ET.Element('Patch')
 op=ET.SubElement(patch,'Operation',Class='IsoRimPackGate.PatchOperation_IfIsoRimApi');ET.SubElement(op,'minVersion').text='69'
 ops=ET.SubElement(ET.SubElement(op,'apply',Class='PatchOperationSequence'),'operations')
 for e in entries:
  d=ET.SubElement(defs,'IsoRim.ModelDef')
  for tag,val in [('defName',e['defName']),('model',e['base']),('builtFor',f"({e['builtFor'][0]}, {e['builtFor'][1]})"),('surfaceHeight','0')]:ET.SubElement(d,tag).text=val
  if e['top']:
   ET.SubElement(d,'topModel').text=e['top'];ET.SubElement(d,'topHeight').text=f"{e['topHeight']:.3f}"
  li=ET.SubElement(ops,'li',Class='PatchOperationAdd');ET.SubElement(li,'xpath').text=f'/Defs/IsoRim.ModelDef[defName="{e["defName"]}"]'
  value=ET.SubElement(li,'value');ET.SubElement(value,'thingDef').text=e['thing'];ET.SubElement(value,'smoothShading').text='true'
 for name,root in [('GWD5_Models_batch7.xml',defs),('GWD5_Patches_batch7.xml',patch)]:
  ET.indent(root,space='  ');ET.ElementTree(root).write(HERE/name,encoding='utf-8',xml_declaration=True)
 (HERE/'roster_batch7.json').write_text(json.dumps(entries,indent=2)+'\n')
 print(f'Staged {len(entries)} exact named ThingDefs (heading says 18; explicit list has 21).')
if __name__=='__main__':main()
