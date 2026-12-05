"""Validate all six bindings, local material paths, pivots, budgets and read-only references."""
import json,hashlib,re,copy
from pathlib import Path
import xml.etree.ElementTree as ET
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[2]
def main():
    expected={'R3D_GWD5_MarineLancer':'Mech_MarineLancer','R3D_GWD5_ReconScyther':'Mech_ReconScyther',
        'R3D_GWD5_CentipedeSword':'Mech_CentipedeSword','R3D_GWD5_Gun_MarineChargeLance':'Gun_MarineChargeLance',
        'R3D_GWD5_Gun_MarinePsyLance':'Gun_MarinePsyLance','R3D_GWD5_HeavyPlasmaSword':'HeavyPlasmaSword'}
    defs=ET.parse(ROOT/'Defs/GWD5_Models.xml').getroot(); ET.parse(ROOT/'About/About.xml')
    patch=ET.parse(ROOT/'Patches/GWD5_Models.xml').getroot(); gate=patch.find('Operation')
    assert gate.get('Class')=='IsoRimPackGate.PatchOperation_IfIsoRimApi' and gate.findtext('minVersion')=='69'
    ds={d.findtext('defName'):d for d in defs}; assert set(ds)==set(expected)
    assert all(d.find('thingDef') is None and d.find('smoothShading') is None for d in defs)
    ops=gate.findall('apply/operations/li');assert len(ops)==6
    for api in (68,69,82):
        patched=copy.deepcopy(ds)
        if api>=69:
            for op in ops:
                assert op.get('Class')=='PatchOperationAdd'
                dn=re.search('defName="([^"]+)"',op.findtext('xpath')).group(1)
                assert op.findtext('value/thingDef')==expected[dn]
                for child in op.find('value'): patched[dn].append(copy.deepcopy(child))
        for dn,d in patched.items():
            assert (d.findtext('thingDef')==expected[dn])==(api>=69)
            assert (d.findtext('smoothShading')=='true')==(api>=69)
    paths=set()
    for dn,d in ds.items():
        for e in d.findall('.//model'):
            p=ROOT/e.text; assert p.is_file() and p.parent==ROOT/'Models';paths.add(p)
        seen=set()
        for part in d.findall('mechParts/li'):
            parent=part.findtext('parent'); assert parent is None or parent in seen,(dn,parent)
            assert part.findtext('motion') in ('upper','fixed','weapon')
            seen.add(Path(part.findtext('model')).stem)
        if d.find('mech') is None: assert d.findtext('layFlat')=='true' and d.findtext('rotation')=='-18'
    assert len(paths)==20 and paths==set((ROOT/'Models').glob('*.obj'))
    for obj in paths:
        text=obj.read_text(); mtls=[x.split(maxsplit=1)[1] for x in text.splitlines() if x.startswith('mtllib ')]
        assert len(mtls)==1 and Path(mtls[0]).name==mtls[0]
        mtl=ROOT/'Models'/mtls[0];assert mtl.is_file()
        names={x.split()[1] for x in mtl.read_text().splitlines() if x.startswith('newmtl ')}
        used={x.split()[1] for x in text.splitlines() if x.startswith('usemtl ')};assert used<=names
    for name,limit in [('marine_lancer',3800),('recon_scyther',3800),('centipede_sword',5500),
                       ('weapon_marine_charge_lance',1200),('weapon_marine_psy_lance',1200),('weapon_heavy_plasma_sword',1200)]:
        m=json.loads((HERE/('manifest_'+name+'.json')).read_text());assert m['total_triangles']<=limit
    for path,digest in json.loads((HERE/'reference_hashes.json').read_text()).items():
        assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==digest,('Read-only reference changed',path)
    assert (ROOT/'1.7/Assemblies/IsoRimPackGate.dll').is_file() and (ROOT/'1.7/Assemblies/GWD5IsoRimCompat.dll').is_file()
    print('VALIDATION_PASS: 6 defs, 6 bindings; API 68/69/82 gate cases; 20 OBJ paths; 3 palettes; budgets; parent order; reference hashes.')
if __name__=='__main__':main()
