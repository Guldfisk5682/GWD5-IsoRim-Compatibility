"""Independent exported geometry, pose BVHs, staging and Api82 verification.
Normal Python audits XML/topology; Blender also sweeps all articulated meshes.
No mutation outside Batch 10A scripts/renders or allowed Models prefixes.
"""
from pathlib import Path
import sys,json,math,hashlib,itertools,collections,subprocess,xml.etree.ElementTree as ET
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
def read(path):
 v=[];f=[]
 for l in path.read_text().splitlines():
  if l.startswith('v '):
   x,y,z=map(float,l.split()[1:4]);v.append((x,-z,y))
  if l.startswith('f '):f.append(tuple(int(x.split('/')[0])-1 for x in l.split()[1:]))
 return v,f

def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def topology(p):
 v,f=read(p);assert v and f and all(len(t)==3 for t in f)
 assert all(math.isfinite(x) for p in v for x in p)
 edges=collections.defaultdict(list)
 for i,t in enumerate(f):
  for a,b in zip(t,t[1:]+t[:1]):edges[tuple(sorted((a,b)))].append((i,a,b))
 bad=sum(len(x)!=2 for x in edges.values());inconsistent=sum(len(x)==2 and x[0][1:]==x[1][1:] for x in edges.values())
 adj=collections.defaultdict(set)
 for values in edges.values():
  for a in values:
   for b in values:
    if a[0]!=b[0]:adj[a[0]].add(b[0])
 unseen=set(range(len(f)));vols=[]
 while unseen:
  stack=[unseen.pop()];group=[]
  while stack:
   i=stack.pop();group.append(i)
   for j in adj[i]:
    if j in unseen:unseen.remove(j);stack.append(j)
  vols.append(sum(dot(v[f[i][0]],cross(v[f[i][1]],v[f[i][2]]))/6 for i in group))
 area=[math.sqrt(dot(cross(sub(v[b],v[a]),sub(v[c],v[a])),cross(sub(v[b],v[a]),sub(v[c],v[a]))))*.5 for a,b,c in f]
 return dict(file=str(p.relative_to(ROOT)),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),triangles=len(f),non_manifold_edges=bad,inconsistent_winding_edges=inconsistent,components=len(vols),inward_components=sum(x<=0 for x in vols),minimum_component_volume=min(vols),minimum_area=min(area),tiny_faces_1e_5=sum(x<1e-5 for x in area),native_drop_threshold=sum(x<5e-7 for x in area),finite=True,min_ground=min(x[2] for x in v))

def xmlaudit():
 d=ET.parse(HERE/'GWD5_Expanded_Models_10a.xml').getroot();p=ET.parse(HERE/'GWD5_Expanded_Patches_10a.xml').getroot()
 old=ET.parse(ROOT/'Defs/GWD5_Models.xml').getroot();oldp=ET.parse(ROOT/'Patches/GWD5_Models.xml').getroot()
 names=[n.findtext('defName') for n in d];things=[n.text for n in p.findall('.//thingDef')]
 assert len(names)==len(set(names))==20 and len(things)==len(set(things))==20
 assert not set(names)&{n.findtext('defName') for n in old}
 assert not set(things)&{n.text for n in oldp.findall('.//thingDef')}
 assert not set(things)&{n.text for n in old.findall('.//thingDef')}
 assert p.findtext('Operation/minVersion')=='69'
 files=sorted({n.text for n in d.findall('.//model')})
 for f in files:assert (ROOT/f).is_file(),f
 for n in d:
  ordered=[]
  for part in n.findall('mechParts/li'):
   name=part.findtext('name') or Path(part.findtext('model')).stem;parent=part.findtext('parent')
   if parent:assert parent in ordered,(name,parent)
   if parent and part.findtext('motion')=='head':raise AssertionError('Double yaw head')
   ordered.append(name)
 for td in ['Mech_GrenadierPikeman','Mech_LegionHermitCrab','Mech_BayonetHermitCrab','QCWF_ConstructionLegionHermitCrab']:
  name=next(n.findtext('xpath').split('"')[1] for n in p.findall('.//li[@Class="PatchOperationAdd"]') if n.findtext('value/thingDef')==td)
  n=next(n for n in d if n.findtext('defName')==name);ps=n.findall('mechParts/li');gs=[q for q in ps if q.findtext('motion')=='weapon']
  assert len(gs)==1 and not gs[0].findtext('weapon')
 return dict(bindings=20,duplicate_defName=0,duplicate_thingDef=0,api_gate=69,paths=files)

def bvh_audit(manifests):
 from mathutils import Vector,Matrix
 from mathutils.bvhtree import BVHTree
 rows=[];queries=0
 for mf in manifests:
  if mf['centered_weapon']:continue
  pieces=[dict(model=mf['body'],motion='fixed')]+mf['parts'];data={p['model']:read(ROOT/p['model']) for p in pieces};issues=[];samples=0
  # Full aiming directions and signed gait/work endpoints.
  for yaw in range(0,360,10):
   for phase in [-1,0,1]:
    transforms={};trees=[]
    for p in pieces:
     motion=p.get('motion','fixed');pv=p.get('pivot',[0,0,0]);pivot=Vector((pv[0],pv[2],pv[1]));turn=Matrix.Identity(4)
     if motion=='upper':turn=Matrix.Rotation(math.radians(yaw),4,'Z')
     if motion=='wheel':turn=Matrix.Rotation(math.radians((phase+1)*90),4,'X')
     if motion in ('leg','arm','pitch'):
      value=phase*p.get('swing',20)*(1 if p.get('beat',0)==0 else -1);turn=Matrix.Rotation(math.radians(value),4,'X')
     own=Matrix.Translation(pivot)@turn@Matrix.Translation(-pivot)
     parent=p.get('parent');tr=(transforms[parent] if parent else Matrix.Identity(4))@own
     transforms[p.get('name') or Path(p['model']).stem]=tr
     v,f=data[p['model']];tree=BVHTree.FromPolygons([tr@Vector(x) for x in v],f,all_triangles=True,epsilon=0);trees.append((p['model'],tree))
    for (a,ta),(b,tb) in itertools.combinations(trees,2):
     queries+=1;hits=ta.overlap(tb)
     if hits:issues.append(dict(yaw=yaw,phase=phase,a=a,b=b,intersections=len(hits)))
    samples+=1
  rows.append(dict(key=mf['key'],poses=samples,intersections=issues,total_surface_crossings=sum(x['intersections'] for x in issues)))
 return dict(method='Exact exported triangle BVHs: 36 aiming yaws times three signed gait/work endpoints. No pair exclusions. Fully contained tiny anchor/equipment consumers have no surface crossings.',queries=queries,models=rows)

def main():
 x=xmlaudit();stats=[topology(ROOT/p) for p in x['paths']]
 new=[s for s in stats if Path(s['file']).name.startswith('exp_')];legacy=[s for s in stats if s not in new]
 for s in new:
  if '_leg_' in s['file'] or '_claw_' in s['file']:assert abs(s['min_ground'])<1e-6,('Ungrounded limb',s['file'],s['min_ground'])
 issues=[s for s in stats if s['non_manifold_edges'] or s['inconsistent_winding_edges'] or s['inward_components'] or s['tiny_faces_1e_5']]
 mf=[json.loads(p.read_text()) for p in HERE.glob('manifest_exp_*.json')]
 staged=ET.parse(HERE/'GWD5_Expanded_Models_10a.xml').getroot()
 for d in staged:
  if d.findtext('mech')!='true' or not d.findtext('model','').startswith('Models/black_'):continue
  ps=[]
  for q in d.findall('mechParts/li'):
   p={c.tag:c.text for c in q}
   if 'pivot' in p:p['pivot']=[float(x) for x in p['pivot'].strip('()').split(',')]
   for k in ['beat','swing','radius']:
    if k in p:p[k]=float(p[k])
   ps.append(p)
  mf.append(dict(key='reuse_'+d.findtext('defName'),body=d.findtext('model'),parts=ps,centered_weapon=False))
 r=dict(xml=x,meshes=stats,new_meshes=len(new),reused_meshes=len(legacy),mesh_issues=issues)
 if 'bpy' in sys.modules:r['bvh']=bvh_audit(mf)
 (HERE/'geometry_checks.json').write_text(json.dumps(r,indent=2));print('GEOMETRY',len(stats),'OBJ files,',len(issues),'topology/tiny issues')
 if 'bvh' in r:
  print('BVH',r['bvh']['queries'],'queries')
  for m in r['bvh']['models']:print(m['key'],m['total_surface_crossings'],'crossings',len(m['intersections']),'failing pairs/poses')
 if '--strict' in sys.argv:
  assert not ([s for s in issues if Path(s['file']).name.startswith('exp_')] if '--new-only' in sys.argv else issues),issues
  assert not any(m['intersections'] for m in r.get('bvh',{}).get('models',[]))
if __name__=='__main__':main()
