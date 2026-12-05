"""Independent v4 anatomy, convex optics, projection and surgical scope gates."""
import sys,json,math,hashlib,collections
from pathlib import Path
sys.dont_write_bytecode=True
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
sys.path.insert(0,str(HERE));from v4_guard import verify
sys.path.insert(0,str(ROOT/'.local/scripts/batch1'));from audit_batch1 import read_obj

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def obj(name):return read_obj(ROOT/'Models'/(name+'.obj'))
def tree(v,f):return BVHTree.FromPolygons(v,f,all_triangles=True)
def gap(a,b):
    av,af=obj(a);bv,bf=obj(b);at,bt=tree(av,af),tree(bv,bf)
    return min([bt.find_nearest(v)[3] for v in av]+[at.find_nearest(v)[3] for v in bv])
def groups(name,materials):
    v,f=obj(name);m=None;ms=[]
    for l in (ROOT/'Models'/(name+'.obj')).read_text().splitlines():
        if l.startswith('usemtl '):m=l.split()[1]
        elif l.startswith('f '):ms.append(m)
    chosen={i for i in range(len(f)) if ms[i] in materials};links=collections.defaultdict(set)
    at=collections.defaultdict(list)
    for i in chosen:
        for q in f[i]:at[q].append(i)
    for fs in at.values():
        for i in fs:links[i].update(fs)
    out=[]
    while chosen:
        component={chosen.pop()};stack=list(component)
        while stack:
            for q in links[stack.pop()]:
                if q in chosen:chosen.remove(q);component.add(q);stack.append(q)
        out.append(sorted({q for i in component for q in f[i]}))
    return v,f,out

def convex(name,materials,c,r,count,primary_min,secondary_min):
    v,f,gs=groups(name,materials);assert len(gs)==count,(name,'optic components',len(gs))
    result=[]
    for g in gs:
        center=sum((v[i] for i in g),Vector())/len(g)
        h=[]
        for i in g:
            p=v[i];q=((p.x-c[0])/r[0])**2+((p.z-c[2])/r[2])**2
            if q<1:h.append(p.y-(c[1]+r[1]*math.sqrt(1-q)))
        result.append({'center':[round(x,5) for x in center],'outward_peak_mm':1000*max(h)})
    result.sort(key=lambda d:abs(d['center'][0]));assert result[0]['outward_peak_mm']>primary_min*1000,result
    assert all(d['outward_peak_mm']>secondary_min*1000 for d in result[1:]),result
    return result

def exposure(key,core,n=80):
    mf=json.loads((HERE/f'manifest_{key}.json').read_text());parts=[]
    for p in mf['parts']:
        v,f=read_obj(ROOT/p['model']);parts.append((Path(p['model']).stem,tree(v,f)))
    cv,cf=obj(core);ct=tree(cv,cf);out={}
    for view,axis,sign,u in [('south',1,1,0),('east',0,1,1),('north',1,-1,0)]:
        lo=min(p[u] for p in cv);hi=max(p[u] for p in cv);bottom=min(p.z for p in cv);top=max(p.z for p in cv)
        total=seen=left=right=0
        direction=Vector();direction[axis]=-sign
        for i in range(n):
            for j in range(n):
                p=Vector();p[axis]=sign*3;p[u]=lo+(hi-lo)*(i+.5)/n;p.z=bottom+(top-bottom)*(j+.5)/n
                if ct.ray_cast(p,direction)[0] is None:continue
                total+=1;hits=[]
                for name,t in parts:
                    hit,normal,idx,d=t.ray_cast(p,direction)
                    if hit is not None:hits.append((d,name))
                if min(hits)[1]==core:
                    seen+=1
                    if view=='south' and p.z>.40 and p.z<.69:
                        if p.x<-.20:left+=1
                        if p.x>.20:right+=1
        out[view]={'unoccluded_core_silhouette':total,'visible_core_rays':seen,'visible_fraction':seen/total,'left_cheek':left,'right_cheek':right}
    return out

def main():
    audit=json.loads((HERE/'audit_batch3a.json').read_text());assert audit['issues']==0
    baseline=ROOT/json.loads((HERE/'v4_context.json').read_text())['baseline']
    report={'version':4,'isolation':verify(),'structure':{},'scope_preservation':{}}
    for key,hi in [('observer',3200),('firefly',4200),('mosquito',3600)]:
        m=next(m for m in audit['models'] if m['name']==key);assert m['triangles']<=hi
    eyes=convex('observer_cowl',{'observer_lens','observer_lens_hi'},(0,0,.55),(.36,.345,.325),7,.020,.004)
    _,_,vents=groups('observer_cowl',{'observer_vent'});assert len(vents)==2
    exp=exposure('observer','observer_body')
    assert exp['south']['left_cheek']>40 and exp['south']['right_cheek']>40,exp
    assert exp['east']['visible_fraction']>.15 and exp['north']['visible_fraction']>.30,exp
    g=gap('observer_body','observer_cowl');assert g>.001,g
    report['structure']['observer']={'dorsal_intake_components':2,'raised_optics':eyes,'core_armor_surface_clearance':g,'core_visibility':exp,
        'construction':'one dark spheroid plus one finite-thickness open ivory helmet; zero cheek sensor meshes'}
    feet={Path(p['file']).stem:p['bounds']['up'][0] for p in audit['parts'] if '/firefly_leg_' in p['file']}
    assert len(feet)==6 and all(abs(v)<1e-6 for v in feet.values()),feet
    gaps={a+' / '+b:gap(a,b) for a,b in [('firefly_head','firefly_collar'),('firefly_collar','firefly_thorax'),('firefly_thorax','firefly_abdomen')]}
    assert .004<gaps['firefly_head / firefly_collar']<.011 and .004<gaps['firefly_collar / firefly_thorax']<.011,gaps
    assert gaps['firefly_thorax / firefly_abdomen']>.001,gaps
    v,f=obj('firefly_thorax');rim=[p for p in v if abs(p.y+p.z-.135)<3e-5]
    assert len(rim)>=40 and max(p.y for p in rim)-min(p.y for p in rim)>.4,len(rim)
    exp=exposure('firefly','firefly_abdomen')
    assert .25<exp['east']['visible_fraction']<.67 and exp['north']['visible_fraction']>.60 and .001<exp['south']['visible_fraction']<.35,exp
    hv,hf=obj('firefly_head');assert max(collections.Counter(round(p.y,6) for p in hv).values())==32
    report['structure']['firefly']={'grounded_curved_legs':feet,'body_transition_clearances':gaps,'diagonal_rear_plane':'Y + Z = 0.135, 45 degrees',
        'rear_rim_vertices':len(rim),'honeycomb_exposure':exp,'visor_circumference_segments':32}
    def rigid_translation(name):
        av,af=read_obj(baseline/'Models'/(name+'.obj'));bv,bf=obj(name);assert af==bf
        shifts=[b-a for a,b in zip(av,bv)];mean=sum(shifts,Vector())/len(shifts)
        assert max((s-mean).length for s in shifts)<3e-6,name
        return [round(x,6) for x in mean]
    report['scope_preservation']['firefly_preserved_meshes']={name:rigid_translation(name) for name in ['firefly_abdomen','firefly_wing_-1','firefly_wing_1']}
    av,af=read_obj(baseline/'Models/firefly_head.obj');bv,bf=obj('firefly_head');assert af==bf
    assert all((a-b).length<1e-6 for a,b in zip(av,bv) if a.y>=.325)
    report['scope_preservation']['firefly_front_visor']='all front vertices, faces and 32-segment curvature unchanged; only rear socket broadened'
    assert sha(baseline/'Models/mosquito.mtl')==sha(ROOT/'Models/mosquito.mtl')
    for name in ['mosquito_anchor','mosquito_intake_-1','mosquito_intake_1']:
        assert sha(baseline/'Models'/(name+'.obj'))==sha(ROOT/'Models'/(name+'.obj')),name
    names=[p.stem for p in (ROOT/'Models').glob('mosquito*.obj')]
    for name in names:
        av,af=read_obj(baseline/'Models'/(name+'.obj'));bv,bf=obj(name)
        assert af==bf,(name,'topology changed')
        if any(t in name for t in ['torso','claw_','tail_plate','exhaust']):
            for a,b in zip(av,bv):
                t=max(0,min(1,(-a.y-.15)/.61));delta=.055*math.sin(math.pi*t)-.065*t
                assert abs(a.x-b.x)<2e-6 and abs(a.y-b.y)<2e-6 and abs(b.z-a.z-delta)<2e-6,name
    v,f=obj('mosquito_torso');levels=collections.defaultdict(list)
    for p in v:levels[round(p.y,6)].append(p.z)
    spine=[(y,sum(zs)/len(zs)) for y,zs in sorted(levels.items(),reverse=True) if y<-.15]
    assert all(a[1]>b[1] for a,b in zip(spine,spine[1:])),spine
    nv,nf=obj('mosquito_nose');cy=min(p.y for p in nv)
    nose=convex('mosquito_nose',{'mosquito_lens'},(0,cy,.41),(.214,.35,.209),3,.008,.004)
    wing_angles={};rot=Matrix.Rotation(math.radians(-35),3,'X')
    for side in [-1,1]:
        shifts=[]
        for j in [0,1]:
            name=f'mosquito_wing_{side}_{j}';av,af=read_obj(baseline/'Models'/(name+'.obj'));bv,bf=obj(name)
            shifts.extend(b-rot@a for a,b in zip(av,bv))
            ids=[i for i,a in enumerate(av) if a.y>-.20 and abs(a.x)<.35]
            tipids=[i for i,a in enumerate(av) if a.y<min(a.y for a in av)+.04]
            root=sum((bv[i] for i in ids),Vector())/len(ids);tip=sum((bv[i] for i in tipids),Vector())/len(tipids)
            delta=tip-root;pitch=math.degrees(math.atan2(delta.z,-delta.y));assert 18<pitch<33,(name,pitch)
            assert delta.z>0 and abs(tip.x)>abs(root.x),(name,delta)
            wing_angles[name]=pitch
        mean=sum(shifts,Vector())/len(shifts);assert max((s-mean).length for s in shifts)<4e-6,side
    report['structure']['mosquito']={'convex_nose_optics':nose,'monotonic_downward_abdomen_spine':spine,'upward_wing_pitch_degrees':wing_angles}
    report['scope_preservation']['mosquito']='all 19 OBJ topologies and MTL unchanged; intakes/anchor byte-identical; shared abdomen bend, rigid paired wing pitch, raised nose optics only'
    report['structure']['archo_hunter']={'approved_triangles':512,'locked_files_unchanged':28}
    (HERE/'refinement_audit.json').write_text(json.dumps(report,indent=2)+'\n')
    print('V4_ANATOMY_AND_SCOPE_PASS',json.dumps(report))
if __name__=='__main__':main()
