"""Emit the six ModelDefs and their Api 69-gated binding patches."""
import json
from pathlib import Path
import xml.etree.ElementTree as ET
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[2]
MECHS=[('marine_lancer','R3D_GWD5_MarineLancer','Mech_MarineLancer'),
       ('recon_scyther','R3D_GWD5_ReconScyther','Mech_ReconScyther'),
       ('centipede_sword','R3D_GWD5_CentipedeSword','Mech_CentipedeSword')]
WEAPONS=[('weapon_marine_charge_lance','R3D_GWD5_Gun_MarineChargeLance','Gun_MarineChargeLance'),
         ('weapon_marine_psy_lance','R3D_GWD5_Gun_MarinePsyLance','Gun_MarinePsyLance'),
         ('weapon_heavy_plasma_sword','R3D_GWD5_HeavyPlasmaSword','HeavyPlasmaSword')]

def sub(parent,key,value): return ET.SubElement(parent,key).__setattr__('text',str(value))
def vector(v): return '('+', '.join(f'{a:.4f}'.rstrip('0').rstrip('.') or '0' for a in v)+')'
def main():
    defs=ET.Element('Defs'); patch=ET.Element('Patch')
    gate=ET.SubElement(patch,'Operation',{'Class':'IsoRimPackGate.PatchOperation_IfIsoRimApi'})
    sub(gate,'minVersion',69); apply=ET.SubElement(gate,'apply',{'Class':'PatchOperationSequence'}); ops=ET.SubElement(apply,'operations')
    for stem,dn,td in MECHS+WEAPONS:
        m=json.loads((HERE/('manifest_'+stem+'.json')).read_text())
        d=ET.SubElement(defs,'IsoRim.ModelDef'); sub(d,'defName',dn); sub(d,'model',m['body'])
        if (stem,dn,td) in MECHS:
            sub(d,'mech','true')
            if stem=='centipede_sword': sub(d,'stride','0.7')
            fac=ET.SubElement(d,'factionMaterials')
            for f in m['factionMaterials']: sub(fac,'li',f)
            pp=ET.SubElement(d,'mechParts')
            for p in m['parts']:
                li=ET.SubElement(pp,'li')
                for k in ('model','motion','pivot','parent','weapon'):
                    if p.get(k) is not None: sub(li,k,vector(p[k]) if k=='pivot' else p[k])
        else:
            sub(d,'rotation',-18); sub(d,'layFlat','true')
        li=ET.SubElement(ops,'li',{'Class':'PatchOperationAdd'})
        sub(li,'xpath',f'/Defs/IsoRim.ModelDef[defName="{dn}"]')
        val=ET.SubElement(li,'value'); sub(val,'thingDef',td); sub(val,'smoothShading','true')
    for name,root in [('Defs/GWD5_Models.xml',defs),('Patches/GWD5_Models.xml',patch)]:
        (ROOT/name).parent.mkdir(exist_ok=True); ET.indent(root,space='  ')
        ET.ElementTree(root).write(ROOT/name,encoding='utf-8',xml_declaration=True)
    # Additional reference renders match the unarmed supplied sprite cards.
    m=json.loads((HERE/'manifest_marine_lancer_charge.json').read_text())
    m['parts']=[p for p in m['parts'] if p.get('motion')!='weapon']
    (HERE/'manifest_marine_lancer_unarmed.json').write_text(json.dumps(m,indent=2))
    print('Wrote 6 ModelDefs and 6 Api 69 gated bindings.')

if __name__=='__main__':main()
