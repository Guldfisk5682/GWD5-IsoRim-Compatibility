"""Independent exported-triangle, material, placement and preservation audit."""
from pathlib import Path
import sys,collections,hashlib,json,math,xml.etree.ElementTree as ET
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common11 import *

def read_obj(p):
 v=[];f=[];materials=[];libs=[];mat=None
 for l in p.read_text().splitlines():
  t=l.split()
  if not t:continue
  if t[0]=='v':v.append(tuple(map(float,t[1:4])))
  elif t[0]=='f':f.append(tuple(int(x.split('/')[0])-1 for x in t[1:]));materials.append(mat)
  elif t[0]=='usemtl':mat=t[1]
  elif t[0]=='mtllib':libs.append(t[1])
 return v,f,materials,libs
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def cross(a,b):return(a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def audit(key):
 p=MODELS/(PREFIX+key+'.obj');v,f,m,libs=read_obj(p)
 assert v and f and all(len(t)==3 for t in f),key
 assert all(math.isfinite(x) for p in v for x in p),key
 edges=collections.defaultdict(list);adj=collections.defaultdict(set)
 areas=[]
 for j,(a,b,c) in enumerate(f):
  q=cross(sub(v[b],v[a]),sub(v[c],v[a]));areas.append(math.sqrt(dot(q,q))*.5)
  for a,b in zip(f[j],f[j][1:]+f[j][:1]):edges[tuple(sorted((a,b)))].append((a,b));adj[a].add(b);adj[b].add(a)
 nonman=sum(len(x)!=2 for x in edges.values());winding=sum(len(x)==2 and x[0]==x[1] for x in edges.values())
 unseen=set(range(len(v)));vol=[]
 while unseen:
  seed=unseen.pop();todo=[seed];comp={seed}
  while todo:
   for x in adj[todo.pop()]:
    if x in unseen:unseen.remove(x);comp.add(x);todo.append(x)
  vol.append(sum(dot(v[a],cross(v[b],v[c]))/6 for a,b,c in f if a in comp))
 tiny=sum(a<1e-5 for a in areas)
 assert nonman==winding==tiny==0,(key,nonman,winding,tiny,min(areas))
 assert min(vol)>0,(key,'inward component',min(vol))
 bounds=[[min(p[i] for p in v),max(p[i] for p in v)] for i in range(3)]
 assert abs(bounds[1][0])<1e-6,(key,'ground',bounds)
 size=ASSETS[key][0]
 assert max(abs(x) for x in bounds[0])<=size[0]/2+.001,(key,'width',bounds)
 assert max(abs(x) for x in bounds[2])<=size[1]/2+.001,(key,'depth',bounds)
 assert 300<=len(f)<=3200,(key,len(f))
 for lib in libs:
  mp=MODELS/lib;assert mp.exists()
  defined=set()
  for line in mp.read_text().splitlines():
   t=line.split()
   if not t or t[0]=='#':continue
   assert t[0] in ['newmtl','Kd'],(lib,'non-matte term',t)
   if t[0]=='newmtl':defined.add(t[1])
  assert set(m)<=defined,(key,'undefined materials')
 return dict(triangles=len(f),non_manifold_edges=nonman,inconsistent_edges=winding,tiny_faces=tiny,nan_vertices=0,min_triangle_area=min(areas),min_component_volume=min(vol),components=len(vol),bounds_obj=bounds,builtFor=size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())

def integration():
 d=ET.parse(ROOT/'1.7/Expanded/Defs/GWD5_Expanded_Models.xml').getroot()
 p=ET.parse(ROOT/'1.7/Expanded/Patches/GWD5_Expanded_Models.xml').getroot()
 gate=p.find('Operation');assert gate.attrib['Class']=='IsoRimPackGate.PatchOperation_IfIsoRimApi'
 assert gate.findtext('minVersion')=='69' and gate.find('match') is None
 ops=gate.findall('apply/operations/li');assert len(d)==len(ops)==54
 assert len({x.findtext('defName') for x in d})==54
 assert len({x.findtext('value/thingDef') for x in ops})==54
 frag=ET.parse(HERE/'GWD5_Expanded_Models_11.xml').getroot();assert len(frag)==26
 for node in frag:
  assert node.find('thingDef') is None and node.find('smoothShading') is None
  dn=node.findtext('defName');merged=next(x for x in d if x.findtext('defName')==dn)
  clean=lambda x:ET.canonicalize(ET.tostring(x,encoding='unicode'),strip_text=True)
  assert clean(merged)==clean(node),dn
  op=next(o for o in ops if dn in o.findtext('xpath'));assert op.findtext('value/smoothShading')=='true'
 refs=set()
 for path in [ROOT/'Defs/GWD5_Models.xml',ROOT/'1.7/Expanded/Defs/GWD5_Expanded_Models.xml']:
  for n in ET.parse(path).getroot().iter():
   if n.text and n.text.strip().endswith('.obj'):refs.add(n.text.strip())
 # Alternate player weapon is selected by our existing runtime renderer.
 refs.add('Models/exp_exostrider_player_cannon_charge.obj')
 missing=[p for p in refs if not (ROOT/p).is_file()]
 orphan=[str(p.relative_to(ROOT)) for p in MODELS.glob('exp_*.obj') if str(p.relative_to(ROOT)) not in refs]
 assert not missing and not orphan,(missing,orphan)
 allowed={'1.7/Expanded/Defs/GWD5_Expanded_Models.xml','1.7/Expanded/Patches/GWD5_Expanded_Models.xml'}
 changed=[]
 for path,sha in json.loads((HERE/'protected_baseline.json').read_text()).items():
  if path not in allowed and hashlib.sha256((ROOT/path).read_bytes()).hexdigest()!=sha:changed.append(path)
 assert not changed,('protected files changed',changed)
 # Existing 28 XML entries remain byte-identical inside the append-only files.
 for rel,close in [(next(x for x in allowed if '/Defs/' in x),'</Defs>'),(next(x for x in allowed if '/Patches/' in x),'</operations>')]:
  original=(HERE/('original_defs.xml' if '/Defs/' in rel else 'original_patches.xml')).read_text()
  assert (ROOT/rel).read_text().startswith(original[:original.rindex(close)]),rel
 return dict(modelDefs=54,new_bindings=26,missing_objs=missing,orphan_exp_objs=orphan,protected_files_changed=changed,original_expanded_entries_preserved=28)

if __name__=='__main__':
 stats={};fail=[]
 for key in ASSETS:
  try:stats[key]=audit(key);print(key,stats[key]['triangles'],'PASS')
  except AssertionError as e:fail.append(str(e));print('FAIL',e)
 assert not fail,fail
 result={'status':'PASS','assets':stats}
 if '--geometry-only' not in sys.argv:result['integration']=integration()
 (HERE/'verify_geometry.json').write_text(json.dumps(result,indent=2))
 print('BATCH11_VERIFY_PASS',len(stats),'original OBJs; 0 manifold/tiny/NaN errors')
