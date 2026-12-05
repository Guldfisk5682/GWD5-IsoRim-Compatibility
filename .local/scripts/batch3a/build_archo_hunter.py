"""Threefold Archotech tripod with a full-volume chamfered pyramidal crystal."""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from geometry import *

def crystal(k):
    triangle=[Vector((math.cos(a),math.sin(a))) for a in [PI/6,5*PI/6,3*PI/2]]
    cut=[]
    for i,p in enumerate(triangle):
        cut.extend([p.lerp(triangle[(i-1)%3],.09),p.lerp(triangle[(i+1)%3],.09)])
    rings=[];verts=[];faces=[];mats=[]
    for radius,z in [(.285,.570),(.345,.610),(.072,1.030),(.048,1.055)]:
        rings.append([Vector((p.x*radius,p.y*radius,z-.07*p.y*radius)) for p in cut])
    for ring in rings:verts.extend(tuple(p) for p in ring)
    faces.append(tuple(range(5,-1,-1)));mats.append('archo_hunter_core_shade')
    faces.append(tuple(range(18,24)));mats.append('archo_hunter_core')
    socket_tri=[Vector(p) for p in [(.20,.63),(.80,.63),(.50,.30)]]
    socket=[]
    for i,p in enumerate(socket_tri):
        socket.extend([tuple(p.lerp(socket_tri[(i-1)%3],.08)),tuple(p.lerp(socket_tri[(i+1)%3],.08))])
    for band in range(3):
        for j in range(6):
            ids=(band*6+j,band*6+(j+1)%6,(band+1)*6+(j+1)%6,(band+1)*6+j)
            if band==1 and j%2==1:
                patches=[(socket,'archo_hunter_core_shade'),
                         ([(.27,.59),(.73,.59),(.50,.35)],'glow_archo_hunter_glyph')]
                vv,ff,mm=tess([(0,0),(1,0),(1,1),(0,1)],patches,[(.5,.48),(.3,.85),(.7,.85)])
                a,b,c,d=[Vector(verts[i]) for i in ids];normal=(b-a).cross(d-a).normalized();off=len(verts)
                for p in vv:
                    u,v=p;point=a.lerp(b,u).lerp(d.lerp(c,u),v)
                    poly=patches[0][0]
                    if inside(p,poly):point-=normal*min(.008,min(distseg(p,q,r) for q,r in zip(poly,poly[1:]+poly[:1]))*.08)
                    verts.append(tuple(point))
                faces.extend(tuple(off+i for i in f) for f in ff)
                mats.extend(m or 'archo_hunter_core' for m in mm)
            else:
                faces.append(ids);mats.append('archo_hunter_core_shade' if j%2==0 else 'archo_hunter_core')
    return k.mesh('archo_hunter_core',verts,faces,mats)

def build():
    pal={'archo_hunter_bronze':(.56,.50,.45),'archo_hunter_edge':(.40,.35,.31),
         'archo_hunter_core':(.62,.63,.42),'archo_hunter_core_shade':(.46,.48,.29),
         'glow_archo_hunter_glyph':(.88,.90,.18)}
    k=Kit('archo_hunter',pal)
    arm=[(-.12,.20),(-.20,.34),(-.16,.36),(-.15,.62),(-.075,.73),(0,.76),
         (.075,.73),(.15,.62),(.16,.36),(.20,.34),(.12,.20)]
    outline=[]
    for i in range(3):
        a=-2*PI*i/3
        outline.extend((.84*(x*math.cos(a)-y*math.sin(a)),.84*(x*math.sin(a)+y*math.cos(a))) for x,y in arm)
    rounded_prism(k,'archo_hunter_cradle',outline,lambda x,y:.45-.40*max(0,math.hypot(x,y)-.15)-.06*y,.19,'archo_hunter_bronze',bevel=.024,segments=1)
    core=crystal(k)
    for v in core.data.vertices:v.co.z-=.021
    return k.export('ArchoHunter','Drone_ArchoHunter',1500,None,[0,0,.64],
        ['120-degree threefold notched bronze tripod; full 0.19-cell thickness, crisp single-segment perimeter chamfer.',
         'Single closed chamfered triangular pyramid, 0.485-cell height, three recessed luminous face glyphs.',
         'Fixed Cutout palette; core seated above cradle with real clearance.'])
if __name__=='__main__':build()
