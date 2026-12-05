"""Six noir variants; original chassis builders are loaded read-only, never main()."""
from noir_apparel_kit import *

def base_objects(kind, materials):
    v=library(kind); vm=make_materials(v.PALETTE)
    if kind=='militor':
        original_box=v.box
        def visible_box(s,x0,*args,**kwargs):
            if x0<.25:return
            return original_box(s,x0,*args,**kwargs)
        v.box=visible_box
        body=v.build_body(vm);wheel=v.build_wheel(vm);upper=v.build_upper(vm);head=v.build_head(vm);gun=v.build_weapon(vm)
        return v,[remap(o,materials) for o in (body,wheel,upper,head,gun)]
    if kind in ('scyther','lancer'):
        s=v.Surface();v.build_semicircle_drive(s)
        (v.build_lower_trapezoid if kind=='scyther' else v.build_lancer_lower_dome)(s)
        v.build_waist_and_back_hub(s);body=s.object('body',vm)
        s=v.Surface()
        if kind=='scyther':
            v.build_pillowed_chest(s)
            start=len(s.vertices);v.build_scythe_blades_and_back_fin(s)
            # Preserve all 44 original dorsal vertices exactly up to one rigid
            # translation. No re-scaling, compressed lower curve or tip trim.
            first=len(s.vertices)-(7*6+2)
            native=list(s.vertices[first:]);delta=Vector((0,-.18,.15))
            for i in range(first,len(s.vertices)):s.vertices[i]=tuple(Vector(s.vertices[i])+delta)
            v.noir_dorsal=dict(source=str(Path(v.__file__)),native_vertices=native,
                faces=[[i-first for i in f] for f in s.faces if min(f)>=first],
                translation=list(delta),vertices=s.vertices[first:])
        else:
            v.build_lancer_chest_and_neck(s)
        upper=s.object('upper',vm)
        s=v.Surface();(v.build_scyther_head if kind=='scyther' else v.build_lancer_head)(s);head=s.object('head',vm)
        objs=[body,upper,head]
        if kind=='lancer':objs.append(v.build_charge_lance_object(vm))
        return v,[remap(o,materials) for o in objs]
    if kind=='legionary':
        body=v.build_body(vm);legs=[v.build_leg(vm,i) for i in (0,1)]
        # The coat replaces the complete vanilla shoulder/bowl assembly.
        # No sage shoulder plates remain inside its high collar.
        s=surface();s.egg((0,0,.74),(.15,.13,.12),'dark',12,(-55,-20,20,55))
        upper=s.object('upper',materials)
        original_box=v.box
        def visible_box(s,x0,*args,**kwargs):
            if x0<.29:return
            return original_box(s,x0,*args,**kwargs)
        v.box=visible_box
        head=v.build_head(vm);gun=v.build_weapon(vm)
        return v,[remap(body,materials),*[remap(o,materials) for o in legs],upper,remap(head,materials),remap(gun,materials)]
    if kind=='tesseron':
        objs=[v.build_body(vm),v.build_wheel(vm),v.build_upper(vm),v.build_head(vm),v.build_weapon(vm)]
        return v,[remap(o,materials) for o in objs]
    if kind=='apocriton':
        # Omit armor petals fully replaced by the solid mantle. Keep the exact
        # original S-chassis, spear shield, six wing-blades, head and optics.
        # This also removes the vanilla returning mid-petal's folded root.
        original_sweep=v.swept_blade
        def visible_armor(*args,**kwargs):
            if kwargs.get('name','').startswith(('mid_petal','low_petal','shoulder','right_chest_split_socket')):return
            return original_sweep(*args,**kwargs)
        v.swept_blade=visible_armor
        s=v.Surface();v.build_body(s,vm);body=s.object('body',vm)
        s=v.Surface();v.build_head(s,vm);head=s.object('head',vm)
        return v,[remap(o,materials) for o in (body,head)]

def move(obj,delta):
    for v in obj.data.vertices:v.co+=Vector(delta)

def cloth_obj(materials,name,profiles,**kwargs):
    s=surface();coat_panel(s,profiles,**kwargs);return s.object(name,materials)

def hat_obj(materials,name,z,radii,crown=.16,**kwargs):
    s=surface();fedora(s,(0,-.035,z),radii,crown=crown,**kwargs);return s.object(name,materials)

def finish_mech(kind,objs,body,upper,head,gun,waist,mount,headz,parts_extra=None,extra=None):
    f='black_'+kind
    if head is not None:
        # Native necks enter their helmet. Cut a real socket with a small air
        # gap, keeping the head as the original rigid fixed child of upper.
        cutter=head.copy();cutter.data=head.data.copy();cutter.name='_head_socket_clearance'
        bpy.context.collection.objects.link(cutter)
        # Euclidean dilation handles the Tesseron's concave beak/antenna too;
        # scaling a non-convex helmet does not guarantee surface clearance.
        import numpy as np,manifold3d as md
        head.data.calc_loop_triangles()
        h=md.Manifold(md.Mesh(np.array([tuple(p.co) for p in head.data.vertices],dtype=np.float32),
            np.array([tuple(t.vertices) for t in head.data.loop_triangles],dtype=np.uint32)))
        enlarged=h.minkowski_sum(md.Manifold.sphere(.009,8)).to_mesh()
        mesh=bpy.data.meshes.new('clearance_envelope');mesh.from_pydata(enlarged.vert_properties[:,:3].tolist(),[],enlarged.tri_verts.tolist());cutter.data=mesh
        difference(upper,cutter)
    body.name=f+'_body';upper.name=f+'_upper'
    parts=[entry(upper,'upper',waist)]
    if head is not None:
        head.name=f+'_head';parts.append(entry(head,'fixed',(0,0,headz),parent=upper.name))
    if gun is not None:
        gun.name=f+'_weapon'
        weapon=dict(militor='Gun_MiniShotgun',lancer='Gun_HighChargeLance',legionary='Gun_NeedleLauncher_Defence',tesseron='Gun_BeamGraser')[kind]
        parts.append(entry(gun,'weapon',mount,parent=upper.name,weapon=weapon))
    if parts_extra:parts+=parts_extra(upper.name)
    thing='Mech_Black'+kind.capitalize()
    data=dict(defName='R3D_GWD5_Black'+kind.capitalize(),thingDef=thing,drawSize=1.25 if kind=='militor' else 3.0 if kind=='apocriton' else 1.6,
              chassis_source=str(Path('/home/txc_king/dev/MechModel/.local/scripts')),
              fixed_noir_colors=True,age_stage='Cutout, no mask',waist_clearance='Closed horizontal seam; full yaw checked on exported OBJ')
    if extra:data.update(extra)
    return export_model(f,objs,body,parts,headz,data)

def build_militor():
    # The approved coat, belt, buckles, hat and chassis are frozen byte-for-byte.
    clear_scene();m=mats();snapshot=Path(json.loads((HERE/'v2_snapshot.json').read_text())['path'])
    mf=json.loads((snapshot/'scripts/manifest_black_militor.json').read_text());objects={}
    for p in [mf['body']]+[p['model'] for p in mf['parts'] if p.get('motion')!='weapon']:
        bpy.ops.wm.obj_import(filepath=str(snapshot/p));o=bpy.context.selected_objects[0];o.name=Path(p).stem
        transform=o.matrix_world.copy()
        for vertex in o.data.vertices:vertex.co=transform@vertex.co
        o.matrix_world=Matrix.Identity(4);objects[o.name]=o
    v=library('militor');vm=make_materials(v.PALETTE);box=v.box
    v.box=lambda s,x0,*a,**kw:None if x0<.25 else box(s,x0,*a,**kw)
    gun=solid(remap(v.build_weapon(vm),m));gun.name='black_militor_weapon'
    gun,mount=mount_waist_weapon(gun,objects['black_militor_body'],objects['black_militor_upper'],v.WEAPON_PIVOT,.445,v.UPPER_PIVOT,m,'militor')
    st=finalize_and_validate(gun,False);gun.data.calc_loop_triangles();st['zero_area_faces']=sum(t.area<1e-10 for t in gun.data.loop_triangles)
    assert st['non_manifold_edges']==0 and st['zero_area_faces']==0
    export_obj_clean(gun,str(ROOT/'Models/black_militor_weapon.obj'),'black_mech.mtl')
    write_mtl(str(ROOT/'Models/black_mech.mtl'),PALETTE,comment='Batch 2 fixed noir palette; no faction tint; sRGB Kd.')
    mf['stats']=[st if x['name']==gun.name else x for x in mf['stats']]
    mf['total_triangles']=sum(s['triangles'] for s in mf['stats']);mf['bounds_blender']=bounds(mf['stats'])
    for p in mf['parts']:
        if p.get('motion')=='weapon':p['pivot']=blender_to_isorim_pivot(mount)
    mf['revision']='batch2_v2';mf['waist_mount_blender']=mount
    save_manifest(str(HERE/'manifest_black_militor.json'),mf)
    bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'black_militor.blend'))
    print('BUILT black_militor',mf['total_triangles'],'approved non-weapon parts preserved')

def build_scyther():
    clear_scene();m=mats();v,(body,upper,head)=base_objects('scyther',m)
    s=surface();coat_panel(s,[(.12,.39,.49,.40),(.24,.405,.54,.40),(.44,.34,.43,.34),(.65,.225,.245,.23),(.683,.21,.215,.215)],opening=14,sweep=.025,folds=.006,edge='lining',sectors=18)
    body=solid(join([body,s.object('duster_skirt',m)],'body'));waist_clip(body,.690)
    s=surface();coat_panel(s,[(.716,.218,.215,.22),(.81,.235,.24,.255),(.935,.23,.24,.24),(.975,.12,.12,.13)],opening=29,folds=.004,edge='lining',sectors=18)
    # Broad tapered spine ridge grows out of the coat into the intact blade.
    s.egg((0,-.245,.89),(.073,.080,.080),'dark',12,(-55,-20,20,55))
    s.tube((0,-.250,.89),(0,-.410,.995),.059,'dark',8,r_end=.028)
    lapels(s,.738,.977,.21,.219,spread=.055,thickness=.018)
    upper=solid(join([upper,s.object('shoulders',m)],'upper'))
    hat=hat_obj(m,'hat',1.326,(.19,.235),.16,brim=.072,band=.043,tilt=(7,0,0))
    head=solid(join([head,hat],'head'))
    save_manifest(str(HERE/'scyther_dorsal_v3.json'),v.noir_dorsal)
    finish_mech('scyther',[body,upper,head],body,upper,head,None,v.UPPER_PIVOT,None,1.30,
        extra=dict(revision='batch2_v3',dorsal_translation=v.noir_dorsal['translation']))

def build_lancer():
    clear_scene();m=mats();v,(body,upper,head,gun)=base_objects('lancer',m)
    s=surface();coat_panel(s,[(.12,.39,.47,.37),(.24,.405,.55,.38),(.42,.407,.48,.38),(.59,.273,.32,.273),(.682,.161,.195,.195)],opening=15,folds=.006,sectors=18)
    body=solid(join([body,s.object('coat_skirt',m)],'body'));waist_clip(body,.687)
    s=surface();coat_panel(s,[(.710,.195,.195,.23),(.79,.29,.245,.25),(.92,.265,.22,.23),(.984,.12,.13,.15)],opening=38,folds=.003,sectors=18)
    lapels(s,.74,.995,.28,.255,spread=.07)
    # Radio sits OVER the coat: integrated screens and circular teal node.
    s.slab([(-.23,.735),(.23,.735),(.205,1.025),(.16,1.105),(-.16,1.105),(-.205,1.025)],-.395,-.245,'pack',.018,
        [(rect(-.135,.135,.88,1.035),'pack_dark'),(rect(-.103,-.027,.899,1.014),'cyan'),(rect(.018,.101,.925,.984),'cyan')],axis='y')
    s.slab(rect(-.255,.255,.718,.865),-.423,-.274,'pack',.016,axis='y')
    s.disc((.185,-.356,1.048),(0,-1,0),.034,.033,'pack_dark','cyan',10)
    s.tube((-.216,-.31,.99),(-.263,-.323,1.407),.018,'pack',8,r_end=.013)
    upper=solid(join([upper,s.object('coat_and_radio',m)],'upper'))
    hat=hat_obj(m,'hat',1.294,(.205,.232),.152,brim=.072,band=.043,tilt=(6,0,0))
    head=solid(join([head,hat],'head'))
    ground=gun.copy();ground.data=gun.data.copy();solid(ground)
    gun,mount=mount_waist_weapon(gun,body,upper,v.WEAPON_PIVOT,.65,v.UPPER_PIVOT,m,'lancer',roll=-22)
    finish_mech('lancer',[body,upper,head,gun],body,upper,head,gun,v.UPPER_PIVOT,mount,1.29,extra=dict(revision='batch2_v2',waist_mount_blender=mount))
    standalone(ground,'weapon_high_charge_lance');bpy.data.objects.remove(ground,do_unlink=True)

def build_legionary():
    clear_scene();m=mats();v,(body,left,right,upper,head,gun)=base_objects('legionary',m)
    s=surface();coat_panel(s,[(.105,.41,.35,.36),(.25,.43,.37,.37),(.45,.43,.37,.37),(.577,.40,.35,.35)],opening=26,folds=.006,sectors=18)
    body=solid(join([body,s.object('cloak_skirt',m)],'body'));waist_clip(body,.580)
    s=surface();coat_panel(s,[(.596,.40,.35,.35),(.74,.44,.34,.34),(.887,.50,.33,.33),(.965,.47,.30,.31)],opening=32,folds=.004,sectors=18,hem_wave=0)
    # Broad elevated wrap collar; its interior is a real closed shell.
    coat_panel(s,[(.911,.47,.34,.33),(1.022,.51,.345,.35),(1.067,.465,.31,.32)],opening=42,thickness=.045,folds=0,edge='trim')
    lapels(s,.66,1.027,.43,.369,spread=.15,thickness=.035)
    upper=solid(join([upper,s.object('high_collar',m)],'upper'));waist_clip(upper,.584,False)
    hat=hat_obj(m,'hat',1.105,(.255,.245),.166,brim=.079,band=.046,tilt=(1,-14,-7))
    head=solid(join([head,hat],'head'))
    ground=gun.copy();ground.data=gun.data.copy();solid(ground)
    gun,mount=mount_waist_weapon(gun,body,upper,(.355,.010,.808),.625,v.UPPER_PIVOT,m,'legionary')
    left.name='black_legionary_leg_left';right.name='black_legionary_leg_right'
    finish_mech('legionary',[body,upper,head,gun,left,right],body,upper,head,gun,v.UPPER_PIVOT,
        mount,1.13,
        lambda up:[dict(entry(left,'leg',v.LEG_PIVOTS[0]),beat=0,swing=10),dict(entry(right,'leg',v.LEG_PIVOTS[1]),beat=.5,swing=10)],dict(stride=.8,revision='batch2_v2',waist_mount_blender=mount))
    standalone(ground,'weapon_needle_launcher_defence');bpy.data.objects.remove(ground,do_unlink=True)

def build_tesseron():
    clear_scene();m=mats();v,(body,wheel,upper,head,gun)=base_objects('tesseron',m)
    s=surface();coat_panel(s,[(.12,.34,.28,.35),(.27,.35,.30,.36),(.46,.34,.29,.34),(.61,.32,.27,.31),(.642,.31,.27,.30)],opening=48,sweep=.035,folds=.008,sectors=18)
    for side in (-1,1):pocket(s,side,.325,-.02,.23,.14,.15)
    body=solid(join([body,s.object('pocketed_coat',m)],'body'));waist_clip(body,.651)
    s=surface();coat_panel(s,[(.675,.315,.27,.305),(.79,.35,.27,.31),(.875,.34,.25,.29),(.928,.15,.14,.16)],opening=43,folds=.005,sectors=18,hem_wave=0)
    lapels(s,.70,.942,.32,.26,spread=.10,thickness=.026)
    upper=solid(join([upper,s.object('cape_and_lapels',m)],'upper'))
    hat=hat_obj(m,'hat',1.185,(.208,.221),.165,brim=.073,band=.043,tilt=(12,0,0))
    head=solid(join([head,hat],'head'))
    gun,mount=mount_waist_weapon(gun,body,upper,v.WEAPON_PIVOT,.61,v.UPPER_PIVOT,m,'tesseron')
    wheel.name='black_tesseron_wheel'
    finish_mech('tesseron',[body,upper,head,gun,wheel],body,upper,head,gun,v.UPPER_PIVOT,
        mount,1.19,
        lambda up:[dict(entry(wheel,'wheel',v.WHEEL_CENTER),radius=v.WHEEL_RADIUS)],dict(revision='batch2_v2',waist_mount_blender=mount))

def build_apocriton():
    clear_scene();m=mats();v,(body,head)=base_objects('apocriton',m)
    # A sloped occiput gives the broad, lower-seated hat a real resting crown.
    center=Vector((0,.15,1.50));pitch=Matrix.Rotation(math.radians(-12),4,'X')
    head=clip_slope(solid(head),(0,.003,1.60),(0,-1,.33))
    for p in head.data.vertices:
        p.co=center+pitch@(p.co-center)
    s=surface();coat_panel(s,[(.36,.49,.32,.43),(.52,.53,.36,.43),(.83,.48,.35,.40),(1.16,.44,.32,.37),(1.37,.49,.30,.34),(1.465,.28,.20,.26)],opening=34,thickness=.040,folds=.012,sectors=16)
    lapels(s,.72,1.46,.43,.375,spread=.14,thickness=.035)
    coat_panel(s,[(1.32,.41,.26,.36),(1.44,.44,.26,.35),(1.49,.32,.19,.28)],opening=47,thickness=.040,folds=.004,sectors=12)
    # Eight teeth and a true open bore, at the centre of the back mantle.
    cog(s,(0,-.414,1.035),.118,.022)
    hat_start=len(s.vertices)
    fedora(s,(0,.14,1.835),(.29,.29),crown=.142,brim=.087,band=.045,flat=True,segments=20,tilt=(-8,0,0))
    lily(s,(.325,.14,1.905),tilt=(-82,0,-8),scale=.92,stem_tuck=.06)
    # Hat and lily are one rigid accessory frame: move it over the brow and
    # crown without changing the approved blossom/stem geometry or tailoring.
    old_center=Vector((0,.14,1.835));hat_center=Vector((0,.36,1.815))
    seat=Matrix.Rotation(math.radians(-2),4,'X')
    for i in range(hat_start,len(s.vertices)):s.vertices[i]=tuple(hat_center+seat@(Vector(s.vertices[i])-old_center))
    upper=solid(join([body,head,s.object('aristocratic_mantle_hat',m)],'upper'))
    anchor_s=surface();anchor_s.slab(rect(-.015,.015,.985,1.015),-.065,-.035,'under',0,axis='y')
    anchor=anchor_s.object('black_apocriton_body',m)
    s=surface();cane(s,x=0,y=0,z=0,height=.82)
    rotation=Matrix.Rotation(math.radians(33),4,'X');grip=Vector((0,0,.82))
    for i,p in enumerate(s.vertices):s.vertices[i]=tuple(rotation@(Vector(p)-grip)+Vector((.74,.12,1.03)))
    cane_obj=solid(s.object('black_apocriton_cane',m))
    from mathutils.bvhtree import BVHTree
    for o in (upper,cane_obj):o.data.calc_loop_triangles()
    tree=BVHTree.FromPolygons([p.co for p in upper.data.vertices],[tuple(t.vertices) for t in upper.data.loop_triangles],all_triangles=True,epsilon=0)
    ff=[tuple(t.vertices) for t in cane_obj.data.loop_triangles];vv=[p.co.copy() for p in cane_obj.data.vertices]
    dx=0.
    while dx>-.45:
        test=dx-.004
        ct=BVHTree.FromPolygons([p+Vector((test,0,0)) for p in vv],ff,all_triangles=True,epsilon=0)
        if ct.overlap(tree):break
        dx=test
    move(cane_obj,(dx+.016,0,0))
    finish_mech('apocriton',[anchor,upper,cane_obj],anchor,upper,None,None,(0,0,0),None,1.96,
        lambda up:[entry(cane_obj,'fixed',(0,0,0),parent=up)],dict(revision='batch2_v3',hat_center_blender=list(hat_center),hat_forward_translation=.22,hat_seat_drop=.02,
            preview=dict(outline_mode='isorim',head_target=[0,.34,1.73],head_ortho_scale=1.02),
            native_cane_node_hidden=True,cane_mode='3D diagonal waist mount; native throw/fade node is skipped by IsoRim'))

BUILDERS=dict(militor=build_militor,scyther=build_scyther,lancer=build_lancer,legionary=build_legionary,tesseron=build_tesseron,apocriton=build_apocriton)
