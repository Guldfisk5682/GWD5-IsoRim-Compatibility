"""Four compact solid four-lug orbital emitters; closed shared-face lens."""
import sys,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from noir_apparel_kit import *

def build():
    clear_scene();m=mats()
    for kind,color in [('charge','cyan'),('emp','white'),('bomb','yellow'),('inferno','red')]:
        s=surface();rr=[];n=24
        stations=[(-.085,.108),(-.066,.134),(.015,.140),(.046,.128),(.053,.109),(.045,.083),(.062,.068),(.073,.039)]
        for k,(y,r) in enumerate(stations):
            pts=[]
            for i in range(n):
                a=i*math.tau/n
                lug=1.13 if i%6 in (1,2,3) and k in (1,2) else 1
                pts.append((r*math.sin(a)*lug,y,.0+r*math.cos(a)*lug))
            rr.append(s.ring(pts))
        s.cap(rr[0],(0,-.085,0),'gun_dark')
        for k,(a,b) in enumerate(zip(rr,rr[1:])):
            material='gun_dark' if k in (0,2) else 'gun_body' if k in (1,3) else 'steel' if k==4 else 'cyan'
            s.bridge(a,b,material)
        s.cap(rr[-1],(0,.079,0),'cyan')
        obj=s.object('floating_cannon_'+kind,m)
        # Replace the shared lens channel by this emitter's own native glow.
        for i,mat in enumerate(list(obj.data.materials)):
            if mat.name=='glow_noir_cyan':obj.data.materials[i]=m['glow_noir_'+color]
        for v in obj.data.vertices:
            x,y,z=v.co;v.co=(y,-x,z)
        export_model('floating_cannon_'+kind,[obj],obj,[],0,
            dict(centered_weapon=True,defName='R3D_GWD5_FloatingCannon_'+dict(charge='Charge',emp='EMP',bomb='Bomb',inferno='Inferno')[kind],
                 thingDef=dict(charge='Gun_ChargeBlasterFloatingTurret',emp='Gun_EMPFloatingTurret',bomb='Gun_ExplodeFloatingTurret',inferno='Gun_InfernoCannonFloatingTurret')[kind]),False)
        bpy.data.objects.remove(obj,do_unlink=True)
if __name__=='__main__':build()
