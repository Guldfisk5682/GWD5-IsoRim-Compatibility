"""Audit shipped, triangulated files. Native coordinates and exact native belt waist scan.
Run: blender -b -t 4 --python-exit-code 1 -P .../verify_batch6.py
"""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import *
import xml.etree.ElementTree as ET

def unique(v):return list({tuple(round(c,7) for c in p):p for p in v}.values())
def surfaces(v,f,steps=3):
 out=list(unique(v))
 for a,b,c in f:
  for i in range(steps+1):
   for j in range(steps+1-i):out.append((v[a]*i+v[b]*j+v[c]*(steps-i-j))/steps)
 return unique(out)

def audit(path,limits):
 v,f,m,_=read_obj(path)
 # Weld coordinates as IsoRim does for its outline; OBJ material/UV splits are not holes.
 lookup={};vv=[];ff=[]
 for tri in f:
  face=[]
  for i in tri:
   key=tuple(round(x,6) for x in v[i])
   if key not in lookup:lookup[key]=len(vv);vv.append(v[i])
   face.append(lookup[key])
  ff.append(face)
 edges=defaultdict(list);areas=[]
 for k,(a,b,c) in enumerate(ff):
  areas.append((vv[b]-vv[a]).cross(vv[c]-vv[a]).length*.5)
  for i,j in [(a,b),(b,c),(c,a)]:edges[tuple(sorted((i,j)))].append((i,j))
 groups=components(vv,ff);vols=[]
 for points,fs in groups:vols.append(sum(vv[a].dot(vv[b].cross(vv[c]))/6 for a,b,c in fs))
 result={'triangles':len(f),'nonfinite':sum(not math.isfinite(c) for p in v for c in p),'nonmanifold_edges':sum(len(e)!=2 for e in edges.values()),'inconsistent_edges':sum(len(e)==2 and e[0]==e[1] for e in edges.values()),'inward_components':sum(q<=0 for q in vols),'min_area':min(areas),'tiny_faces_below_requested_1e_5':sum(a<1e-5 for a in areas),'native_loader_dropped':sum((2*a)**2<1e-12 for a in areas),'closed_components':len(groups),'material_names':sorted(set(m)),'bounds_blender':bbox(v),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
 if 'windbreaker' in path.name:
  back_errors=0
  for tri,mat in zip(f,m):
   pp=[v[i] for i in tri];center=sum(pp,Vector())/3;normal=(pp[1]-pp[0]).cross(pp[2]-pp[0])
   if center.y<-.05 and .40<center.z<.65 and mat in ['glow_gd_scroll','gd_charcoal'] and normal.y>1e-10:back_errors+=1
  result['back_surface_normal_errors']=back_errors
 else:result['back_surface_normal_errors']=0
 result['pass']=result['back_surface_normal_errors']==0 and all(result[k]==0 for k in ['nonfinite','nonmanifold_edges','inconsistent_edges','inward_components','tiny_faces_below_requested_1e_5','native_loader_dropped']) and limits[0]<=len(f)<=limits[1]
 return result

def exact_mesh_distance(a,b):
 """Minimum of vertex/triangle and edge/edge distances: exact for disjoint meshes.
 Triangle crossing is checked separately. NumPy batches all segment pairs.
 """
 import numpy as np
 av,af=a[:2];bv,bf=b[:2];at=tree(av,af);bt=tree(bv,bf)
 best=min(min(bt.find_nearest(p)[3] for p in unique(av)),min(at.find_nearest(p)[3] for p in unique(bv)))
 def segments(v,f):
  out={}
  for tri in f:
   for i,j in zip(tri,tri[1:]+tri[:1]):
    p,q=tuple(v[i]),tuple(v[j]);out[tuple(sorted((p,q)))]=(p,q)
  return np.asarray(list(out.values()),dtype=float)
 aa=segments(av,af);bb=segments(bv,bf)
 for part in np.array_split(aa,max(1,len(aa)//32)):
  p=part[:,None,0,:];u=part[:,None,1,:]-p;q=bb[None,:,0,:];v=bb[None,:,1,:]-q;w=p-q
  dot=lambda x,y:np.sum(x*y,axis=-1)
  da=dot(u,u);db=dot(u,v);dc=dot(v,v);dd=dot(u,w);de=dot(v,w);det=da*dc-db*db
  ss=np.clip(np.divide(db*de-dc*dd,det,out=np.zeros_like(det),where=np.abs(det)>1e-20),0,1)
  tt=(db*ss+de)/dc
  low=tt<0;high=tt>1
  ss=np.where(low,np.clip(-dd/da,0,1),np.where(high,np.clip((db-dd)/da,0,1),ss));tt=np.clip(tt,0,1)
  delta=w+ss[...,None]*u-tt[...,None]*v
  best=min(best,float(np.sqrt(np.min(dot(delta,delta)))))
 return best

def fit_body(build):
 u=read_obj(ISO/'Models'/f'person_{build}_upper.obj');coat=read_obj(ROOT/'Models'/f'apparel_gd_black_windbreaker_{build}.obj');bv=tree(*coat[:2]);ut=tree(*u[:2]);mins=[];bad=[]
 for p in surfaces(*u[:2],5):
  d=Vector((p.x,p.y,0))
  if d.length<1e-7:d=Vector((0,1,0))
  d.normalize();hit,normal,idx,dist=bv.ray_cast(p,d,2)
  if hit is None or normal.dot(d)>1e-5:bad.append(list(p))
  else:mins.append(dist)
 # Nearest distance is a stronger local margin than the radial gap.
 near=exact_mesh_distance(u,coat)
 hits=len(bv.overlap(ut))
 return dict(reference_vertices=len(unique(u[0])),surface_samples=len(surfaces(*u[:2],5)),min_radial_clearance=min(mins) if mins else None,min_surface_clearance=near,protruding_samples=len(bad),protruding_examples=bad[:8],triangle_crossings=hits,pass_=not bad and near>=.010 and hits==0)

def fit_belt(build,dressed):
 u=read_obj(ISO/'Models'/f'person_{build}_upper.obj');l=read_obj(ISO/'Models'/f'person_{build}_lower.obj');c=read_obj(ROOT/'Models'/f'apparel_gd_black_windbreaker_{build}.obj') if dressed else None
 parts=[u,l]+([c] if c else []);wx,wy,sx,sy=waist(*parts)
 belt=read_obj(ROOT/'Models/apparel_gd_polarized_light.obj');v=[Vector((p.x*sx,p.y*sy,p.z)) for p in belt[0]];bt=tree(v,belt[1]);hits=sum(len(bt.overlap(tree(*p[:2]))) for p in parts)
 near=min(exact_mesh_distance(mesh,(v,belt[1])) for mesh in parts)
 return dict(waist_half_width=wx,waist_half_depth=wy,sx=sx,sz=sy,y_scale=1,triangle_crossings=hits,min_surface_clearance=near,pass_=hits==0)

def fit_hat():
 h=read_obj(ISO/'Models/person_head.obj');hat=read_obj(ROOT/'Models/apparel_gd_black_hat.obj');bv=tree(*hat[:2]);cross=len(bv.overlap(tree(*h[:2])));near=exact_mesh_distance(h,hat);scalp=[p for p in surfaces(*h[:2],4) if p.z>=1.14];scalp_near=min(bv.find_nearest(p)[3] for p in scalp)
 return dict(triangle_crossings=cross,min_head_clearance=near,min_scalp_clearance=scalp_near,brim_low=min(p.z for p in hat[0]),official_brim_low=1.12,eye_line=1.02,eye_vertical_clearance=min(p.z for p in hat[0])-1.02,head_width_factors=[.90,1,1.07],note='Head and bound hat take the same headWide; Child takes the same global size factor.',pass_=cross==0 and near>=.008 and min(p.z for p in hat[0])>1.04)

def xmlcheck():
 root=ET.parse(HERE/'GWD5_Apparel_batch6.xml').getroot();errs=[];summ=[]
 for d in root:
  fields={q.tag for q in d};kind=d.tag;fields_allowed={'defName','apparel','slot','model','bodyModels','under','hides'} if kind=='IsoRim.ApparelModelDef' else {'defName','apparel','model','mount','tintMaterials'}
  if fields-fields_allowed:errs.append(str(fields-fields_allowed))
  if kind not in ['IsoRim.ApparelModelDef','IsoRim.WornGearDef']:errs.append(kind)
  if d.findtext('slot') not in [None,'Head','Body']:errs.append('slot')
  paths=[p.text for p in d.findall('model')]+[p.text for p in d.findall('bodyModels/*')]
  for p in paths:
   if not (ROOT/p).is_file():errs.append(p)
  if d.findtext('slot')=='Body' and set(p.tag for p in d.findall('bodyModels/*'))!=set(BUILDS):errs.append('missing body')
  summ.append(dict(type=kind,apparel=d.findtext('apparel'),slot=d.findtext('slot'),mount=d.findtext('mount'),under=d.findtext('under'),models=paths))
 return dict(bindings=summ,errors=errs,pass_=not errs)

report={'coordinate_frame':'Blender x right y front z up; exported OBJ -Z front +Y up','required_coat_clearance':.010,'geometry':{},'body_fits':{},'belt_fits':{},'notes':['All clearances are pre-BodyScales world units. Horizontal scaling is shared by body and clothing.','Exact minimum surface clearance checks vertex-to-triangle and all edge-to-edge pairs. Poke-through checks all unique vertices plus barycentric samples; triangle/triangle crossing tests are independent.','Native ObjLoader drop threshold is cross squared <1e-12, not area 1e-5; both are checked.']}
for path in sorted((ROOT/'Models').glob('apparel_gd_*.obj')):
 limits=(1100,2000) if 'windbreaker' in path.name else (450,700) if 'hat' in path.name else (450,650)
 report['geometry'][path.name]=audit(path,limits)
for b in BUILDS:
 report['body_fits'][b]=fit_body(b)
 for dressed in [False,True]:report['belt_fits'][b+('_coat' if dressed else '_bare')]=fit_belt(b,dressed)
report['hat_fit']=fit_hat();report['xml']=xmlcheck()
report['pass']=all(r['pass'] for r in report['geometry'].values()) and all(r['pass_'] for r in report['body_fits'].values()) and all(r['pass_'] for r in report['belt_fits'].values()) and report['hat_fit']['pass_'] and report['xml']['pass_']
approved=json.loads((HERE/'approved_hashes.json').read_text())
report['approved_assets_unchanged']=all(hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h for p,h in approved.items())
report['pass']=report['pass'] and report['approved_assets_unchanged']
old=json.loads((HERE/'v1_snapshot/verification.json').read_text())
report['waist_change_v1']={b:{field:{'v1':old['belt_fits'][b+'_coat'][field],'v2':report['belt_fits'][b+'_coat'][field],'reduction_percent':100*(1-report['belt_fits'][b+'_coat'][field]/old['belt_fits'][b+'_coat'][field])} for field in ['waist_half_width','waist_half_depth','sx','sz']} for b in ['fat','hulk']}
(HERE/'verification.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
assert report['pass'],'Batch 6 audit failed; inspect verification.json'
