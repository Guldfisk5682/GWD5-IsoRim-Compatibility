"""Build GWD5 Marine Lancer, both calibrated mounts and standalone weapons.

Proportions and upper/fixed hierarchy derive from the proven vanilla Lancer.
R-channel paint boundaries are explicit, warped shell edge loops.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from batch1_common import *
from batch1_weapons import charge,psy

F='marine_lancer'
WAIST=(0,0,.915)
MOUNT=(.43,.10,1.04)

def lower(mats):
    s=Surface(F)
    s.egg((0,-.01,.225),(.28,.34,.225),'under',16,(-65,-40,-15,15,40,65))
    # Rounded wheel pod. Each shell ring explicitly contains both chevron edges.
    stations=[(.205,.31,.33,48,88),(.245,.405,.42,43,88),(.355,.435,.47,31,77),
              (.485,.419,.445,19,61),(.615,.352,.38,7,42),(.715,.24,.26,3,27),(.768,.13,.14,3,27)]
    drops=(.15,.13,.075,.035,.015,0,0)
    def profile(t):
        j=min(int(t),5);f=t-j
        return [a+(b-a)*f for a,b in zip((*stations[j],drops[j]),(*stations[j+1],drops[j+1]))]
    def point(theta,t):
        z,rx,ry,a,b,drop=profile(t);theta=math.radians(theta)
        return (rx*math.sin(theta),ry*math.cos(theta),z-drop*max(0,math.cos(theta))**.75)
    rr=[]
    for k,(z,rx,ry,a,b) in enumerate(stations):
        aa=[0,a/2,a,(a+b)/2,b,(b+90)/2,90,120,150,180,210,240,270,360-(b+90)/2,360-b,360-(a+b)/2,360-a,360-a/2]
        rr.append(s.ring(point(t,k) for t in aa))
    s.cap(rr[0],(0,0,.24),'shade')
    for k,(a,b) in enumerate(zip(rr,rr[1:])):
        for i in range(len(a)):
            if i in (0,1,8,9,16,17):continue
            s.face((a[i],a[(i+1)%len(a)],b[(i+1)%len(a)],b[i]),'faction' if i in (2,3,14,15) and k<5 else 'shell')
    s.cap(rr[-1],(0,0,.79),'shell')
    # Circular grey ports are flush, shared faces on the curved armor. This
    # avoids inverted-hull fragments from a separate embedded cylinder rim.
    for front in (True,False):
        us=(-1,-.5,0,.5,1) if front else (-1,0,1)
        border=[(-1,t) for t in range(7)]+[(u,6) for u in us[1:]]+[(1,t) for t in reversed(range(6))]+[(u,0) for u in reversed(us[1:-1])]
        def mapped(p):
            theta=p.x*profile(p.y)[3] if front else 180+p.x*30
            return point(theta,p.y)
        markings=[(rect(-1,1,t,t+1),'shell') for t in range(6)]
        markings += [(rect(u,v,0,6),'shell') for u,v in zip(us,us[1:])]
        def port_ring(zc,r):
            ring=[]
            for x,z in circle(0,zc,r,n=14):
                lo,hi=0.,6.
                for _ in range(35):
                    t=(lo+hi)/2;rx=profile(t)[1]
                    theta=math.degrees(math.asin(x/rx))
                    if not front:theta=180-theta
                    if point(theta,t)[2]<z:lo=t
                    else:hi=t
                t=(lo+hi)/2;angle=math.degrees(math.asin(x/profile(t)[1]))
                ring.append((angle/profile(t)[3] if front else -angle/30,t))
            return ring
        for zc,r in ([(.535,.059),(.32,.059)] if front else [(.36,.057)]):
            markings += [(port_ring(zc,r),'dark'),(port_ring(zc,r*.76),'hub')]
        s.panel_cap(border,markings,mapped,'shell')
    s.tube((0,0,.765),(0,0,.90),.105,'dark',12)
    # Untinted rear armor cheeks enclose the roller at both flanks. Besides
    # matching the north sprite's low ivory hem, they hide the front chevrons
    # from the north, where the supplied R-channel mask is completely black.
    for side in (-1,1):
        s.egg((side*.28,-.12,.19),(.13,.24,.11),'shell',12,(-55,-20,20,55))
    # Recessed grey hubs with dark machined rims.
    for side in (-1,1):
        s.disc((side*.421,.025,.442),(side,0,.08),.102,.027,n=14)
        s.tube((side*.405,-.15,.56),(side*.457,-.17,.60),.035,'dark',8)
    # Paired dark dorsal lugs, peeking above the upper-front curvature.
    for x in (-.10,.10): s.egg((x,.157,.741),(.033,.043,.041),'dark',8,(-50,0,50))
    return s.object(F+'_body',mats)

def torso(mats):
    s=Surface(F)
    aa=[math.radians(a) for a in (0,20,40,60,80,100,130,155,180,205,230,260,280,300,320,340)]
    stations=[(.935,.185,.17),(.966,.258,.22),(1.013,.274,.235),(1.075,.25,.211),(1.16,.18,.155),(1.205,.095,.09)]
    rr=[]
    for k,(z,rx,ry) in enumerate(stations):
        pts=[]
        for a in aa:
            # U-shaped band is low at the center and rises towards both chest flanks.
            zz=z
            if k in (1,2):
                rise=.010 if k==1 else .067
                zz+=rise*(1-math.cos(a)) if math.cos(a)>.1 else rise*.82
            pts.append((rx*math.sin(a),.035+ry*math.cos(a),zz))
        rr.append(s.ring(pts))
    s.cap(rr[0],(0,.035,.926),'shade')
    for k,(a,b) in enumerate(zip(rr,rr[1:])):
        for i in range(len(a)):
            front=math.cos((aa[i]+(aa[(i+1)%len(a)] if i<len(a)-1 else math.tau))/2)>.24
            s.face((a[i],a[(i+1)%len(a)],b[(i+1)%len(a)],b[i]),'faction' if k==1 and front else 'shell')
    s.cap(rr[-1],(0,.03,1.22),'shell')
    s.tube((0,.025,1.195),(0,.025,1.242),.061,'dark',10)
    # Fixed mount sleeve: the right-side gun retains clearance during recoil.
    s.tube((.285,.10,1.04),(.325,.10,1.04),.035,'dark',10)
    # Heavy layered tactical pack, separated from the head and lower pod.
    s.slab(rect(-.29,.29,.94,1.185),-.50,-.275,'pack',.036,axis='y')
    pack=[(-.265,1.16),(.265,1.16),(.265,1.35),(.205,1.43),(-.205,1.43),(-.265,1.35)]
    traces=[(stroke([(-.23,1.215),(-.12,1.215),(-.12,1.275),(.025,1.275),(.025,1.33),(.22,1.33),(.235,1.365)],.018),'lime'),
            (stroke([(.09,1.275),(.15,1.215),(.235,1.215)],.016),'lime'),
            (circle(.025,1.33,.045,n=12),'lime'),(circle(.025,1.33,.026,n=12),'pack_dark'),
            (rect(-.21,-.09,1.227,1.246),'lime')]
    s.slab(pack,-.47,-.278,'pack_dark',.026,traces,axis='y')
    # Lime circuitry continues around the right side panel.
    side=[(-.465,1.17),(-.286,1.17),(-.286,1.35),(-.365,1.40),(-.465,1.36)]
    stripes=[(stroke([(-.443,1.21),(-.40,1.21),(-.40,1.27),(-.31,1.27),(-.31,1.34)],.016),'lime'),
             (circle(-.39,1.34,.026,n=10),'lime')]
    s.slab(side,.266,.293,'pack',.012,stripes)
    s.tube((-.258,-.35,1.35),(-.307,-.365,1.64),.025,'dark',8,r_end=.022)
    s.disc((-.258,-.35,1.35),(0,0,1),.037,.028,'pack','pack',10)
    return s.object(F+'_upper',mats)

def helmet(mats):
    s=Surface(F)
    rr=[]
    for z,rx,ry in [(1.267,.087,.095),(1.31,.15,.17),(1.40,.189,.224),(1.50,.184,.21),(1.58,.14,.15),(1.622,.072,.078)]:
        rr.append(s.ring((rx*math.cos(i*math.tau/16),.005+ry*math.sin(i*math.tau/16),z) for i in range(16)))
    s.cap(rr[0],(0,.005,1.255),'shell')
    for k,(a,b) in enumerate(zip(rr,rr[1:])): s.bridge(a,b,'visor' if k==4 else 'shell')
    s.cap(rr[-1],(0,.005,1.64),'visor')
    visor=[(-.142,1.49),(-.105,1.555),(.105,1.555),(.142,1.49),(.111,1.36),(0,1.285),(-.111,1.36)]
    marks=[(circle(-.052,1.466,.025,n=12),'cyan'),(circle(-.052,1.466,.011,n=10),'visor'),
           (rect(.012,.078,1.455,1.47),'cyan'),(rect(-.016,.078,1.411,1.427),'cyan')]
    before=len(s.vertices)
    s.slab(visor,.215,.246,'visor',.009,marks,axis='y')
    for j in range(before,len(s.vertices)):
        x,y,z=s.vertices[j]; s.vertices[j]=(x,y-.23*(z-1.43)-.06*(x/.142)**2,z)
    for side in (-1,1): s.disc((side*.182,-.025,1.43),(side,0,0),.053,.026,'shade','shell',10)
    return s.object(F+'_head',mats)

def main():
    clear_scene(); pal=palette(F); mats=make_materials(pal)
    body=fuse_components(lower(mats)); upper=torso(mats); head=helmet(mats)
    gun=charge(F,mats,F+'_weapon_charge',*(),x=MOUNT[0],y=MOUNT[1],z=MOUNT[2])
    psi=psy(F,mats,F+'_weapon_psy',x=MOUNT[0],y=MOUNT[1],z=MOUNT[2])
    parts=[entry(upper,'upper',WAIST),entry(head,'fixed',(0,0,1.26),parent=upper.name),
           entry(gun,'weapon',MOUNT,parent=upper.name,weapon='Gun_MarineChargeLance'),
           entry(psi,'weapon',MOUNT,parent=upper.name,weapon='Gun_MarinePsyLance')]
    base=finish([body,upper,head,gun,psi],pal,F+'.mtl',F,body,parts,[F+'_faction'],
           preview={'front_ortho_scale':1.93,'head_target':(0,.03,1.43),'head_ortho_scale':.65},
           extra={'defName':'R3D_GWD5_MarineLancer','thingDef':'Mech_MarineLancer',
                  'equipment_variants':['Gun_MarineChargeLance','Gun_MarinePsyLance'],
                  'reference_scale':1.2})
    # Renderer manifests show one equipment variant at a time, as the game does.
    for suffix,equip in [('charge','Gun_MarineChargeLance'),('psy','Gun_MarinePsyLance')]:
        variant=dict(base); variant['parts']=[p for p in parts if p.get('weapon',equip)==equip]
        variant['preview_equipment']=equip
        save_manifest(str(HERE/('manifest_'+F+'_'+suffix+'.json')),variant)
    standalone(gun,'weapon_marine_charge_lance',F+'.mtl',pal,F)
    standalone(psi,'weapon_marine_psy_lance',F+'.mtl',pal,F)

if __name__=='__main__': main()
