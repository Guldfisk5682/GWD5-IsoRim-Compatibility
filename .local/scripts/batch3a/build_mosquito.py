"""V4: exactly three surgical transforms of the approved v3 mesh topology."""
import sys,json,math
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from anatomy import *
from mathutils import Matrix

def build():
    k=Kit('mosquito',palette('mosquito'));f='mosquito_faction'
    data=json.loads((HERE/'mosquito_v3_meshes.json').read_text())
    for part in data['parts']:k.mesh(part['name'],part['vertices'],part['faces'],part['materials'])
    nose=next(ob for ob in k.objs if ob.name=='mosquito_nose')
    cy=min(v.co.y for v in nose.data.vertices)
    specs=[(0,-.32,.15,.23,.012),(-.40,-.25,.075,.105,.006),(.40,-.25,.075,.105,.006)]
    for v in nose.data.vertices:
        if v.co.y<=cy+.0001:continue
        x=v.co.x/.214;z=(v.co.z-.41)/.209
        lift=max(dome_height(x,z,s) for s in specs)
        if lift<=0:continue
        y=math.sqrt(max(0,1-x*x-z*z))
        normal=Vector((x/.214,y/.35,z/.209)).normalized()
        v.co=Vector((v.co.x,cy+.35*y,v.co.z))+normal*lift
    # This one common bend moves the abdomen, rear armor and its tucked claws
    # together. The front ring, intakes and all X/Y coordinates stay unchanged.
    for ob in k.objs:
        if any(t in ob.name for t in ['torso','claw_','tail_plate','exhaust']):
            for v in ob.data.vertices:
                t=max(0,min(1,(-v.co.y-.15)/.61))
                v.co.z+=.055*math.sin(PI*t)-.065*t
    parents=[ob for ob in k.objs if 'wing_' not in ob.name]
    for side in [-1,1]:
        pair=[ob for ob in k.objs if ob.name.startswith(f'mosquito_wing_{side}_')]
        pivot=Vector(data['wing_pivots'][str(side)]);rot=Matrix.Rotation(math.radians(-35),3,'X')
        for ob in pair:
            for v in ob.data.vertices:v.co=pivot+rot@(v.co-pivot)
        fit_lateral(pair,parents,side,.007)
    return k.export('Mosquito','Mech_Mosquito',3600,f,[0,.48,.42],
        ['V4 approved v3 vertices/triangles/materials as the fixed source; only three anatomical transforms.',
         'Three slightly raised convex nose lenses replace the recessed sensors.',
         'Paired wings pitch upward to 20-30 degrees while preserving their exact camber, bevels and relative layering.',
         'Abdomen, tucked claws and dorsal petals share a gentle monotonic downward centerline toward the tail.',
         'Original palettes, rings, intakes, petal shapes, wing stripes, claw profiles and all triangle indices are retained.'])
if __name__=='__main__':build()
