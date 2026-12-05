"""Measure actual rear strap-to-cloak radial gaps at native belt height."""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import *

def intersections(lines,a):
 d=Vector((math.sin(a),math.cos(a)));out=[]
 for p,q in lines:
  u=Vector((p.x,p.y));e=Vector((q.x-p.x,q.y-p.y));det=d.x*e.y-d.y*e.x
  if abs(det)<1e-10:continue
  rr=(u.x*e.y-u.y*e.x)/det;ss=(u.x*d.y-u.y*d.x)/det
  if rr>0 and -1e-7<=ss<=1+1e-7:out.append(rr)
 return out

result={}
belt=read_obj(ROOT/'Models/apparel_gd_polarized_light.obj')
for b in ['fat','hulk']:
 u=read_obj(ISO/'Models'/f'person_{b}_upper.obj');l=read_obj(ISO/'Models'/f'person_{b}_lower.obj');scale=BODY_SCALES[b];data={}
 for version,path in [('v1',HERE/'v1_snapshot'/f'apparel_gd_black_windbreaker_{b}.obj'),('v2',ROOT/'Models'/f'apparel_gd_black_windbreaker_{b}.obj')]:
  c=read_obj(path);_,_,sx,sy=waist(u,l,c)
  cv=[Vector((p.x*scale[0],p.y*scale[1],p.z)) for p in c[0]]
  bv=[Vector((p.x*sx*scale[0],p.y*sy*scale[1],p.z)) for p in belt[0]]
  cloth=section(cv,c[1],.296);strap=section(bv,belt[1],.296);gaps=[]
  for deg in list(range(110,161,2))+list(range(200,251,2)):
   a=math.radians(deg);cr=intersections(cloth,a);br=intersections(strap,a)
   if cr and br:gaps.append(min(br)-max(cr))
  assert len(gaps)==52 and min(gaps)>0,(b,version,gaps)
  data[version]={'rear_corner_samples':len(gaps),'mean_radial_gap':sum(gaps)/len(gaps),'max_radial_gap':max(gaps),'min_radial_gap':min(gaps)}
 data['mean_gap_reduction_percent']=100*(1-data['v2']['mean_radial_gap']/data['v1']['mean_radial_gap'])
 assert data['mean_gap_reduction_percent']>0,data
 result[b]=data
(HERE/'waist_v2_comparison.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result,indent=2))
