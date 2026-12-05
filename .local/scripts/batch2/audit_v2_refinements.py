"""Independent geometry checks for the user's v2 visual regression points."""
from pathlib import Path
import json,math,hashlib
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
def mesh(path):
    vv=[];ff=[];mm=[];material=''
    for line in path.read_text().splitlines():
        t=line.split()
        if not t:continue
        if t[0]=='v':x,z,ny=map(float,t[1:4]);vv.append((x,-ny,z))
        elif t[0]=='usemtl':material=t[1]
        elif t[0]=='f':ff.append([int(i.split('/')[0])-1 for i in t[1:]]);mm.append(material)
    return vv,ff,mm
def components(vv,ff,mm):
    parent=list(range(len(vv)))
    def root(i):
        while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
        return i
    for f in ff:
        for i in f[1:]:parent[root(i)]=root(f[0])
    mats={}
    for f,m in zip(ff,mm):mats.setdefault(root(f[0]),set()).add(m)
    return [root(f[0]) for f in ff],mats
def width_at(path,z):
    vv,ff,_=mesh(path);xs=[]
    for f in ff:
        for a,b in zip(f,f[1:]+f[:1]):
            p,q=vv[a],vv[b]
            if abs(q[2]-p[2])<1e-9:continue
            t=(z-p[2])/(q[2]-p[2])
            if 0<=t<=1:xs.append(p[0]+t*(q[0]-p[0]))
    return max(abs(x) for x in xs)
def main():
    snapshot=json.loads((HERE/'v2_snapshot.json').read_text());old=Path(snapshot['path']);result={}
    for f,h in snapshot['militor_preserved'].items():assert hashlib.sha256((ROOT/'Models'/f).read_bytes()).hexdigest()==h
    result['militor_approved_mesh_hashes_unchanged']=len(snapshot['militor_preserved'])
    vv,ff,mm=mesh(ROOT/'Models/black_scyther_upper.obj');groups,mats=components(vv,ff,mm)
    dorsal=[groups[i] for i,(f,m) in enumerate(zip(ff,mm)) if m in ('noir_blade','noir_blade_edge') and sum(vv[j][1] for j in f)/3<-.25]
    assert dorsal and all('noir_cloth' in mats[g] for g in dorsal),'Dorsal blade detached from coat'
    result['scyther_dorsal_blade_connected_to_cloth']=True
    _,_,mm=mesh(ROOT/'Models/black_legionary_upper.obj');assert not any(m in ('noir_shell','noir_shade') for m in mm)
    result['legionary_upper_sage_armor_faces']=0
    for kind,waist,hem in [('legionary',.57,.27),('tesseron',.63,.30)]:
        ratio=width_at(ROOT/f'Models/black_{kind}_body.obj',waist)/width_at(ROOT/f'Models/black_{kind}_body.obj',hem)
        assert ratio>.85,(kind,'cinched waist',ratio);result[kind+'_waist_to_hip_width_ratio']=ratio
    ratio=width_at(ROOT/'Models/black_lancer_body.obj',.60)/width_at(old/'Models/black_lancer_body.obj',.60)
    assert 1.10<ratio<1.20,ratio;result['lancer_waist_fullness_ratio_v2_v1']=ratio
    vv,ff,mm=mesh(ROOT/'Models/black_apocriton_upper.obj');flower={i for f,m in zip(ff,mm) if m=='noir_flower' for i in f}
    points=[vv[i] for i in flower];span=[max(p[i] for p in points)-min(p[i] for p in points) for i in range(3)]
    assert span[1]>span[2]*1.5,span;result['lily_forward_vertical_spans']=span[1:]
    vv,_,_=mesh(ROOT/'Models/black_apocriton_cane.obj');span=[max(p[i] for p in vv)-min(p[i] for p in vv) for i in range(3)]
    assert span[1]/span[2]>.45,span;result['cane_forward_to_vertical_span']=span[1]/span[2]
    result['weapon_mounts']={}
    for kind in ['militor','lancer','legionary','tesseron']:
        current=json.loads((HERE/f'manifest_black_{kind}.json').read_text());before=json.loads((old/'scripts'/f'manifest_black_{kind}.json').read_text())
        a=next(p['pivot'] for p in current['parts'] if p['motion']=='weapon');b=next(p['pivot'] for p in before['parts'] if p['motion']=='weapon')
        assert a[1]<b[1]-.075,(kind,a,b)
        result['weapon_mounts'][kind]=dict(v1_pivot=b,v2_pivot=a,height_drop=b[1]-a[1])
    result['passed']=True;(HERE/'v2_refinements.json').write_text(json.dumps(result,indent=2))
    print('V2_REFINEMENTS_PASS',json.dumps(result))
if __name__=='__main__':main()
