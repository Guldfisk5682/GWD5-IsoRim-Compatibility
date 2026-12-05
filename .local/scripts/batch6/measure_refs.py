import sys
sys.dont_write_bytecode=True
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import *
report={'axes':'OBJ -Z forward; Blender +Y forward; +Y OBJ / +Z Blender up','refs':{}}
names=['person_head','person_hat_bowler_hat','person_belt_shield']+[f'person_{b}_{k}' for b in BUILDS for k in ['upper','lower','duster']]
for name in names:
 path=ISO/'Models'/(name+'.obj');v,f,m,mtls=read_obj(path);bb=bbox(v)
 heights=sorted(set([round(p.z,6) for p in v]+[.27,.28,.30,.32,.35,.40,.50,.58,.66,.70,.739]))
 cs={}
 for z in heights:
  if bb[2][0]<z<bb[2][1]:
   s=section(v,f,z);pts=[p for seg in s for p in seg]
   if pts:cs[str(z)]={'bounds_xy':bbox(pts)[:2],'radial_32':contour(v,f,z),'segments':[[list(p) for p in seg] for seg in s]}
 report['refs'][name]=dict(source=str(path),sha256=hashlib.sha256(path.read_bytes()).hexdigest(),bounds_blender=bb,bounds_obj=[bb[0],bb[2],[-bb[1][1],-bb[1][0]]],materials=sorted(set(m)),mtllib=mtls,triangles=len(f),components=[dict(vertices=len(p),bounds=bbox(p)) for p,fs in components(v,f)],sections=cs)
# Pairwise true nearest-distance and triangle crossing audit, interpreted not a fit gate on stock assets.
for b in BUILDS:
 u=read_obj(ISO/'Models'/f'person_{b}_upper.obj');d=read_obj(ISO/'Models'/f'person_{b}_duster.obj');dt=tree(*d[:2]);ut=tree(*u[:2])
 report['refs'][f'person_{b}_duster']['stock_upper_distance']=min(dt.find_nearest(p)[3] for p in u[0])
 report['refs'][f'person_{b}_duster']['stock_upper_triangle_crossings']=len(dt.overlap(ut))
head=read_obj(ISO/'Models/person_head.obj');ht=tree(*head[:2])
for name in ['person_hat_bowler_hat']:
 model=read_obj(ISO/'Models'/(name+'.obj'));mt=tree(*model[:2]);report['refs'][name]['head_nearest_vertex_gap']=min(mt.find_nearest(p)[3] for p in head[0]);report['refs'][name]['head_triangle_crossings']=len(mt.overlap(ht))
for b in BUILDS:
 lower=read_obj(ISO/'Models'/f'person_{b}_lower.obj');upper=read_obj(ISO/'Models'/f'person_{b}_upper.obj');ut=tree(*upper[:2])
 report['refs'][f'person_{b}_lower']['upper_seam_vertex_distance']=min(ut.find_nearest(p)[3] for p in lower[0])
 report['refs'][f'person_{b}_upper']['vertical_neck_gap_to_head']=min(p.z for p in head[0])-max(p.z for p in upper[0])
report['body_scales_blender']=BODY_SCALES
report['notes']=['Child selects thin; BodyScales.Child is identity, then People.SizeFor applies life-stage uniform scaling.','GD_BlackWindbreaker_Fat_south.png has no nontransparent pixels.','Installed ObjLoader.Load skips cross-product squared <1e-12 (area <5e-7); Batch 6 enforces the requested stricter 1e-5 area gate.']
(HERE/'reference_measurements.json').write_text(json.dumps(report,indent=2))
print('MEASURED',len(names),'reference meshes with exact triangle-plane cross sections')
