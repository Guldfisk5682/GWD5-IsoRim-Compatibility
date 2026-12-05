"""Build 24 original / approved-derived modular turret and shield assets.

Blender +X = native turret barrel forward. Origin is the yaw bearing's bottom.
All moving geometry is above local Z=0; bases terminate 0.015 below topHeight.
"""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from kit_batch7 import *

def giant_base(kind):
 size=5.8 if kind=='mortar' else 4.6;h=1.8 if kind=='mortar' else 1.52
 p=[box('foundation',(0,0,.18),(size*.91,size*.94,.36),'g7_dark',.09),
    box('fortress_plinth',(0,0,.55),(size,size,.54),'g7_ivory',.16),
    box('recessed_deck',(0,0,.875),(size*.77,size*.78,.20),'g7_dark',.045),
    box('raised_blast_armor',(0,0,1.025),(size*.64,size*.66,.24),'g7_edge',.065),
    cyl('bearing_drum',(0,0,(1.14+h-.10)/2),size*.285,h-.10-1.14,'g7_dark',16),
    cyl('bearing_rim',(0,0,h-.05),size*.30,.10,'g7_steel',16),
    cyl('bearing_face',(0,0,h-.012),size*.26,.024,'g7_dark',16)]
 for s in [-1,1]:
  for t in [-1,1]:
   p += [box('corner_buttress',(s*size*.36,t*size*.36,.72),(size*.20,size*.22,.65),'g7_ivory',.12)]
  p += [box('feed_chute',(s*size*.39,0,.76),(size*.14,size*.39,.35),'g7_steel',.04)]
  for j in range(3):
   p.append(box('radial_vent',(s*size*.44,(j-1)*size*.105,.955),(size*.04,size*.065,.05),'g7_recess',.012))
 # The source has one small painted type mark, never glowing corner pads.
 if kind in ['charge','inferno']:
  mat='g7_amber' if kind=='inferno' else 'g7_ice'
  for j in [-1,1]:
   p.append(slab('small_type_mark',[(1.41+j*.075,-1.72),(1.46+j*.075,-1.62),(1.51+j*.075,-1.72)],.827,.843,mat,0,mat))
 finish('turret_gwd5_giant_base_'+kind,p,'base')

def top_bearing(radius=.42):return cyl('rotating_bearing',(0,0,.075),radius,.15,'g7_dark',12)

def charge_parts(simple=False):
 p=[top_bearing(1.06),box('faceted_charge_breech',(-.48,0,.54),(1.95,2.42,.78),'g7_taupe_light',.15),
    box('charge_crown',(-.55,0,1.00),(1.30,1.72,.18),'g7_taupe_light',.075)]
 rail=[(-.44,-.29),(.46,-.29),(2.10,-.20),(2.10,.10),(.20,.41),(-.44,.29)]
 for s in [-1,1]:
  p.append(cyl('lateral_capacitor_drum',(-.35,s*1.10,.60),.51,.30,'g7_taupe',8,(0,1,0)))
  p.append(cyl('capacitor_endplate',(-.35,s*1.275,.60),.43,.065,'g7_olive',8,(0,1,0)))
  p.append(slab('tapered_charge_shroud',[(x,s*(y+.68)) for x,y in rail],.33,.86,'g7_taupe_light',.08,'g7_taupe'))
  p.append(tube('heavy_charge_muzzle',(.20,s*.65,.56),(2.10,s*.65,.56),.22,.12,'g7_steel',8))
  for x in ([.70] if simple else [.55,1.04]):p.append(cyl('dark_accelerator_collar',(x,s*.65,.56),.26,.11,'g7_dark',8,(1,0,0)))
  for j in range(2 if simple else 4):
   p.append(rect('fork_cooling_louver',(.45+j*.30,s*.78,.85),(.095,.19,.025),'g7_taupe_dark'))
  for j in range(2 if simple else 4):p.append(rect('breech_cooling_louver',(-1.04+j*.19,s*.78,1.09),(.09,.22,.025),'g7_dark'))
 p.append(cyl('pale_ice_emitter_rod',(1.03,0,.63),.12,2.10,'g7_ice',8,(1,0,0)))
 return p

def inferno_parts(simple=False):
 p=[top_bearing(.96),box('hexagonal_thermal_breech',(-.52,0,.79),(1.92,2.28,1.25),'g7_taupe_light',.20),
    box('thermal_jacket_crown',(-.58,0,1.42),(1.18,1.53,.16),'g7_olive',.055)]
 ax=Vector((math.cos(math.radians(10)),0,math.sin(math.radians(10))))
 start=Vector((-.35,0,.93));end=start+ax*2.40
 p.append(slotted_tube('thick_inferno_barrel',start,end,.70,.48,'g7_steel',3))
 for s in [-1,1]:
  for j,x in enumerate([-.87,.02]):
   # Rear/outward exhaust: +X is the muzzle; each flank sweeps back by 132°.
   yaw=math.radians(132);tilt=math.radians(10)
   axis=Vector((math.cos(yaw)*math.cos(tilt),s*math.sin(yaw)*math.cos(tilt),math.sin(tilt)))
   center=Vector((x,s*1.15,.75))
   p.append(cyl('angled_thermal_coil',center,.24,.78,'g7_dark',8,axis))
   for t in ([-.05] if simple else [-.20,.10]):
    p.append(cyl('muted_crimson_coil_rib',center+axis*t,.26,.065,'g7_crimson',8,axis))
  for j in range(1 if simple else 3):p.append(rect('jacket_louver',(-1.01+j*.23,s*.55,1.50),(.10,.20,.025),'g7_taupe_dark'))
 return p

def mortar_parts(simple=False):
 # 2.0x the v1 barrel diameter, shorter than its diameter, 8-sided armor.
 ax=Vector((math.cos(math.radians(48)),0,math.sin(math.radians(48))))
 start=Vector((-.30,0,1.15));end=start+ax*2.00
 p=[top_bearing(1.08),box('siege_mortar_deck',(-.24,0,.39),(2.14,2.43,.48),'g7_olive',.14),
    tube('ultra_thick_octagonal_mortar',start,end,1.10,.76,'g7_olive',8),
    tube('heavy_chamfered_muzzle',end-ax*.24,end-ax*.008,1.23,.77,'g7_edge',8)]
 for s in [-1,1]:
  p.append(box('reinforced_elevation_cheek',(-.29,s*1.17,.79),(1.36,.30,1.12),'g7_ivory',.11))
  p.append(cyl('recessed_elevation_axle',(-.25,s*1.35,1.00),.30,.10,'g7_steel',8,(0,1,0)))
  a=start+Vector((-.10,s*1.13,-.24));b=end-ax*.39+Vector((0,s*1.13,-.18))
  p.append(cyl('sleek_side_recoil_ram',(a+b)/2,.12,(b-a).length,'g7_steel',8,b-a))
  if not simple:
   p.append(cyl('recoil_ram_breech',a,.16,.22,'g7_edge',8,b-a))
   p.append(rect('cradle_service_recess',(-.48,s*1.338,.60),(.45,.024,.13),'g7_taupe_dark'))
 p.append(box('mortar_breech_latch',(-.79,0,1.47),(.29,.43,.10),'g7_steel',.024))
 return p

def family_top(stem,kind,scale=1.,simple=False):
 parts={'charge':charge_parts,'inferno':inferno_parts,'mortar':mortar_parts}[kind](simple)
 for o in parts:o.data.transform(Matrix.Scale(scale,4))
 finish(stem,parts,'top','+X')
 STATS[stem].update(family_builder=kind+'_parts',family_scale=scale,simplified=simple,
   barrel_diameter=(2.20 if kind=='mortar' else 1.40 if kind=='inferno' else .44)*scale)

def mech_base(stem,size=2,h=.90,landing=False):
 r=size*.46
 p=[cyl('footprint_skirt',(0,0,.14),r,.28,'g7_dark',12),
    radial('tapered_armor',(0,0,0),[(.09,r*.97),(.25,r),(h*.68,r*.78),(h*.79,r*.72)],'g7_ivory',12),
    cyl('dark_ring',(0,0,h*.81),r*.58,h*.20,'g7_dark',12),
    cyl('steel_race',(0,0,h-.045),r*.58,.09,'g7_steel',12),
    cyl('bearing_surface',(0,0,h-.008),r*.48,.016,'g7_dark',12)]
 for a in [math.pi/4,3*math.pi/4,5*math.pi/4,7*math.pi/4]:
  x,y=math.cos(a)*r*.72,math.sin(a)*r*.72
  o=box('stabilizer',(x,y,.26),(r*.48,r*.52,.48),'g7_ivory',.07 if size==2 else .032)
  o.data.transform(Matrix.Translation((-x,-y,0)));o.data.transform(Matrix.Rotation(a,4,'Z'));o.data.transform(Matrix.Translation((x,y,0)));p.append(o)
 if landing:
  for s in [-1,1]:p.append(box('blast_spade',(s*.78,0,.19),(.23,.68,.38),'g7_steel',.05))
 panel_rivets(p[1],[13,16,19,22])
 if landing:
  for j in range(4):p.append(cyl('four_muted_ochre_dots',(-r*.86,(j-1.5)*r*.12,h*.54),.032,.025,'g7_amber',6,(-1,0,0)))
 finish(stem,p,'base')

def emp_base():
 p=[box('capacitor_platform',(0,0,.23),(2.9,2.7,.46),'g7_blue',.12),
    box('steel_deck',(0,0,.51),(2.55,2.36,.20),'g7_dark',.06),
    box('central_cassette',(0,0,.69),(1.8,1.8,.35),'g7_blue',.10),
    cyl('swivel_pedestal',(0,0,.96),.78,.28,'g7_steel',12)]
 for s in [-1,1]:
  for t in [-1,1]:
   p.append(box('outrigger',(s*1.18,t*1.18,.30),(.55,.57,.60),'g7_blue_hi',.07))
  p.append(box('longitudinal_rail',(0,s*.98,.71),(2.20,.15,.18),'g7_steel',.025))
 finish('turret_gwd5_emp_artillery_base',p,'base')

def emp_top():
 p=[top_bearing(.57),box('stepped_navy_artillery_breech',(-.53,0,.44),(1.23,1.43,.60),'g7_blue',.12),
    box('navy_breech_crown',(-.59,0,.79),(.92,1.03,.14),'g7_blue',.05),
    slotted_tube('single_emp_artillery_cannon',(-.15,0,.56),(1.65,0,.56),.36,.24,'g7_steel',3)]
 for s in [-1,1]:
  p.append(rect('dark_navy_barrel_side_band',(.78,s*.332,.56),(1.22,.036,.11),'g7_navy'))
  p.append(box('breech_side_cheek',(-.37,s*.66,.43),(.64,.24,.38),'g7_blue_hi',.045))
 for j in range(6):p.append(rect('dark_rear_louver',(-1.151,(j-2.5)*.145,.43),(.025,.075,.27),'g7_navy'))
 crest=[(-.60,-.04),(-.24,-.04),(-.24,-.20),(-.14,-.20),(-.14,-.04),(.10,-.04),(.22,0),(.10,.04),(-.14,.04),(-.14,.20),(-.24,.20),(-.24,.04),(-.60,.04)]
 p.append(slab('subtle_cross_dagger_crest',[(x-.41,y) for x,y in crest],.857,.875,'g7_ice',0,'g7_ice'))
 finish('turret_gwd5_emp_artillery_top',p,'top','+X')
 STATS['turret_gwd5_emp_artillery_top'].update(single_barrel=True,barrel_diameter=.72,recessed_dorsal_slots=3)

def rail_top(stem,emp=False,sleet=False,mini=False,charge=False):
 if mini:
  p=[top_bearing(.20),box('mini_receiver',(-.05,0,.26),(.50,.35,.23),'g7_ivory',.04),
     tube('mini_barrel',(.10,0,.27),(.78,0,.27),.075,.042,'g7_steel',8),
     box('rear_electronics',(-.28,0,.42),(.16,.28,.10),'g7_dark',.023)]
  for s in [-1,1]:
   p.append(box('mini_side',(0,s*.22,.28),(.28,.10,.17),'g7_ivory',.025))
   p.append(cyl('mini_joint',(-.04,s*.20,.25),.08,.11,'g7_steel',8,(0,1,0)))
  for x in [.32,.51]:p.append(cyl('mini_collar',(x,0,.27),.095,.08,'g7_dark',8,(1,0,0)))
 else:
  scale=1.35 if emp else 1.
  color='g7_blue' if emp else 'g7_taupe_light'
  p=[top_bearing(.42*scale),box('rail_receiver',(-.34,0,.38),(1.0*scale,1.10*scale,.50),color,.09),
     box('rear_crown',(-.48,0,.70),(.72*scale,.82*scale,.16),color,.05)]
  if sleet or charge:
   for s in [-1,1]:
    p.append(box('broad_cowling',(.15,s*.43,.48),(1.2,.34,.46),'g7_taupe_light',.065))
    p.append(tube('charge_tube',(.1,s*.28,.41),(1.15,s*.28,.41),.135,.08,'g7_steel',8))
    for x in [.35,.64]:p.append(cyl('charge_collar',(x,s*.28,.41),.18,.10,'g7_dark',8,(1,0,0)))
   p.append(cyl('thin_recessed_ice_channel',(.55,0,.43),.035,1.35,'g7_ice_channel',8,(1,0,0)))
   if sleet:
    for y in [-.49,-.16,.16,.49]:p.append(tube('scatter_emitter',(.7,y,.62),(1.17,y,.62),.078,.042,'g7_steel',6))
   else:p.append(box('rear_capacitor',(-.65,0,.85),(.32,.58,.12),'g7_olive',.025))
  else:
   # Open central channel is the sprite's defining twin-rail silhouette.
   gap_shift=0 if emp else .46/3
   for s in [-1,1]:
    poly=[(-.12,s*.18),(.25,s*.18),(.25,s*.23),(1.30*scale,s*.23),(1.58*scale,s*.32),(1.32*scale,s*.49),(.22,s*.49),(-.12,s*.42)]
    if not emp:
     poly=[(x,y-s*gap_shift) for x,y in poly]
     poly[4]=(poly[4][0],s*(.26-gap_shift))
    p.append(slab('accelerator_rail',poly,.31,.60,color,.045))
    channel_x=1.00*scale if emp else .94
    channel_length=1.0*scale if emp else .86
    p.append(rect('thin_ice_channel',(channel_x,s*(.34-gap_shift),.600),(channel_length,.035,.018),'g7_ice_channel'))
    for x in ([.25,.55,.85,1.15] if emp else [.42,.88]):
     p.append(cyl('accelerator_ring',(x*scale,s*(.36-gap_shift),.46),.16,.10,'g7_steel',6,(1,0,0)))
   if emp:
    for s in [-1,1]:
     for j in range(3):p.append(box('capacitor_bank',(-.61+j*.20,s*.51,.82),(.13,.20,.10),'g7_olive',.022))
   else:p.append(box('sighting_bridge',(-.08,0,.83),(.36,.18,.13),'g7_dark',.025))
  for s in [-1,1]:
   for j in range(3):p.append(box('receiver_vent',(-.67+j*.19,s*.37*scale,.807),(.09,.16,.035),'g7_dark',.01))
 finish(stem,p,'top','+X')

def aa_base():
 poly=[(-1.08,-.68),(-.86,-1.01),(-.52,-1.02),(.10,-.63),(1.10,-.23),(1.25,0),(1.10,.23),(.10,.63),(-.52,1.02),(-.86,1.01),(-1.08,.68)]
 p=[slab('triangular_stabilizer',poly,0,.32,'g7_ivory',.07),
    cyl('swivel_drum',(-.18,0,.46),.64,.38,'g7_dark',12),
    cyl('pedestal_armor',(0,0,.70),.52,.32,'g7_ivory',12),
    cyl('bearing_race',(0,0,.91),.48,.10,'g7_steel',12)]
 for s in [-1,1]:
  p += [cyl('rear_anchor',(-.81,s*.78,.28),.23,.22,'g7_steel',8),
        box('anchor_pad',(-.84,s*.79,.07),(.47,.47,.14),'g7_dark',.03)]
 p.append(box('forward_foot',(.94,0,.15),(.53,.33,.3),'g7_steel',.04))
 for j in [-1,0,1]:p.append(box('tracking_bus',(.42+j*.16,0,.345),(.08,.20,.04),'g7_olive',.01))
 finish('turret_gwd5_aa_base',p,'base')

def aa_top(rocket=False):
 p=[top_bearing(.38),box('high_angle_yoke',(-.14,0,.34),(.65,1.10,.40),'g7_steel',.07)]
 pitch=math.radians(22 if rocket else 18);direction=Vector((math.cos(pitch),0,math.sin(pitch)))
 if rocket:
  for s in [-1,1]:
   for z in [.46,.92]:
    a=Vector((-.32,s*.40,z));b=a+direction*1.37
    p.append(beam('pod_armored_case',a,b,.42,'g7_edge'))
    p.append(tube('recessed_rocket_tube',b-direction*.28,b+direction*.06,.18,.13,'g7_steel',8))
    p.append(cyl('recessed_warhead',b-direction*.17,.12,.04,'g7_brass',8,direction))
  p.append(box('sensor_head',(-.05,0,1.00),(.36,.26,.18),'g7_dark',.04))
  p.append(box('sensor_glass',(.14,0,1.02),(.035,.16,.08),'g7_lens',.01))
 else:
  p.append(box('quad_receiver',(-.20,0,.59),(.76,1.25,.38),'g7_ivory',.06))
  for s in [-1,1]:
   for z in [.53,.86]:
    a=Vector((.04,s*.40,z));b=a+direction*1.51
    p.append(tube('aa_autocannon',a,b,.083,.043,'g7_steel',8))
    p.append(cyl('barrel_collar',a+direction*.28,.12,.17,'g7_dark',8,direction))
   p.append(cyl('ammo_drum',(-.42,s*.82,.54),.26,.29,'g7_dark',10,(0,1,0)))
   p.append(cyl('ammo_end',(-.42,s*.99,.54),.22,.06,'g7_red',10,(0,1,0)))
  p.append(beam('radar_stem',(-.59,0,.65),(-.67,0,1.04),.10,'g7_steel'))
  p.append(radial('radar_dish',(-.66,0,1.04),[(-.04,.15),(.01,.25),(.08,.22),(.10,.08)],'g7_steel',10,(1,0,.35)))
  p.append(box('radar_eye',(-.52,0,1.08),(.06,.10,.08),'g7_lens',.012))
 finish('turret_gwd5_aa_rocket_top' if rocket else 'turret_gwd5_aa_mg_top',p,'top','+X')

def arc_wrapper():
 source=MODELS/'turret_annihilator_arc.obj'
 bpy.ops.object.select_all(action='DESELECT');bpy.ops.wm.obj_import(filepath=str(source))
 parts=list(bpy.context.selected_objects);pal={}
 for line in source.with_suffix('.mtl').read_text().splitlines():
  t=line.split()
  if t and t[0]=='newmtl':key=t[1]
  elif t and t[0]=='Kd':pal[key]=tuple(map(float,t[1:4]))
 # Preserve the approved rail geometry, with only Batch 7's matte palette.
 pal.update(bronze=PALETTE['g7_taupe'],bronze_edge=PALETTE['g7_taupe_dark'],capacitor=PALETTE['g7_edge'],dark=PALETTE['g7_dark'],lens=PALETTE['g7_lens'])
 used={o.material_slots[p.material_index].material.name.split('.')[0] for o in parts for p in o.data.polygons}
 pal={k:v for k,v in pal.items() if k in used}
 for o in parts:
  o.data.transform(Matrix.Rotation(-math.pi/2,4,'Z')@Matrix.Scale(1.20,4)@o.matrix_world);o.matrix_world=Matrix.Identity(4)
 finish('turret_gwd5_arc_top',parts,'top','+X',pal)

def sector(name,a0,a1,r,ri,z0,z1):
 # Intentionally broken ring sectors, individually closed and outward wound.
 n=6;v=[]
 for z,rad in [(z0,r),(z1,r),(z1,ri),(z0,ri)]:
  for j in range(n):
   a=a0+(a1-a0)*j/(n-1);v.append((rad*math.cos(a),rad*math.sin(a),z+(0.025 if j%2 else 0)))
 f=[]
 for k in range(4):
  for j in range(n-1):f.append((k*n+j,k*n+j+1,((k+1)%4)*n+j+1,((k+1)%4)*n+j))
 f += [(0,n,2*n,3*n),(n-1,4*n-1,3*n-1,2*n-1)]
 return mesh(name,v,f,'g7_edge')

def broken():
 p=[cyl('wreck_foundation',(0,0,.14),.93,.28,'g7_dark',12),cyl('scorched_pit',(0,0,.29),.68,.10,'g7_scorch',12)]
 for a,b in [(20,123),(137,248),(270,346)]:p.append(sector('shattered_ring',math.radians(a),math.radians(b),.88,.60,.23,.69))
 for s in [-1,1]:p.append(box('ruined_buttress',(-.47,s*.62,.27),(.63,.45,.50),'g7_ivory',.06))
 p += [box('slumped_receiver',(.51,-.49,.30),(.70,.48,.40),'g7_rust',.06),
       tube('broken_barrel',(.38,-.54,.40),(1.02,-.65,.13),.15,.10,'g7_scorch',8)]
 for j,(mat,y) in enumerate([('g7_amber',-.14),('g7_red',.0),('g7_blue_hi',.14)]):
  p.append(beam('severed_cable',(-.29,y,.36),(-.05,y+.06,.57),.035,mat))
 p.append(box('shrapnel',(.32,.50,.07),(.42,.28,.14),'g7_steel',.025))
 finish('turret_gwd5_broken',p,'static')

def shield(low=False):
 indicator='g7_amber' if low else 'g7_ice_channel'
 p=[cyl('compact_projector_foot',(0,0,.04),.325,.08,'g7_dark',12),
    radial('single_squat_domed_hub',(0,0,0),[(.065,.325),(.14,.34),(.26,.31),(.36,.24),(.40,.18)],'g7_ivory',12),
    cyl('armored_lower_collar',(0,0,.13),.337,.07,'g7_dark',12),
    radial('metallic_emitter_cap',(0,0,0),[(.395,.18),(.445,.18),(.470,.135)],'g7_steel',12),
    cyl('recessed_muted_indicator_band',(0,0,.442),.181,.014,indicator,12),
    cyl('top_circular_metallic_disc',(0,0,.473),.115,.014,'g7_edge',12)]
 for j in range(4):
  a=math.tau*j/4;x,y=math.cos(a)*.30,math.sin(a)*.30
  p.append(box('low_profile_stabilizer_lug',(x,y,.075),(.10 if j%2==0 else .16,.16 if j%2==0 else .10,.09),'g7_olive',.025))
 finish('shield_gwd5_low_angle' if low else 'shield_gwd5_high_angle',p,'static')

def main():
 reset()
 for kind in ['charge','inferno','mortar']:giant_base(kind)
 family_top('turret_gwd5_giant_top_charge','charge');family_top('turret_gwd5_giant_top_inferno','inferno');family_top('turret_gwd5_giant_top_mortar','mortar')
 emp_base();emp_top()
 aa_base();aa_top();aa_top(True)
 mech_base('turret_gwd5_mech_base_2x2')
 rail_top('turret_gwd5_charge_sleet_top',sleet=True);rail_top('turret_gwd5_railgun_top');arc_wrapper()
 mech_base('turret_gwd5_landing_mortar_base',2,.86,True);family_top('turret_gwd5_mech_mortar_top','mortar',.48,True)
 broken();mech_base('turret_gwd5_mech_base_1x1',1,.82)
 rail_top('turret_gwd5_mech_mini_top',mini=True);family_top('turret_gwd5_mech_charge_top','charge',.50,True);family_top('turret_gwd5_mech_inferno_top','inferno',.48,True)
 shield();shield(True)
 (HERE/'manifest_batch7.json').write_text(json.dumps(STATS,indent=2)+'\n')
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'batch7_kit.blend'),check_existing=False)
 for name,s in STATS.items():print(name,s['triangles'],s['bounds_blender'])
if __name__=='__main__':main()
