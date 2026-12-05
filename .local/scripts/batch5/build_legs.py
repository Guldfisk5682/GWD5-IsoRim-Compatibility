"""V3 radial stance, retaining the approved v2 torso and front limbs.

Middle legs descend laterally, with no fore/aft centreline displacement;
hind legs descend rearward/outward. Concentric spherical gimbals occupy new
radial chassis cups beneath the unchanged upper shoulder armor.
"""
from kit import *

def build():
    legs={key:preserved('annihilator_leg_'+key) for key in ('lf','rf')}
    stumps={key:preserved('annihilator_leg_'+key+'_dmg') for key in ('lf','rf')}
    for key in ('lm','lh'):
        pivot=Vector(PIVOTS[key]);foot=Vector((*FOOT_CENTERS[key],0))
        radial=Vector((foot.x-pivot.x,foot.y-pivot.y,0)).normalized()
        across=Vector(AXES[key]);length=(foot-pivot).xy.length
        width=1.22 if key=='lm' else 1.10
        outline=[(.30,-width*.58),(.49,-width*.82),(length*.83,-width),
                 (length+.25,-width*.87),(length+.39,-width*.54),
                 (length+.39,width*.54),(length+.25,width*.87),
                 (length*.83,width),(.49,width*.82),(.30,width*.58)]
        def polygon(points):return [tuple((pivot+radial*s+across*t).xy) for s,t in points]
        poly=polygon(outline)
        def progress(x,y):return ((x-pivot.x)*radial.x+(y-pivot.y)*radial.y)/length
        def top(x,y):return max(.72,pivot.z-.28-(pivot.z-1.0)*progress(x,y))
        def bottom(x,y):return max(0,(pivot.z-.92)*(1-progress(x,y)/.86))
        shell='steel' if key=='lh' else 'armor'
        parts=[slab(key+'_cupped_grounded_claw',poly,bottom,lambda x,y:top(x,y)-.14,'under',.055,'dark')]
        armor=clip_polygon(poly,pivot,radial,length+.20,False)
        parts.append(slab(key+'_radial_heavy_greave',armor,lambda x,y:top(x,y)-.43,top,shell,.075,'steel_hi' if key=='lh' else 'armor_edge'))
        for lo,hi,width_scale in ((.32,length*.55,.78),(length*.57,length+.12,.88)):
            panel=clip_polygon(clip_polygon(armor,pivot,radial,lo,True),pivot,radial,hi,False)
            panel=[tuple(pivot.xy+radial.xy*((Vector(p)-pivot.xy).dot(radial.xy))+across.xy*((Vector(p)-pivot.xy).dot(across.xy)*width_scale)) for p in panel]
            parts.append(slab(key+'_broad_beveled_shingle',panel,lambda x,y:top(x,y)+.045,lambda x,y:top(x,y)+.13,'steel_hi' if key=='lh' else 'armor_hi',.025,'steel' if key=='lh' else 'armor_edge'))
        parts.append(gimbal(key+'_seated_concentric_gimbal',pivot))
        # The throat exits below the retained cup before the radial leg splays.
        neck=pivot+radial*.43
        neck.z=top(neck.x,neck.y)-.24
        parts.append(beam(key+'_socket_neck',pivot,neck,.28,.26,'steel',.025))
        if key=='lm':
            def bar(w,h):return polygon([(length*.88+s,t) for s,t in [(-h,-w),(h,-w),(h,w),(-h,w)]])
            parts.append(slab(key+'_outboard_indicator_socket',bar(.36,.085),lambda x,y:top(x,y)+.15,lambda x,y:top(x,y)+.20,'recess',0))
            parts.append(slab(key+'_outboard_cyan_bar',bar(.28,.040),lambda x,y:top(x,y)+.205,lambda x,y:top(x,y)+.23,'glow_energy',0))
        else:
            p=pivot+radial*(length*.83)
            parts.append(box(key+'_rear_stabilizer_vent',(p.x,p.y,top(p.x,p.y)+.16),(.48,.19,.10),'recess',.015,math.atan2(radial.y,radial.x)))
        leg=join('annihilator_leg_'+key,parts)
        q=pivot+radial*.31+Vector((0,0,-.60))
        stump=join('annihilator_leg_'+key+'_dmg',[
            gimbal(key+'_broken_gimbal',pivot),
            beam(key+'_broken_socket_neck',pivot,q,.22,.20,'steel',.025),
            box(key+'_snapped_joint_block',q,(.50,.42,.38),'steel',.04),
            cylinder(key+'_broken_pin',q+across*.28,.10,.09,'rust',8,axis=across)])
        legs[key]=leg;stumps[key]=stump
        rkey='r'+key[1]
        legs[rkey]=mirror(leg,'annihilator_leg_'+rkey)
        stumps[rkey]=mirror(stump,'annihilator_leg_'+rkey+'_dmg')
    return legs,stumps
