"""V4 substantial crawler armor and six-legged insect: toroidal cowl, smooth claws, geodesic skin and wing bevels."""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from anatomy import *

def honeycomb(k):
    bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1)
    bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table()
    centers=[f.calc_center_median().normalized() for f in bm.faces];index={f:i for i,f in enumerate(bm.faces)}
    verts=[];faces=[];mats=[];midpoints={}
    def warp(v,scale=1):return (v.x*.31*scale,-.240+v.y*.285*scale,.360+v.z*.305*scale)
    verts.extend(warp(v,.997) for v in centers)
    for vertex in bm.verts:
        normal=vertex.co.normalized();t=normal.cross(Vector((0,0,1)))
        if t.length<.1:t=normal.cross(Vector((0,1,0)))
        t.normalize();b=normal.cross(t)
        fs=sorted(vertex.link_faces,key=lambda f:math.atan2(centers[index[f]].dot(b),centers[index[f]].dot(t)))
        ring=[index[f] for f in fs];inner=[]
        for oi in ring:
            p=(centers[oi]*.82+normal*.18).normalized();inner.append(len(verts));verts.append(warp(p))
        for j,a in enumerate(ring):
            bb=ring[(j+1)%len(ring)];edge=tuple(sorted((a,bb)))
            if edge not in midpoints:
                midpoints[edge]=len(verts);verts.append(warp((centers[a]+centers[bb]).normalized(),.997))
            mid=midpoints[edge];ii=inner[j];jj=inner[(j+1)%len(ring)]
            faces.extend([(a,mid,ii),(mid,jj,ii),(mid,bb,jj)]);mats.extend(['firefly_grid']*3)
        c=len(verts);verts.append(warp(normal))
        for j,a in enumerate(inner):faces.append((a,inner[(j+1)%len(inner)],c));mats.append('firefly_faction')
    bm.free();return k.mesh('firefly_abdomen',verts,faces,mats)

def build():
    pal=palette('firefly',(.58,.66,.46));pal['firefly_grid']=(.25,.31,.20);pal['firefly_lens_hi']=(.29,.315,.31)
    k=Kit('firefly',pal);s='firefly_shell';d='firefly_dark';f='firefly_faction';lens='firefly_lens'
    abdomen=honeycomb(k)
    head=loft(k,'firefly_head',[(.157,.255,.150,.40,s),(.18,.275,.170,.40,s),(.25,.285,.175,.40,s),
        (.325,.29,.18,.40,s),(.39,.278,.17,.40,s),(.420,.251,.150,.40,s),
        (.437,.226,.129,.40,s),(.441,.205,.111,.40,'firefly_rim'),(.458,.186,.104,.40,lens),
        (.488,.13,.076,.40,lens),(.501,.05,.031,.40,lens),(.503,0,0,.40,lens)],s,n=32)
    # A restrained upper crescent is actual native vertex material, not a preview-only effect.
    for p in head.data.polygons:
        if p.material_index==list(k.mats).index(lens) and .452<p.center.y<.485 and p.center.z>.466 and -.12<p.center.x<-.035:
            p.material_index=list(k.mats).index('firefly_lens_hi')
    thorax=crawler_cowl(k,'firefly_thorax',s,cy=-.24,cz=.375,n=32)
    clean_native_slivers(thorax)
    collar=loft(k,'firefly_collar',[(.090,.265,.185,.40,d),(.098,.272,.192,.40,d),
        (.143,.264,.165,.40,d),(.151,.252,.149,.40,d)],d,n=24)
    for side in [-1,1]:
        for j,(y,x,z,xx2,parent) in enumerate([(.27,.27,.29,.43,head),(.117,.28,.26,.44,collar),(-.09,.35,.25,.45,thorax)]):
            points=[(side*x,y,z),(side*(xx2+.035),y+.005,z-.015),
                (side*(xx2+.010),y+.050,.055),(side*(xx2-.110),y+.075,.004)]
            leg=claw(k,f'firefly_leg_{side}_{j}',points,d,radius=.035,n=10,steps=7,ground=True)
            seat(leg,parent,.007)
            bottom=min(v.co.z for v in leg.data.vertices)
            for v in leg.data.vertices:v.co.z-=bottom
    outer=[(0,0),(.72,.12),(.97,.49),(.85,.75),(1,.99),(.83,1.43),(.08,1.27),(-.08,.35)]
    patches=[]
    for path in [[(.14,.19),(.20,.51),(.38,.64),(.35,1.08),(.11,1.17)],
                 [(.79,.42),(.62,.57),(.62,.88),(.48,1.05),(.74,1.18)],[(.34,.82),(.10,.86)]]:
        patches.append((stroke(path,.033),f))
    for x,y in [(.17,1.15),(.72,1.17)]:patches.extend([(circle(x,y,.060,n=16),f),(circle(x,y,.031,n=16),s)])
    for side in [-1,1]:
        wing=panel(k,'firefly_wing_'+str(side),outer,
            lambda u,v,side=side:(side*(.270+.34*u+.11*v),.015-.26*v-.46*u+.12*math.sin(PI*u)-.09*v*u,
                .640+.44*v+.030*math.sin(PI*u)),.048,s,patches,[(.48,.28),(.45,.95)],bevel=.055)
        seat(wing,thorax,.007)
    return k.export('Firefly','Mech_Firefly',4200,f,[0,.40,.40],
        ['V4 preserved 32-segment compound cowl with rounded ivory lip, crisp inner bezel and convex black visor.',
         '42 curved geodesic cells, subdivided shared mortar arcs and smooth spherical envelope.',
         'Six grounded tapered Bezier legs attach under head, broad dark thoracic band and rear skirt; wings retain their circuit chamfers.',
         'Full-sized hollow crawler carapace wraps the front/upper half of the honeycomb sphere and ends at a diagonal rear opening.'])
if __name__=='__main__':build()
