"""Original Batch 9 geometry; read-only reference assets are never modified."""
import sys
sys.dont_write_bytecode = True
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit_batch9 import *
import random

def master_leg():
    p=[]
    # Single swept and articulated module; every radial leg uses this mesh.
    p.append(cyl('hip_bushing',(0,0,3.02),.38,.74,'exo_dark',10,(0,1,0)))
    p.append(sweep('recessed_femur_understrut',[(.13,3.0,.55,.40),(.65,3.06,.52,.38),(1.30,3.0,.45,.34),(1.63,2.76,.40,.34)],'exo_dark'))
    p.append(sweep('arched_femur_shield',[(.12,3.25,.82,.35),(.47,3.48,1.16,.46),(.94,3.52,1.25,.45),(1.40,3.30,1.08,.43),(1.68,2.97,.85,.33)],'exo_armor',8,
                   ['exo_edge','exo_high','exo_high','exo_armor','exo_armor','exo_edge','exo_edge','exo_edge']))
    p.append(cyl('rounded_knee_drum',(1.68,0,2.72),.43,.91,'exo_dark',12,(0,1,0)))
    for s in (-1,1):
        p.append(cyl('recessed_knee_bolt_cap',(1.68,s*.474,2.72),.28,.06,'exo_edge',10,(0,1,0),.012))
    p.append(sweep('curved_sickle_greave',[(1.76,2.78,.88,.38),(2.04,2.58,1.08,.53),(2.36,2.20,1.12,.53),
                   (2.68,1.70,1.02,.48),(2.95,1.13,.84,.40),(3.17,.57,.65,.32),(3.34,.18,.40,.22)],'exo_armor',8,
                   ['exo_high','exo_high','exo_armor','exo_armor','exo_edge','exo_dark','exo_dark','exo_edge']))
    p.append(sweep('grounded_iron_claw',[(3.14,.48,.52,.25),(3.36,.18,.46,.23),(3.43,.055,.28,.11)],'exo_dark',8))
    # True planar sole rather than clamping an entire sweep onto the floor.
    p.append(slab('claw_planar_sole',[(3.22,-.21),(3.43,-.16),(3.54,-.08),(3.54,.08),(3.43,.16),(3.22,.21)],0,.105,'exo_dark',.025,'exo_dark'))
    o=join('exostrider_leg_master',p)
    # Fitted heavy planform, applied to the ONE master mesh before instancing.
    for v in o.data.vertices:
        x=v.co.x;stations=[(-.4,1),(.3,2.3511),(1.25,2.3511),(1.8,1.9825),(2.6,2.3),(3.2,1),(3.54,1)]
        width=1
        for (a,u),(b,w) in zip(stations,stations[1:]):
            if a<=x<=b:width=u+(w-u)*(x-a)/(b-a);break
        v.co.y=v.co.y*width+.2499*math.sin(max(0,min(1,x/3.54))*math.pi)**2
    return o

def plate(name,poly,top=4.10,mat='exo_armor',bevel=.10):
    return slab(name,poly,top-.30,top,mat,bevel,'exo_edge')

def weather(o,seed):
    """Integral face subdivisions: matte scorch, narrow cracks, no decals."""
    rng=random.Random(seed);old=o.data
    bm=bmesh.new();bm.from_mesh(old);bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.to_mesh(old);bm.free();old.update()
    carapace=any(k in o.name for k in ('carapace','rim','brow','keel','cheek'))
    vs=[tuple(v.co) for v in old.vertices];fs=[];fm=[];keys=[m.name.split('.')[0] for m in old.materials]
    for p in old.polygons:
        q=list(p.vertices);mat=keys[p.material_index]
        if mat not in ('exo_armor','exo_high','exo_edge') or p.normal.z<.48 or rng.random()>(.40 if carapace else .035):
            fs.append(q);fm.append(mat);continue
        # Keep the original polygon boundary and bridge it to an inset,
        # shifted polygon. The resulting surface is still a closed manifold.
        points=[Vector(vs[k]) for k in q];c=sum(points,Vector())/len(points)
        # Strictly interior barycentric scratch triangle, parallel to one
        # existing edge; every weight is positive, even on obtuse faces.
        a,b,cc=points;s=rng.uniform(.23,.42);w=rng.uniform(.08,.18)
        start=len(vs)
        for u,t in [(.10,s),(.88-s,s),(.12,s+w)]:
            vs.append(tuple(a*(1-u-t)+b*u+cc*t))
        for i in range(len(q)):
            fs.append((q[i],q[(i+1)%len(q)],start+(i+1)%len(q),start+i));fm.append(mat)
        fs.append(tuple(start+i for i in range(len(q))));fm.append(rng.choice(['exo_rust','exo_scorch']))
    result=mesh(o.name+'_weathered',vs,fs,fm=fm);bpy.data.objects.remove(o,do_unlink=True)
    return result

def hull(master,wounded=False):
    p=[]
    # Horizontal chassis; the prow changes width and height, never hull pitch.
    base=[(-1.1,-2.55),(1.1,-2.55),(1.97,-1.45),(2.24,.7),(2.10,2.95),(1.1,4.25),
          (0,4.58),(-1.1,4.25),(-2.10,2.95),(-2.24,.7),(-1.97,-1.45)]
    p.append(slab('level_chest_chassis',[(x*.76,y) for x,y in base],2.48,3.78,'exo_dark',.13,'exo_steel'))
    # Distinct finite-thickness dorsal panels surround the dead-level main well.
    p.append(plate('rear_keel',[(-.68,1.35),(.68,1.35),(1.10,3.92),(.42,4.54),(-.42,4.54),(-1.10,3.92)],4.10,'exo_high'))
    for s in (-1,1):
        rear=[(.73,1.2),(1.88,1.42),(2.24,2.76),(1.64,3.94),(1.16,4.06)]
        rear=[(s*x,y) for x,y in rear]
        if wounded and s==1:
            # Omitted upper-right-rear plate exposes a recessed ribbed machine bay.
            p.append(slab('breached_rear_bay_floor',rear,3.55,3.67,'exo_recess',.025,'exo_dark'))
            for j in range(3):
                x=1.01+j*.29
                p.append(pipe('exposed_ribbed_conduit',[(x,1.52,3.73),(x+.10,2.14,3.84),(x+.11,2.75,3.84),(x-.06,3.42,3.76)],.105,6,True))
            p.append(plate('jagged_remaining_rear_rim',[(.73,1.2),(1.84,1.4),(1.97,1.85),(1.72,1.7),(1.61,1.97),(1.34,1.63),(.79,1.67)],4.10))
        else:p.append(plate('rear_carapace_panel',rear,4.10))
        side=[(s*x,y) for x,y in [(1.12,-1.36),(2.05,-.96),(2.42,.12),(2.35,1.24),(1.15,1.15)]]
        if wounded and s==1:
            side=[(s*x,y) for x,y in [(1.12,-1.36),(1.68,-1.14),(1.59,-.94),(1.91,-.89),(1.8,-.66),(2.18,-.62),(2.42,.12),(2.35,1.24),(1.15,1.15)]]
        p.append(plate('chest_shoulder_rim',side,4.10))
        front=[(s*x,y) for x,y in [(.08,-1.35),(1.03,-1.42),(1.84,-2.04),(1.38,-2.64),(.69,-2.91),(.07,-2.46)]]
        p.append(plate('split_forward_brow',front,3.91,'exo_high'))
    p.append(cyl('main_well_plinth',(0,0,4.19),1.04,.18,'exo_dark',20,bevel=.03))
    p.append(ring('main_well_olive_lip',(0,0,4.36),1.10,.82,.18,'exo_edge',20))
    p.append(cyl('central_bearing_static_pedestal',(0,0,4.44),.79,.36,'exo_steel',16,bevel=.035))
    # Shoulder deck tops sit below their rotating bearings by exactly .02 cells.
    for key,(x,y,z) in MOUNTS.items():
        w=.90 if key.startswith('sub') else .78
        # Armored bridge physically connects each cantilevered shoulder deck.
        p.append(box(key+'_deck_bridge',(x*.83,y,3.90),(1.12,1.36,.16),'exo_dark',.025))
        p.append(box(key+'_horizontal_deck',(x,y,z-.16),(w*2,w*1.70,.28),'exo_armor',.065))
        p.append(cyl(key+'_bearing_seat',(x,y,z-.055),w*.69,.07,'exo_steel',12,bevel=.012))
    # Twin upright Diabolus-style thermal stacks ahead of the main turret.
    for s in (-1,1):
        stations=[(0,.29),(.10,.35),(.20,.33),(.23,.285),(.29,.285),(.32,.33),
                  (.39,.285),(.45,.285),(.48,.33),(.55,.285),(.61,.285),
                  (.64,.35),(.72,.35),(.76,.29),(.76,.21),(.65,.21)]
        rm=['exo_dark','exo_dark','exo_dark','glow_thermal','exo_dark','exo_dark',
            'glow_thermal','exo_dark','exo_dark','glow_thermal','exo_dark','exo_steel','exo_steel','exo_dark','exo_recess']
        p.append(radial('dorsal_thermal_stack',(s*.76,-1.65,3.74),stations,'exo_dark',10,rm=rm))
    # A dark recessed five-optic face under the split brow and cheek cowls.
    p.append(box('recessed_five_optic_visor',(0,-2.95,3.0),(1.54,.65,1.10),'exo_recess',.10))
    for s in (-1,1):
        cheek=[(s*x,y) for x,y in [(.38,-2.45),(1.17,-2.22),(1.26,-2.91),(.73,-3.40),(.48,-3.26)]]
        p.append(slab('split_cheek_cowl',cheek,2.68,3.61,'exo_armor',.12,'exo_edge'))
        pts=[(s*.95,-2.64,2.70),(s*1.20,-2.97,2.46),(s*1.11,-3.22,2.24),(s*.83,-3.27,2.20),(s*.55,-2.80,2.80)]
        p.append(pipe('twin_under_chin_ribbed_steel_pipe',pts,.145,8,True))
    p.append(optic('convex_main_optic',(0,-3.28,3.22),.32))
    for x,z in [(-.36,2.86),(.36,2.86),(-.48,3.18),(.48,3.18)]:p.append(optic('convex_sub_optic',(x,-3.275,z),.145))
    # Small geometric glints on the upper face of each dark convex lens.
    p.append(radial('main_optic_sky_glint',(-.10,-3.49,3.35),[(0,.060),(.016,.056)],'exo_glint',6,(0,-1,0)))
    for j,(key,(pos,direction)) in enumerate(LEG_RIG.items()):
        angle=math.atan2(direction[1],direction[0]);zscale=.80 if key[1]=='f' else .65 if key[1]=='h' else 1
        m=Matrix.Translation(Vector(pos))@Matrix.Rotation(angle,4,'Z')@Matrix.Diagonal(Vector((1,1 if pos[0]>0 else -1,zscale,1)))
        # Closed rear C-cup around each axle; the forward opening clears the
        # leg sweep. The .04-cell radial bearing gap is real geometry.
        vs=[];n=8
        for radius,y in [(.55,-.71),(.55,.71),(.42,.71),(.42,-.71)]:
            for i in range(n):
                a=math.radians(100+160*i/(n-1));vs.append(tuple(m@Vector((radius*math.cos(a),y,3.02+radius*math.sin(a)))))
        fs=[(j*n+i,j*n+i+1,((j+1)%4)*n+i+1,((j+1)%4)*n+i) for j in range(4) for i in range(n-1)]
        fs.extend([(0,n,2*n,3*n),(n-1,4*n-1,3*n-1,2*n-1)])
        p.append(mesh('radial_socket_'+key,vs,fs,'exo_steel'))
        a=m@Vector((-.55,0,3.02));b=Vector((pos[0]*.50,pos[1]*.45,2.95))
        neck=box('socket_neck_'+key,(0,0,0),(.35,.35,(b-a).length),'exo_dark',.035)
        neck.data.transform(Matrix.Translation((a+b)/2)@Vector((0,0,1)).rotation_difference((b-a).normalized()).to_matrix().to_4x4());p.append(neck)
        leg=clone(master,'radial_leg_'+key,m)
        if wounded and key=='rf':
            # Missing bites in the right-front greave: push selected armor
            # vertices inward locally while retaining a closed, thick shell.
            inv=m.inverted()
            for v in leg.data.vertices:
                q=inv@v.co
                if 2.20<q.x<2.80 and q.y<-.24 and q.z>1.2:
                    q.y+=.19;q.z-=.07;v.co=m@q
        # Axles and a separate C-shaped socket avoid any hull/leg mesh crossing.
        p.append(leg)
    from mathutils.bvhtree import BVHTree
    trees={o.name:BVHTree.FromPolygons([v.co for v in o.data.vertices],[list(f.vertices) for f in o.data.polygons],all_triangles=False,epsilon=0) for o in p}
    contacts=[]
    for i,a in enumerate(p):
        for b in p[i+1:]:
            if not (a.name.startswith('radial_leg_') or b.name.startswith('radial_leg_')):continue
            hits=trees[a.name].overlap(trees[b.name])
            if hits:contacts.append([a.name,b.name,len(hits)])
    (HERE/('leg_contacts_wounded.json' if wounded else 'leg_contacts_probe.json')).write_text(json.dumps(contacts,indent=2))
    soles={}
    for key,(pos,direction) in LEG_RIG.items():
        o=next(o for o in p if o.name=='radial_leg_'+key)
        minimum=min(v.co.z for v in o.data.vertices);assert abs(minimum)<1e-7,(key,minimum)
        foot=[v.co for v in o.data.vertices if abs(v.co.z)<1e-7]
        center=[(min(v[i] for v in foot)+max(v[i] for v in foot))/2 for i in range(3)]
        fore_aft=center[1]-pos[1]
        assert (fore_aft<0 if key[1]=='f' else fore_aft>0 if key[1]=='h' else abs(fore_aft)<.02),(key,fore_aft)
        soles[key]={'minimum_height':minimum,'sole_center_blender':center,'fore_aft_from_hip':fore_aft,'grounded':True}
    (HERE/('sole_checks_wounded.json' if wounded else 'sole_checks_intact.json')).write_text(json.dumps(soles,indent=2))
    if not wounded:
        probe={}
        for token,objects in [('base',[o for o in p if not o.name.startswith('radial_leg_')]),('master',[master])]:
            vs=[];fs=[]
            for o in objects:
                n=len(vs);vs.extend([list(v.co) for v in o.data.vertices]);fs.extend([[n+i for i in f.vertices] for f in o.data.polygons])
            probe[token]={'vertices':vs,'faces':fs}
        (HERE/'silhouette_parts.json').write_text(json.dumps(probe))
    if wounded:p=[weather(o,100+i) if not o.name.startswith(('exposed','breached')) else o for i,o in enumerate(p)]
    return join('exostrider_hull_wounded' if wounded else 'exostrider_hull',p)

def cannon_main():
    p=[cyl('main_rotating_bearing',(0,0,.08),.77,.16,'exo_dark',16,bevel=.025)]
    star=[(-1.30,-.53),(-.65,-.83),(-.38,-1.18),(.01,-.78),(.99,-.84),(1.20,-.56),
          (1.20,.56),(.99,.84),(.01,.78),(-.38,1.18),(-.65,.83),(-1.30,.53)]
    p.append(slab('bronze_star_faceted_breech',star,.17,.79,'exo_bronze',.12,'exo_bronze_dark'))
    p.append(cyl('elevated_bronze_rim_turret_cap',(-.58,0,.83),.59,.29,'exo_bronze',16,bevel=.055))
    p.append(cyl('raised_cap_top',(-.58,0,1.01),.47,.12,'exo_bronze_high',16,bevel=.025))
    for s in (-1,1):
        p.append(tube('heavy_twin_rail_artillery_barrel',(.05,s*.29,.55),(2.78,s*.29,.55),.18,.105,'exo_steel',10))
        # Parallel heavy cooling rail along the upper outer barrel edge.
        p.append(box('dark_rail_top',(1.46,s*.40,.75),(2.64,.15,.16),'exo_dark',.025))
        muzzle=[(2.38,s*.60),(2.72,s*.60),(2.91,s*.44),(2.68,s*.38),(2.79,s*.23),(2.39,s*.23)]
        p.append(slab('sharp_notched_muzzle_tip',muzzle,.40,.69,'exo_steel',.025,'exo_dark'))
        for j in range(6):
            p.append(rect('breech_side_cooling_louver',(-.10+j*.16,s*.67,.795),(.08,.22,.035),'exo_dark'))
    # Raised half-moon yoke: a closed arched bridge across both steel barrels.
    vs=[];n=10
    for x,r in [(1.71,.62),(1.95,.62),(1.95,.44),(1.71,.44)]:
        for i in range(n):
            a=math.pi*i/(n-1);vs.append((x,r*math.cos(a),.53+r*math.sin(a)))
    fs=[(j*n+i,j*n+i+1,((j+1)%4)*n+i+1,((j+1)%4)*n+i) for j in range(4) for i in range(n-1)]
    fs.extend([(0,n,2*n,3*n),(n-1,4*n-1,3*n-1,2*n-1)])
    p.append(mesh('iconic_raised_bronze_half_moon_yoke',vs,fs,'exo_bronze_high'))
    for s in (-1,1):
        p.append(box('yoke_foot',(1.83,s*.58,.49),(.36,.24,.35),'exo_bronze',.035))
    return join('exostrider_cannon_main',p)

def cannon_sub():
    p=[cyl('sub_rotating_bearing',(0,0,.055),.42,.11,'exo_dark',10,bevel=0)]
    for s in (-1,1):
        outline=[(-.59,s*.14),(-.59,s*.54),(-.43,s*.68),(.67,s*.68),(.86,s*.46),(.86,s*.32),(.32,s*.32),(-.13,s*.14)]
        p.append(slab('chamfered_bronze_accelerator_casing',outline,.12,.60,'exo_bronze',.065,'exo_bronze_dark'))
        # The inner rails have an actual toothed outline, not painted zig-zags.
        rail=[(-.10,s*.16),(.14,s*.28),(.28,s*.28),(.30,s*.21),(.40,s*.28),(.50,s*.28),(.52,s*.21),(.62,s*.28),(.74,s*.28),(.77,s*.40),(-.11,s*.40)]
        p.append(slab('serrated_inner_clamping_rail',rail,.36,.49,'exo_bronze_dark',0))
        for j in range(3):p.append(rect('sub_top_cooling_vent',(-.14+j*.12,s*.51,.611),(.055,.15,.022),'exo_dark'))
        p.append(slab('sub_armored_top_bevel',[(-.50,s*.43),(-.39,s*.60),(.53,s*.60),(.64,s*.47)],.62,.66,'exo_bronze_high',.008,'exo_bronze'))
    p.append(rect('deep_dark_accelerator_trough',(.14,0,.17),(1.25,.57,.12),'exo_recess'))
    p.append(slab('tapered_styx_orange_emitter_throat',[(-.40,-.045),(.60,-.23),(.60,.23),(-.40,.045)],.245,.31,'glow_styx',0))
    # Recessed aperture is below the casing lip and behind the armored nose.
    p.append(box('recessed_steel_muzzle_aperture',(.74,0,.30),(.12,.51,.12),'exo_steel',.018))
    p.append(rect('sub_rear_latch',(-.48,0,.40),(.16,.32,.11),'exo_bronze_dark'))
    return join('exostrider_cannon_sub',p)

def cannon_charge():
    p=[cyl('charge_rotating_bearing',(0,0,.045),.34,.09,'exo_dark',8,bevel=0),
       box('charge_blaster_warm_taupe_breech',(-.20,0,.30),(.70,.86,.40),'exo_bronze',.055),
       rect('ivory_charge_crown',(-.24,0,.535),(.49,.62,.07),'exo_high')]
    for s in (-1,1):
        poly=[(-.16,s*.15),(.22,s*.15),(.79,s*.13),(.79,s*.28),(.20,s*.40),(-.16,s*.38)]
        p.append(slab('ivory_fork_shroud',poly,.23,.46,'exo_armor',0))
        p.append(tube('dark_charge_muzzle',(.14,s*.23,.30),(.87,s*.23,.30),.105,.06,'exo_steel',6))
        for j in range(2):p.append(rect('charge_top_cooling_vent',(-.38+j*.16,s*.25,.58),(.07,.13,.022),'exo_dark'))
        p.append(cyl('lateral_charge_capacitor_cap',(-.25,s*.43,.30),.15,.08,'exo_bronze_dark',8,(0,1,0),0))
    p.append(cyl('matte_ivory_charge_rod',(.45,0,.34),.055,.76,'exo_high',6,(1,0,0),0))
    return join('exostrider_cannon_charge',p)

def pillar(lit):
    p=[box('dark_beveled_pedestal', (0,0,.13),(.72,.72,.26),'exo_dark',.045),
       box('lower_vertical_olive_ivory_column',(0,0,.64),(.55,.55,.84),'exo_armor',.028),
       box('tall_vertical_olive_ivory_column',(0,0,1.735),(.55,.55,1.03),'exo_armor',.035),
       box('dark_recessed_mid_band',(0,0,1.14),(.50,.50,.16),'exo_dark',.018)]
    for s in (-1,1):
        # Fine pale etched horizontal lines on front and rear, lower and mid.
        for z,w in [(.37,.25),(.43,.16),(.49,.21),(.90,.27),(.96,.20),(1.02,.12)]:
            p.append(rect('pale_yellow_etched_line',(-.08,s*.279,z),(w,.008,.012),'exo_etch'))
    # Front socket: thin steel bezel around a recessed .16-square light.
    for x in (-.106,.106):p.append(rect('socket_steel_side',(x,-.265,1.14),(.028,.035,.20),'exo_steel'))
    for z in (1.035,1.245):p.append(rect('socket_steel_lintel',(0,-.265,z),(.24,.035,.024),'exo_steel'))
    p.append(rect('recessed_square_socket',(0,-.254,1.14),(.16,.012,.16),'glow_puzzle' if lit else 'exo_recess'))
    return join('bldg_gwd5_puzzle_pillar_lit' if lit else 'bldg_gwd5_puzzle_pillar',p)

def build():
    reset();master=master_leg();export(master,master.name,'leg_reference')
    intact=hull(master);wounded=hull(master,True)
    main=cannon_main();sub=cannon_sub();charge=cannon_charge();off=pillar(False);lit=pillar(True)
    for o,g in [(intact,'hull'),(wounded,'hull'),(main,'main'),(sub,'sub'),(charge,'charge'),(off,'pillar'),(lit,'pillar')]:export(o,o.name,g)
    for o in list(bpy.data.objects):o.hide_render=True;o.hide_set(True)
    manifest={'version':1,'axes':'Blender X east, Y north, Z up; local weapons +X; native OBJ loader restores Z north',
              'stats':STATS,'main_height':MAIN_HEIGHT,'mounts_blender':MOUNTS,'mounts_isorim':{k:[x,z,y] for k,(x,y,z) in MOUNTS.items()},
              'leg_rig':LEG_RIG,'palette':PALETTE,'native_main_top':True,'hull_pitch_degrees':0,
              'source_puzzle_true_color':'red; requested Batch 9 yellow overrides original red overlay',
              'live_triangles':STATS[intact.name]['triangles']+STATS[main.name]['triangles']+2*STATS[sub.name]['triangles']+2*STATS[charge.name]['triangles']}
    (HERE/'manifest_batch9.json').write_text(json.dumps(manifest,indent=2)+'\n')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'batch9.blend'),check_existing=False)
    print('BATCH9_BUILD',json.dumps({k:v['triangles'] for k,v in STATS.items()}))
    return manifest

if __name__=='__main__': build()
