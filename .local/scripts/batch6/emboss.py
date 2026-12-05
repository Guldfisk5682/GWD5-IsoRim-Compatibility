"""Constrained surface tessellation: silver relief belongs to the cloth skin.
This removes internal ornament skins that produce native outline spikes.
"""
import sys
sys.dont_write_bytecode=True
from common import *
from mathutils.geometry import delaunay_2d_cdt

def emboss_back(s,t,main,project):
 def cloth_point(x,z,lift):
  for r in range(len(main)-1):
   z0=main[r][0].z;z1=main[r+1][0].z
   if z0-1e-6<=z<=z1+1e-6:
    u=max(0,min(1,(z-z0)/(z1-z0)))
    for j in range(4,11):
     a=main[r][j].lerp(main[r+1][j],u);b=main[r][j+1].lerp(main[r+1][j+1],u)
     if min(a.x,b.x)-2e-6<=x<=max(a.x,b.x)+2e-6:
      q=max(0,min(1,(x-a.x)/(b.x-a.x))) if abs(b.x-a.x)>1e-9 else .5
      return (x,a.y+(b.y-a.y)*q-lift,z)
  raise AssertionError(('back panel coordinate',t.build,x,z))
 project=cloth_point
 n=len(main[0]);nr=len(main);columns=list(range(4,12));coords=[];orig=[];lookup={};edges=[];faces=[];features=[]
 def vertex(x,z,original=None):
  key=(round(x,7),round(z,7))
  if key in lookup:return lookup[key]
  idx=len(coords);lookup[key]=idx;coords.append(Vector((x,z)));orig.append(original);return idx
 grid=[]
 for r,row in enumerate(main):grid.append([vertex(row[j].x,row[j].z,r*2*n+2*j) for j in columns])
 for r in range(nr):
  for j in range(len(columns)-1):edges.append((grid[r][j],grid[r][j+1]))
 for r in range(nr-1):
  for j in range(len(columns)):edges.append((grid[r][j],grid[r+1][j]))
 boundary=grid[0]+[row[-1] for row in grid[1:]]+list(reversed(grid[-1][:-1]))+[row[0] for row in reversed(grid[1:-1])]
 def ccw(poly):
  area=sum(coords[a].x*coords[b].y-coords[b].x*coords[a].y for a,b in zip(poly,poly[1:]+poly[:1]))
  return poly if area>0 else list(reversed(poly))
 faces.append(ccw(boundary))
 def stripe(points,width=.013):
  pts=[Vector(p) for p in points];left=[];right=[];ridge=[]
  for i,p in enumerate(pts):
   tangent=(pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]).normalized();d=Vector((-tangent.y,tangent.x))*width/2
   left.append(vertex(*(p-d)));right.append(vertex(*(p+d)));ridge.append(vertex(*p))
  faces.append(ccw(left+list(reversed(right))))
  edges.extend(zip(ridge,ridge[1:]));edges.extend([(left[0],ridge[0]),(ridge[0],right[0]),(left[-1],ridge[-1]),(ridge[-1],right[-1])])
  features.append(('stripe',pts,width))
 def polygon(poly):
  ids=[vertex(x,z) for x,z in poly];faces.append(ccw(ids));cx=sum(x for x,z in poly)/len(poly);cz=sum(z for x,z in poly)/len(poly);center=vertex(cx,cz)
  for i in ids:edges.append((center,i))
  features.append(('jewel',[Vector((x,z)) for x,z in poly],.0))
 factor=t.ub[0][1]/.231
 def cubic(p0,p1,p2,p3,count):
  return [(1-u)**3*Vector(p0)+3*(1-u)**2*u*Vector(p1)+3*(1-u)*u*u*Vector(p2)+u**3*Vector(p3) for u in [i/count for i in range(count+1)]]
 for sign in [-1,1]:
  wing=cubic((0,.594),(.055,.601),(.135,.571),(.160,.622),12)
  stripe([(sign*p.x*factor,p.y) for p in wing])
  stripe([(sign*(.082+.050*math.cos(math.radians(130-290*i/18)))*factor,.515+.064*math.sin(math.radians(130-290*i/18))) for i in range(19)])
 polygon([(0,.613),(.012,.596),(0,.580),(-.012,.596)])
 polygon([(0,.578),(.011,.551),(.006,.536),(-.006,.536),(-.011,.551)])
 vv,ee,ff,vo,eo,fo=delaunay_2d_cdt(coords,edges,faces,1,.00075,True)
 def height(p):
  best=0
  for kind,pp,width in features:
   if kind=='stripe':
    distance=10
    for a,b in zip(pp,pp[1:]):
     d=b-a;q=max(0,min(1,(p-a).dot(d)/d.length_squared));distance=min(distance,(p-a-d*q).length)
    best=max(best,.0058*math.exp(-(distance/.040)**2))
   else:
    cx=sum(x.x for x in pp)/len(pp);cz=sum(x.y for x in pp)/len(pp);rx=max(abs(x.x-cx) for x in pp);rz=max(abs(x.y-cz) for x in pp)
    best=max(best,.0058*math.exp(-((p.x-cx)**2+(p.y-cz)**2)/(.032**2)))
  return best
 out=[]
 for i,p in enumerate(vv):
  original=next((orig[j] for j in vo[i] if j<len(orig) and orig[j] is not None),None)
  if original is not None:
   x,y,z=s.v[original];q=Vector((x,z));h=height(q)
   if h>1e-7:s.v[original]=(x,y-h,z)
   out.append(original)
  else:out.append(s.vert(project(p.x,p.y,height(p))))
 # Remove only the original outer back quads. Inner skin and every boundary
 # retain their original indices; the replacement is one connected closed coat.
 remove={2*(r*(n-1)+j) for r in range(nr-1) for j in range(4,11)}
 s.f=[face for i,face in enumerate(s.f) if i not in remove];s.m=[mat for i,mat in enumerate(s.m) if i not in remove]
 for i,face in enumerate(ff):
  if 0 not in fo[i]:continue
  material='glow_gd_scroll' if any(j>0 for j in fo[i]) else ('gd_shadow' if sum(vv[j].y for j in face)/len(face)<.085 else 'gd_charcoal')
  s.face([out[j] for j in face],material)
 print('INTEGRATED_BACK',t.build,'triangles',len(ff),'new vertices',len(vv))
