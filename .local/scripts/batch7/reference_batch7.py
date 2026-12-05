"""Read-only source audit and labeled reference sheet; no native geometry is copied."""
import sys
sys.dont_write_bytecode = True
import json, hashlib, math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[3]
HERE=Path(__file__).resolve().parent
OUT=ROOT/'.local/renders/batch7'
ISO=Path('/mnt/h/Steam/steamapps/workshop/content/294100/3819577715')
GWD=Path('/mnt/h/Steam/steamapps/workshop/content/294100/3550544871')
TARGETS=['Turret_GiantChargeBlaster','PlayerTurret_GiantChargeBlaster','Turret_GiantChargeInferno','Turret_GiantAutoMortar','Turret_GiantAutoMortar_Script','PlayerTurret_EMPArtillery','PlayerTurret_AntiAirMachineGun','PlayerTurret_AntiAirRocketPod','PlayerTurret_ChargeSleetTurret','PlayerTurret_RailgunTurret','PlayerTurret_ArcTurret','Turret_LandingAutoMortar','PlayerTurret_LandingAutoMortar','PlayerTurret_Broken','PlayerTurret_AutoMiniTurret','PlayerTurret_AutoChargeBlaster','PlayerTurret_AutoInferno','PlayerTurret_AutoMortar','GD_FullAngelShieldProjector','GD_LowAngelShieldProjector','GD_AbilityShieldProjector']
REFS=['GiantMechTurret/GiantMechTurretBase.png','GiantMechTurret/GiantMechTurretBase_Charge.png','GiantMechTurret/GiantMechTurretBase_Inferno.png','GiantMechTurret/GiantMechTurret_Charge.png','GiantMechTurret/GiantMechTurret_Inferno.png','GiantMechTurret/GiantMortarTurret.png','EMPArtillery_base.png','EMPArtillery_Top.png','AntiAirTurret_Base.png','AntiAirMachineGun.png','AntiAirRocketPod.png','ChargeSleetTurret_Top.png','RailgunTurret_Top.png','ArcThrower_Top.png','MortarMechLarge_Base.png','BrokenTurret.png']

def obj_metrics(path):
    pts=[]; faces=[]; mat=''; groups={}
    for line in path.read_text().splitlines():
        t=line.split()
        if not t: continue
        if t[0]=='v':pts.append(tuple(map(float,t[1:4])))
        elif t[0]=='usemtl':mat=t[1]
        elif t[0]=='f':
            f=[int(q.split('/')[0])-1 for q in t[1:]];faces.append(f)
            groups.setdefault(mat,[]).extend(pts[i] for i in f)
    bounds=lambda p:{a:[round(min(q[i] for q in p),5),round(max(q[i] for q in p),5)] for i,a in enumerate('XYZ')}
    return dict(bounds_obj=bounds(pts),triangles=sum(len(f)-2 for f in faces),materials={k:bounds(v) for k,v in groups.items()},sha256=hashlib.sha256(path.read_bytes()).hexdigest())

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    files=['Buildings_Mech_GiantCluster.xml','Buildings_Mech_Turrets.xml','Buildings_Quest.xml','Buildings_Security.xml','Buildings_Shields.xml']
    defs=[]
    for file in files:
        p=GWD/'1.7/Default/Defs/ThingDefs_Buildings'/file
        tree=ET.parse(p);defs.extend(list(tree.getroot()))
    names={d.get('Name'):d for d in defs if d.get('Name')}
    def val(d,key):
        q=d.find(key)
        if q is not None:return q.text
        parent=names.get(d.get('ParentName'))
        return val(parent,key) if parent is not None else None
    targets={}
    for d in defs:
        name=d.findtext('defName')
        if name in TARGETS:
            targets[name]={'parent':d.get('ParentName'),**{k:val(d,k) for k in ['thingClass','size','rotatable','graphicData/texPath','graphicData/drawSize','building/turretGunDef','building/turretTopDrawSize','building/turretTopOffset']}}
    native={}
    nt=ET.parse(ISO/'Defs/Models.xml')
    for d in nt.getroot():
        if d.findtext('defName') in ['R3D_Turret_AutoMiniTurret','R3D_Turret_AutoChargeBlaster','R3D_Turret_AutoInferno','R3D_Turret_AutoMortar','R3D_BroadshieldProjector']:
            native[d.findtext('defName')]={q.tag:q.text for q in d}
    geometry={}
    for stem in ['mech_turret_large','mech_turret_gun_chargeblaster','mech_turret_gun_mortar','turret_mini','turret_gun_mini','mech_turret_mini','mech_turret_gun_mini']:
        geometry[stem]=obj_metrics(ISO/'Models'/f'{stem}.obj')
    geometry['our_approved_arc']=obj_metrics(ROOT/'Models/turret_annihilator_arc.obj')
    result={'target_count':len(targets),'targets':targets,'native_definitions':native,'native_metrics_read_only':geometry,'conventions':{'barrel_forward_obj':'+X','barrel_forward_loaded':'+X','yaw':'aim - 90 degrees','pivot':'OBJ origin (0,0,0); add topHeight * fit.y','footprint_fit':'sx=size.x/builtFor.x; sz=size.z/builtFor.y; sy=sqrt(sx*sz); drawSize is ignored'}}
    (HERE/'reference_audit.json').write_text(json.dumps(result,indent=2))
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16)
    sheet=Image.new('RGB',(1440,4*365+70),(225,228,229));draw=ImageDraw.Draw(sheet)
    draw.text((20,18),'BATCH 7 / GWD5 SOURCE SPRITES  •  all 16 requested references',fill=(20,30,40),font=font)
    for i,rel in enumerate(REFS):
        x=(i%4)*360;y=70+(i//4)*365
        im=Image.open(GWD/'Cont/Textures/Buildings'/rel).convert('RGBA')
        crop=im.crop(im.getbbox());crop.thumbnail((322,300),Image.Resampling.LANCZOS)
        draw.rounded_rectangle((x+8,y+4,x+352,y+355),radius=8,fill=(245,245,241))
        sheet.paste(crop,(x+(360-crop.width)//2,y+20+(300-crop.height)//2),crop)
        draw.text((x+15,y+325),Path(rel).name,fill=(22,30,38),font=font)
    sheet.save(OUT/'ref_sheet.png')
    print(json.dumps(result,indent=2))

if __name__=='__main__':main()
