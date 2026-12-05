import sys
sys.dont_write_bytecode=True
from pathlib import Path
import json, math, hashlib
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[2]; OUT=ROOT/'.local/renders/batch8'; MODELS=ROOT/'Models'
GWD=Path('/mnt/h/Steam/steamapps/workshop/content/294100/3550544871'); TEX=GWD/'Cont/Textures/Buildings'
ISO=Path('/mnt/h/Steam/steamapps/workshop/content/294100/3819577715')
# File stem, canonical North footprint, reference, contact sheet group.
ASSETS=[
 ('band_node',(2,2),'GDBandNode','player'),
 ('comm_station',(1,2),'GD_CommunicationStation_north','player'),
 ('central_recharger',(11,10),'AnnihilatorCharger','player'),
 ('charge_enhancer',(3,3),'GiantMechTurret/GiantChargeEnhancer','enhancers'),
 ('plasma_enhancer',(3,3),'GiantMechTurret/GiantPlasmaEnhancer','enhancers'),
 ('shortwave_receiver',(1,1),'GiantMechTurret/ShortWaveReceiver_north','enhancers'),
 ('large_capsule',(5,5),'LargeMechCapsule','enhancers'),
 ('large_capsule_empty',(5,5),'LargeMechCapsule_empty','enhancers'),
 ('archo_booby_mine',(1,1),'GiantMechTurret/ArchoBoobyMine','enhancers'),
 ('mech_server_normal',(1,1),'Fortress/Server_normal','enhancers'),
 ('mech_server_true',(1,1),'Fortress/Server_true','enhancers'),
 ('mech_server_false',(1,1),'Fortress/Server_false','enhancers'),
 ('aircraft_facility',(6,4),'AircraftFacility','megastructures'),
 ('mech_container',(5,5),'GiantMechTurret/MechanicalContainer','megastructures'),
 ('psychic_radio',(5,5),'PsychicRadio','megastructures'),
 ('psychic_suppression',(5,5),'PsychicSuppressionMarrow','megastructures'),
 ('psychic_berserk',(5,5),'PsychicBerserkMarrow','megastructures')]
BINDINGS=dict(zip(['GD_BandNode','GD_CommunicationStation','CentralRecharger','GiantChargeEnhancer','GiantPlasmaEnhancer','GD_ShortWaveReceiver','LargeMechCapsule','LargeMechCapsule_Empty','ArchoTrap_BoobyMine','MechServer_Normal','MechServer_True','MechServer_False','MechAircraftFacility','GD_MechanicalContainer','PsychicRadio','PsychicSuppressionMarrow','PsychicBerserkMarrow'],[a[0] for a in ASSETS]))
BINDINGS['PsychicShieldMarrow']='psychic_radio'
PREFIX='bldg_gwd5_'
SURFACES={a[0]:0.0 for a in ASSETS}; SURFACES['central_recharger']=.26;SURFACES['comm_station']=.81
# v2: all building materials are matte; no glow_/flame_/ember_ identifiers.
def rgb(hex_color):return tuple(int(hex_color[i:i+2],16)/255 for i in (1,3,5))
PALETTE={name:rgb(value) for name,value in {
 'armor':'#D8D6CC','armor_shade':'#C6C4B8','steel':'#5E6268',
 'dark':'#3B3E42','recess':'#494C50','lining':'#555953',
 'olive':'#C6C4B8','olive_light':'#D8D6CC','olive_shade':'#ABA89B',
 'bronze':'#97865C','bronze_dark':'#71684F','archo_olive':'#A5A58B',
 'screen':'#4E5957','telemetry_blue':'#829AA3','pale_ice':'#B4C4CC',
 'etch_yellow':'#BCBA7B','emblem_gold':'#C4BE73','neutral_indicator':'#B7B07C',
 'indicator_red':'#9A6560','indicator_green':'#73906E','slit_red':'#785954',
 'plasma_amber':'#C9914D','plasma_highlight':'#D5A159',
 'deck_silver':'#B8B6AE','deck_shade':'#A2A098','hex_pad':'#686B68','hex_pad_face':'#7C7F79',
 'coil_metal':'#9B9D97','coil_highlight':'#C2C2B9','rib_steel':'#8D8F8B',
 'receiver_gray':'#9A9C99'
}.items()}

def read_obj(path):
 v=[];f=[];m=[];cur=None;libs=[]
 for l in Path(path).read_text().splitlines():
  t=l.split()
  if not t:continue
  if t[0]=='v':v.append(tuple(map(float,t[1:4])))
  elif t[0]=='f':f.append(tuple(int(k.split('/')[0])-1 for k in t[1:]));m.append(cur)
  elif t[0]=='usemtl':cur=t[1]
  elif t[0]=='mtllib':libs.append(t[1])
 return v,f,m,libs

# Native Thing.InteractionCell minus TrueCenter for CentralRecharger at North.
DOCK_NORTH_OFFSET=.5
