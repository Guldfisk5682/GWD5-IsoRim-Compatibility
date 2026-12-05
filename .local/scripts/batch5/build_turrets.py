"""Turret roots at origin; Blender +Y / loaded IsoRim +Z is muzzle forward."""
from kit import *

def build():
    p=[cylinder('arc_turntable',(0,0,.07),.35,.14,'dark',10),
       cylinder('arc_rounded_breech',(0,-.18,.29),.38,.35,'bronze',12),
       cylinder('arc_top_sensor',(0,-.21,.49),.105,.075,'bronze_edge',8),
       cylinder('arc_sensor_glass',(0,-.21,.533),.058,.018,'lens',6)]
    for side in (-1,1):
        # Side notches are in the rail profile itself, not overlapping boxes.
        poly=[(side*x,y) for x,y in [(.20,-.19),(.39,-.19),(.43,.10),(.40,.22),(.43,.34),
              (.39,.45),(.42,.58),(.37,.69),(.39,.83),(.27,1.00),(.21,.95),(.26,.82),(.24,.69),(.28,.58),(.25,.45),(.29,.34),(.25,.22),(.26,.06)]]
        p.append(slab('arc_notched_rail',poly,.22,.43,'bronze',0,'bronze_edge'))
        for j in range(3):
            p.append(cylinder('arc_root_coil',(side*.31,-.14+j*.085,.35),.103,.045,'capacitor',6,axis=(0,1,0)))
        p.append(box('arc_silver_inner_step',(side*.235,.55,.445),(.046,.66,.035),'capacitor',0))
    p.append(box('arc_rear_vent_plate',(0,-.50,.305),(.49,.045,.20),'bronze_edge',0))
    p.append(box('arc_rear_vent_slot',(0,-.529,.315),(.34,.016,.08),'dark',0))
    arc=join('turret_annihilator_arc',p)
    p=[cylinder('charge_turntable',(0,0,.06),.34,.12,'dark',10),
       box('charge_armored_receiver',(0,-.10,.27),(.73,.64,.36),'armor_shade',.055),
       box('charge_receiver_crown',(0,-.15,.49),(.53,.42,.09),'armor',.025)]
    for s in (-1,1):
        p.append(cylinder('charge_barrel',(s*.22,.52,.30),.115,.90,'dark',8,axis=(0,1,0)))
        p.append(ring('charge_muzzle',(s*.22,.99,.30),.145,.083,.13,'steel',8,axis=(0,1,0)))
        p.append(cylinder('charge_muzzle_recess',(s*.22,.94,.30),.080,.025,'recess',8,axis=(0,1,0)))
        for j in range(2):
            p.append(cylinder('charge_cooling_fin',(s*.22,.24+j*.18,.30),.15,.065,'steel_hi',6,axis=(0,1,0)))
        p.append(box('charge_energy',(s*.22,.09,.466),(.18,.25,.035),'glow_energy',0))
    charge=join('turret_annihilator_charge',p)
    return arc,charge
