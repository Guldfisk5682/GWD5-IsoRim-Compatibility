import sys
sys.dont_write_bytecode=True
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from verify_batch5 import read_obj
from mathutils import Vector
from mathutils.bvhtree import BVHTree
v,f,*_=read_obj(Path('Models/annihilator_joints.obj'))
tv,tf,*_=read_obj(Path('Models/annihilator_torso.obj'))
tree=BVHTree.FromPolygons(tv,tf,all_triangles=True)
adj={i:set() for i in range(len(v))}
for a,b,c in f:
 for x,y in ((a,b),(b,c),(c,a)):adj[x].add(y);adj[y].add(x)
unseen=set(adj)
while unseen:
 seed=unseen.pop();todo=[seed];comp={seed}
 while todo:
  for x in adj[todo.pop()]:
   if x in unseen:unseen.remove(x);comp.add(x);todo.append(x)
 faces=[face for face in f if face[0] in comp]
 hits=BVHTree.FromPolygons(v,faces,all_triangles=True).overlap(tree)
 if hits:
  bounds=[[round(min(v[i][j] for i in comp),3),round(max(v[i][j] for i in comp),3)] for j in range(3)]
  print('JOINT_COMPONENT',len(faces),'tris; OBJ bounds',bounds,'hits',len(hits))
