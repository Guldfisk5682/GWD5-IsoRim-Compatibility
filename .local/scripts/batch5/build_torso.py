"""Central carapace and six axial chassis arms, shared with the ruin builder."""
from kit import *

def radial_joints():
    """Six load paths follow the source joint fan, under the frozen armor."""
    arms=[station_shell('hex_axial_belly_hub',[(-.65,.80,1.50,2.20),(.65,1.00,1.45,2.38),(2.10,.75,1.60,2.53)],'dark',8)]
    for key,p in PIVOTS.items():
        side=1 if p[0]>0 else -1
        pair=key[1]
        if pair=='f':
            # Preserve the proven front clearance below the approved greaves.
            a=(side*.78,p[1]*.75,2.0);b=(side*1.50,p[1],2.0)
            arms.append(beam('radial_hydraulic_strut_'+key,a,b,.28,.30,'dark',.035))
            arms.append(box('radial_joint_block_'+key,b,(.48,.50,.38),'steel',.035))
        else:
            r=Vector((side*(FOOT_CENTERS['l'+pair][0]-abs(p[0])),FOOT_CENTERS['l'+pair][1]-p[1],0)).normalized()
            a=(side*.78,p[1] if pair=='m' else 1.1,1.70 if pair=='m' else 1.85)
            b=Vector(p)-r*(.40 if pair=='m' else .57)+Vector((0,0,-.50))
            arms.append(beam('radial_hydraulic_strut_'+key,a,b,.30,.32,'dark',.035))
            arms.append(beam('radial_bearing_backbone_'+key,b,Vector(p)-r*(.36 if pair=='m' else .48)+Vector((0,0,.08 if pair=='m' else .12)),.20 if pair=='m' else .28,.22 if pair=='m' else .30,'steel',.03))
            arms.append(hinge_collar('radial_hip_cup_'+key,p,r))
            if pair=='h':
                # A broad fixed thigh cowl fills the source's dark outer
                # shoulder silhouette above the new rearward-moving shin.
                # It clears the preserved upper shoulder/cup surfaces.
                poly=[(side*x,y) for x,y in [(3.00,2.30),(3.25,1.90),(3.48,1.90),(3.87,2.15),(3.96,2.55),(3.43,3.25),(3.18,3.40),(3.15,2.80)]]
                arms.append(slab('hind_outer_thigh_cowl_'+key,poly,2.98,3.25,'steel',.06,'steel_hi'))
                arms.append(beam('hind_cowl_bracket_'+key,Vector(p)-r*.48+Vector((0,0,.12)),(side*3.25,2.40,3.06),.22,.24,'dark',.025))
    return join('annihilator_joints',arms)

def build():
    parts=[]
    parts.append(station_shell('pressure_vessel',[
        (-2.50,.55,1.85,3.45),(-1.9,1.20,1.9,3.7),(-.5,1.72,2.35,3.8),
        (1.3,1.65,2.55,3.85),(2.6,1.10,2.7,4.12),(3.6,.56,3.0,4.30)],'dark',12))
    for s in (-1,1):
        def poly(points): return [(s*x,y) for x,y in points]
        # Cheeks: broad chamfered shield descending around the stern nozzle.
        parts.append(slab('cheek_'+str(s),poly([(.79,-2.72),(1.12,-2.54),(1.70,-1.72),(2.04,.65),(1.95,1.50),(.91,1.86)]),
            lambda x,y:2.94+.075*y,lambda x,y:3.78+.085*y-.12*abs(x),bevel=.10))
        parts.append(slab('cheek_skirt_'+str(s),poly([(.71,-2.91),(.98,-2.77),(1.52,-2.04),(1.72,-1.45),(.98,-1.65)]),
            2.59,lambda x,y:3.61+.11*y,bevel=.065))
        # A thick, tapered ridge either side of the recessed spine channel.
        parts.append(slab('dorsal_ridge_'+str(s),poly([(.015,-2.18),(.62,-2.38),(.98,-1.95),(.94,.80),(.74,1.94),(.015,1.98)]),
            lambda x,y:3.88+.05*y,lambda x,y:4.46+.10*y-.16*abs(x),bevel=.018,edge='armor_shade'))
        parts.append(slab('ridge_crown_'+str(s),poly([(.055,-1.92),(.54,-2.08),(.75,-1.81),(.75,1.54),(.055,1.77)]),
            lambda x,y:4.45+.10*y-.16*abs(x),lambda x,y:4.53+.10*y-.16*abs(x),bevel=.021,edge='armor_hi'))
        # Vertical cyan dorsal slit, firmly seated in a dark channel.
        parts.append(box('slit_socket_'+str(s),(s*.43,-.95,4.384),(.11,.67,.08),'recess',.015))
        parts.append(box('glow_slit_'+str(s),(s*.43,-.95,4.432),(.045,.49,.025),'glow_energy',.008))
        # Upper prow armor and the long swept diagonal stabilizer ears.
        parts.append(slab('prow_flank_'+str(s),poly([(.17,1.97),(1.48,1.97),(1.22,3.26),(.54,4.12),(.19,3.91)]),
            3.57,lambda x,y:4.45+.10*(y-2)-.16*abs(x),bevel=.08))
        parts.append(slab('swept_fin_'+str(s),poly([(1.25,1.97),(1.45,2.16),(2.08,3.85),(2.04,4.13),(1.15,3.00)]),
            lambda x,y:3.77+.12*y,lambda x,y:4.05+.12*y,bevel=.045))
        # Intake recess plus two shadowed inset cooling louvers.
        parts.append(box('prow_intake_'+str(s),(s*1.02,2.82,4.423),(.19,.88,.085),'recess',.02))
        for y in (2.57,2.83,3.09):
            parts.append(box('intake_louvre',(s*1.02,y,4.477),(.16,.06,.035),'steel',.012))
        # Independent cup socket, a recessed black face and radial tick marks.
        center=(s*1.52,.42,3.98)
        parts.append(ring('optic_well_'+str(s),center,.37,.255,.115,'dark',16))
        parts.append(cylinder('optic_black_'+str(s),(center[0],center[1],3.952),.249,.032,'lens',16))
        parts.append(cylinder('optic_inner_'+str(s),(center[0],center[1],3.974),.135,.012,'recess',12))
        for i in (1,4,7,10):
            a=i*math.tau/12
            parts.append(box('radial_tick',(center[0]+.435*math.cos(a),center[1]+.435*math.sin(a),3.936),(.075,.14,.045),'dark',.008,a))
        parts.append(box('optic_glint',(center[0]-.09,center[1]+.12,3.979),(.07,.095,.013),'lens_glint',0,.45))
    # Command spire, stepped dorsal cap and a dark command intake at its base.
    parts.append(slab('north_command_prow',[(-.67,2.30),(.67,2.30),(.72,3.45),(.13,4.75),(-.13,4.75),(-.72,3.45)],
        4.09,lambda x,y:4.68+.18*(y-2.3),bevel=.075))
    parts.append(slab('command_step',[(-.43,2.64),(.43,2.64),(.45,3.48),(.09,4.29),(-.09,4.29),(-.45,3.48)],
        lambda x,y:4.71+.18*(y-2.3),lambda x,y:4.79+.18*(y-2.3),bevel=.025,edge='armor_hi'))
    parts.append(box('command_throat',(0,1.96,4.15),(.70,.26,.27),'recess',.025))
    parts.append(box('spine_channel',(0,-.22,3.94),(.065,4.2,.12),'dark',.03))
    # Downward planet-drilling plasma nozzle, with open, concentric machinery.
    parts.append(ring('nozzle_shoulder',(0,-1.93,2.54),.79,.56,.29,'steel',12))
    parts.append(ring('nozzle_heat_jacket',(0,-1.93,2.06),.61,.39,.66,'under',12))
    parts.append(ring('nozzle_lower_collar',(0,-1.93,1.67),.52,.35,.17,'dark',12))
    parts.append(cylinder('plasma_recess',(0,-1.93,1.80),.343,.07,'recess',12))
    for i in range(6):
        a=i*math.tau/6
        parts.append(box('nozzle_rib',(.65*math.cos(a),-1.93+.65*math.sin(a),2.21),(.12,.14,.43),'steel',.025,a))
    # Continuous armor bridge under the command prow; only one visor slot.
    parts.append(slab('command_glacis_bridge',[(-1.48,1.63),(1.48,1.63),(1.39,2.47),(-1.39,2.47)],3.65,4.48,bevel=.055))
    parts.append(box('single_command_visor',(0,2.18,4.505),(.78,.20,.065),'recess',.014))
    for o in parts:
        circular=('optic' in o.name or 'radial_tick' in o.name)
        for v in o.data.vertices:
            if circular:v.co.y+=.50
            else:v.co.x*=1.20
            if 'swept_fin' in o.name:
                v.co.x*=.82;v.co.y=2.20+(v.co.y-2.20)*.85;v.co.z+=.20
            if v.co.y<0:v.co.y*=.84
    torso=join('annihilator_torso',parts)
    # Damage is a modular variant; shallow chips and cracks remain closed solids.
    damaged=clone(torso,'annihilator_torso_dmg')
    scars=[]
    for s in (-1,1):
        for start in (-.8,.3):
            points=[(s*1.20,start),(s*1.39,start+.20),(s*1.35,start+.40),(s*1.64,start+.62)]
            for a,b in zip(points,points[1:]):
                d=Vector(b)-Vector(a);n=Vector((-d.y,d.x)).normalized()*.014
                poly=[tuple(Vector(a)+n),tuple(Vector(b)+n),tuple(Vector(b)-n),tuple(Vector(a)-n)]
                zf=lambda x,y:3.78+.085*y-.12*abs(x)+.016
                scars.append(slab('jagged_battle_crack',poly,zf,lambda x,y:zf(x,y)+.018,'scorch',0))
    damaged=join('annihilator_torso_dmg',[damaged]+scars)
    arms=[station_shell('hex_axial_belly_hub',[(-.65,.80,1.50,2.20),(.65,1.00,1.45,2.38),(2.10,.75,1.60,2.53)],'dark',8)]
    for key,p in PIVOTS.items():
        side=1 if p[0]>0 else -1
        a=(side*.78,p[1]*.75,2.0)
        r=Vector((AXES[key][1]*-1,AXES[key][0],0))
        b=(side*1.50,p[1],2.0)
        arms.append(beam('axial_girder_'+key,a,b,.28,.30,'dark',.035))
        arms.append(box('heavy_cubic_joint_'+key,b,(.48,.50,.38),'steel',.035))
    joints=join('annihilator_joints',arms)
    return torso,damaged,joints
