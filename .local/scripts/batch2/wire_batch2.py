"""Append Batch 2 XML nodes, preserving the original six node byte strings."""
from pathlib import Path
import json,xml.etree.ElementTree as ET
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
names=['black_'+s for s in ['militor','scyther','lancer','legionary','tesseron','apocriton']]+['weapon_high_charge_lance','weapon_needle_launcher_defence']+['floating_cannon_'+s for s in ['charge','emp','bomb','inferno']]
def xml(e,level):
    ET.indent(e,space='  ',level=level)
    return '  '*level+ET.tostring(e,encoding='unicode').rstrip()
def main():
    additions=[];bindings=[]
    for name in names:
        m=json.loads((HERE/f'manifest_{name}.json').read_text())
        dn=m.get('defName') or dict(weapon_high_charge_lance='R3D_GWD5_Gun_HighChargeLance',weapon_needle_launcher_defence='R3D_GWD5_Gun_NeedleLauncher_Defence')[name]
        td=m.get('thingDef') or dict(weapon_high_charge_lance='Gun_HighChargeLance',weapon_needle_launcher_defence='Gun_NeedleLauncher_Defence')[name]
        d=ET.Element('IsoRim.ModelDef');ET.SubElement(d,'defName').text=dn;ET.SubElement(d,'model').text=m['body']
        if name.startswith('black_'):
            ET.SubElement(d,'mech').text='true'
            if name in ('black_scyther','black_lancer','black_legionary','black_tesseron'):ET.SubElement(d,'scale').text='1.066667'
            if m.get('stride'):ET.SubElement(d,'stride').text=str(m['stride'])
            parts=ET.SubElement(d,'mechParts')
            for p in m['parts']:
                li=ET.SubElement(parts,'li')
                for key,value in p.items():
                    if isinstance(value,list):value='('+', '.join(f'{v:g}' for v in value)+')'
                    ET.SubElement(li,key).text=str(value)
        else:
            ET.SubElement(d,'rotation').text='-18';ET.SubElement(d,'layFlat').text='true'
        additions.append(xml(d,1))
        op=ET.Element('li',Class='PatchOperationAdd');ET.SubElement(op,'xpath').text=f'/Defs/IsoRim.ModelDef[defName="{dn}"]'
        value=ET.SubElement(op,'value');ET.SubElement(value,'thingDef').text=td;ET.SubElement(value,'smoothShading').text='true'
        bindings.append(xml(op,4))
    for path,tag,entries in [('Defs/GWD5_Models.xml','</Defs>',additions),('Patches/GWD5_Models.xml','      </operations>',bindings)]:
        before=(HERE/('baseline_'+path.replace('/','_'))).read_text()
        assert before.count(tag)==1
        after=before.replace(tag,'\n'+'\n'.join(entries)+'\n'+tag)
        ET.fromstring(after);(ROOT/path).write_text(after)
    print('APPENDED 12 defs and bindings; original six retained verbatim.')
if __name__=='__main__':main()
