"""XML/API binding replay, preservation, palette, artifact and material checks."""
from pathlib import Path
import json,hashlib,re,copy
import xml.etree.ElementTree as ET
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
def main():
    defs=ET.parse(ROOT/'Defs/GWD5_Models.xml').getroot();patch=ET.parse(ROOT/'Patches/GWD5_Models.xml').getroot()
    ds={d.findtext('defName'):d for d in defs};assert len(ds)==18
    gate=patch.find('Operation');assert gate.get('Class')=='IsoRimPackGate.PatchOperation_IfIsoRimApi' and gate.findtext('minVersion')=='69'
    ops=gate.findall('apply/operations/li');assert len(ops)==18
    for filename,root in [('Defs_GWD5_Models.xml',defs),('Patches_GWD5_Models.xml',patch)]:
        original=(HERE/('baseline_'+filename)).read_text()
        actual=(ROOT/('Defs/GWD5_Models.xml' if filename.startswith('Defs') else 'Patches/GWD5_Models.xml')).read_text()
        end='</Defs>' if filename.startswith('Defs') else '      </operations>'
        assert actual.startswith(original.split(end)[0]),('Batch 1 XML prefix bytes changed',filename)
        old=ET.fromstring(original)
        a=old if filename.startswith('Defs') else old.find('Operation/apply/operations')
        b=root if filename.startswith('Defs') else root.find('Operation/apply/operations')
        for i,node in enumerate(a):
            for el in node.iter():el.tail=None
            cur=copy.deepcopy(b[i])
            for el in cur.iter():el.tail=None
            assert ET.tostring(cur)==ET.tostring(node),('Batch 1 XML changed',filename,i)
    for api in (68,69,82):
        patched=copy.deepcopy(ds)
        if api>=69:
            for op in ops:
                dn=re.search('defName="([^"]+)"',op.findtext('xpath')).group(1)
                assert op.get('Class')=='PatchOperationAdd'
                for e in op.find('value'):patched[dn].append(copy.deepcopy(e))
        for d in patched.values():
            assert (d.find('thingDef') is not None)==(api>=69)
            assert (d.findtext('smoothShading')=='true')==(api>=69)
    models=set()
    for dn,d in ds.items():
        assert d.find('thingDef') is None and d.find('smoothShading') is None
        for e in d.findall('.//model'):
            assert (ROOT/e.text).is_file();models.add(e.text)
        seen=set()
        for p in d.findall('mechParts/li'):
            assert p.findtext('parent') is None or p.findtext('parent') in seen
            assert p.findtext('motion')!='head'
            seen.add(Path(p.findtext('model')).stem)
        if dn.startswith('R3D_GWD5_Black'):assert d.find('factionMaterials') is None
    assert models=={str(p.relative_to(ROOT)) for p in (ROOT/'Models').glob('*.obj')}
    for path in models:
        s=(ROOT/path).read_text();mtl=re.findall(r'^mtllib (.+)$',s,re.M);assert len(mtl)==1 and '/' not in mtl[0]
        material=(ROOT/'Models'/mtl[0]).read_text()
        assert set(re.findall(r'^usemtl (.+)$',s,re.M))<=set(re.findall(r'^newmtl (.+)$',material,re.M))
    for path,digest in json.loads((HERE/'batch1_baseline.json').read_text()).items():
        assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==digest,path
    for mpath in HERE.glob('manifest_*.json'):
        m=json.loads(mpath.read_text())
        if m.get('preview_only'):continue
        limit=5500 if mpath.stem=='manifest_black_apocriton' else 3800 if mpath.stem.startswith('manifest_black_') else 1200
        assert m['total_triangles']<=limit,(mpath,m['total_triangles'])
        if mpath.stem.startswith('manifest_black_'):
            d=ds[m['defName']];xml_parts=d.findall('mechParts/li');assert len(xml_parts)==len(m['parts'])
            for actual,expected in zip(xml_parts,m['parts']):
                for key,value in expected.items():
                    if isinstance(value,list):
                        parsed=[float(v) for v in actual.findtext(key).strip('()').split(',')]
                        assert all(abs(a-b)<1e-5 for a,b in zip(parsed,value)),(mpath,key,parsed,value)
                    else:assert actual.findtext(key)==str(value),(mpath,key)
    for gun in ['Gun_MiniShotgun','Gun_BeamGraser']:
        assert not any(op.findtext('value/thingDef')==gun for op in ops),('Duplicate vanilla binding',gun)
    snapshot=json.loads((HERE/'v2_snapshot.json').read_text())
    for filename,digest in snapshot['militor_preserved'].items():
        assert hashlib.sha256((ROOT/'Models'/filename).read_bytes()).hexdigest()==digest,('Approved Militor geometry changed',filename)
    if (HERE/'v3_preservation.json').exists():
        frozen=json.loads((HERE/'v3_preservation.json').read_text())['protected']
        for path,digest in frozen.items():
            assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==digest,('v3 protected file changed',path)
        print('V3_PRESERVATION_PASS:',len(frozen),'approved assets/bindings/renders byte-identical.')
    print('VALIDATION_PASS: 18 defs/bindings; API 68/69/82; all 52 OBJ/material paths; Batch 1 nodes and 23 hashes unchanged; noir fixed colors; budgets.')
if __name__=='__main__':main()
