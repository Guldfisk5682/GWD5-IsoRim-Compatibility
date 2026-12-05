"""Rebuild only Batch 5 assets and staged binding XML. Run using Blender -P."""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from kit import *
import build_torso,build_legs,build_turrets,build_corpse
import xml.etree.ElementTree as ET

TARGETS=[('Annihilator','Mech_Annihilator','annihilator_assembled',True),
 ('AnnihilatorCharge','Turret_Annihilator_Charge','turret_annihilator_charge',False),
 ('AnnihilatorArc','Turret_Annihilator_Arc','turret_annihilator_arc',False),
 ('AnnihilatorBlueprint','PlayerBuilding_Annihilator','annihilator_assembled',False),
 ('AnnihilatorCorpse','AnnihilatorCorpse','annihilator_corpse',False),
 ('AnnihilatorCorpseAncient','AnnihilatorCorpse_Ancient','annihilator_corpse_ancient',False)]

def xml():
    defs=ET.Element('Defs');patch=ET.Element('Patch')
    gate=ET.SubElement(patch,'Operation',Class='IsoRimPackGate.PatchOperation_IfIsoRimApi')
    ET.SubElement(gate,'minVersion').text='69'
    ops=ET.SubElement(ET.SubElement(gate,'apply',Class='PatchOperationSequence'),'operations')
    for suffix,thing,model,mech in TARGETS:
        d=ET.SubElement(defs,'IsoRim.ModelDef');dn='R3D_GWD5_'+suffix
        ET.SubElement(d,'defName').text=dn;ET.SubElement(d,'model').text='Models/'+model+'.obj'
        ET.SubElement(d,'scale').text='1'
        if mech: ET.SubElement(d,'mech').text='true'
        # North-authored geometry. All built things are nonrotatable and spawn North.
        if not mech: ET.SubElement(d,'rotation').text='0'
        op=ET.SubElement(ops,'li',Class='PatchOperationAdd')
        ET.SubElement(op,'xpath').text='/Defs/IsoRim.ModelDef[defName="'+dn+'"]'
        value=ET.SubElement(op,'value');ET.SubElement(value,'thingDef').text=thing
        ET.SubElement(value,'smoothShading').text='true'
    for name,root in [('GWD5_Models_batch5.xml',defs),('GWD5_Patches_batch5.xml',patch)]:
        ET.indent(root);ET.ElementTree(root).write(HERE/name,encoding='utf-8',xml_declaration=True)

def main():
    reset()
    # Immutable v2 pieces are imported for assembly only. Their delivered files
    # are never rewritten, including both palettes, damage variants and ruins.
    old=json.loads((HERE/'snapshot_v2/scripts/manifest_batch5.json').read_text())
    STATS.update(old['stats'])
    torso=preserved('annihilator_torso');damaged=preserved('annihilator_torso_dmg')
    arc=preserved('turret_annihilator_arc');charge=preserved('turret_annihilator_charge')
    joints=build_torso.radial_joints();legs,stumps=build_legs.build()
    for stem,o in [('annihilator_joints',joints)]+[(f'annihilator_leg_{k}',legs[k]) for k in ('lm','rm','lh','rh')]+[(f'annihilator_leg_{k}_dmg',stumps[k]) for k in ('lm','rm','lh','rh')]:export(o,stem)
    assembled=[clone(torso,'copy_torso'),clone(joints,'copy_joints')]
    assembled += [clone(o,'copy_'+k) for k,o in legs.items()]
    for key,pos in MOUNTS.items():
        assembled.append(clone(charge if key.endswith('f') else arc,'mounted_'+key,Matrix.Translation(Vector(pos))))
    whole=join('annihilator_assembled',assembled);export(whole,whole.name)
    bounds=STATS['annihilator_assembled']['bounds_blender']
    result={'axes':'Blender X east, Y north, Z up; exported OBJ X east, Y up, Z south; ObjLoader flips Z back to map North',
      'version':3,'world_anchored_legs':True,'pivots_blender':PIVOTS,
      'foot_centers_blender':{k:[(1 if k[0]=='l' else -1)*p[0],p[1],0] for key,p in FOOT_CENTERS.items() for k in (key,'r'+key[1])},
      'stance':'front forward/outward; middle lateral; hind rearward/outward',
      'middle_hind_bearing':'spherical gimbal radius 0.25 in new radial chassis C-cup radius 0.29; approved outer shoulder armor unchanged',
      'fold_axes_blender':AXES,'fold_axes_isorim':{k:[a[0],a[2],a[1]] for k,a in AXES.items()},
      'fold_degrees':FOLD_DEGREES,'fold_angles':FOLD_ANGLES,'socket_inner_radius':.29,'axle_radius':.25,
      'fixed_shoulders_in_torso':True,
      'pivots_isorim':{k:[p[0],p[2],p[1]] for k,p in PIVOTS.items()},
      'turret_mounts_blender':MOUNTS,'turret_mounts_isorim':{k:[p[0],p[2],p[1]] for k,p in MOUNTS.items()},
      'native_East_yaw':90,'custom_yaw':0,'model_scale':1,
      'stats':STATS,'live_triangles':STATS['annihilator_assembled']['triangles'],
      'world_dimensions':{k:bounds[axis][1]-bounds[axis][0] for k,axis in [('width','x'),('length','y_north'),('height','z_up')]},
      'model_dir':str(MODELS),'body':'Models/annihilator_assembled.obj','mtl':'annihilator_assembled.mtl','parts':[],
      'smoothShading':True,'preview':{'outline_mode':'isorim'}}
    (HERE/'manifest_batch5.json').write_text(json.dumps(result,indent=2))
    # Blender previews, the verifier and the shipped source share exact pivots.
    cs=HERE/'AnnihilatorRender.cs';source=cs.read_text()
    start=source.index('        // BEGIN_BATCH5_RIG');end=source.index('        // END_BATCH5_RIG',start)+len('        // END_BATCH5_RIG')
    lines=['        // BEGIN_BATCH5_RIG']
    for name,items in [('Pivots',[result['pivots_isorim'][k] for k in ('lf','rf','lm','rm','lh','rh')]),
                       ('FoldAxes',[result['fold_axes_isorim'][k] for k in ('lf','rf','lm','rm','lh','rh')]),
                       ('Mounts',[result['turret_mounts_isorim'][k] for k in ('lf','rf','lh','rh')])]:
        lines.append('        private static readonly Vector3[] '+name+' = {')
        lines.extend('            new Vector3('+','.join(f'{v:.7f}f' for v in p)+'),' for p in items)
        lines.append('        };')
    lines.append('        private static readonly float[] FoldDegrees = {'+','.join(f'{FOLD_ANGLES[k]:.1f}f' for k in ('lf','rf','lm','rm','lh','rh'))+'};')
    lines.append('        // END_BATCH5_RIG');cs.write_text(source[:start]+'\n'.join(lines)+source[end:])
    xml()
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'annihilator.blend'))
    print('BATCH5',json.dumps({k:result[k] for k in ('live_triangles','world_dimensions')}))

if __name__=='__main__':main()
