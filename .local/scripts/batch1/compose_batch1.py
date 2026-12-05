"""Compose review sheets from actual Blender renders and supplied 2D cards."""
import json,shutil
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageChops
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
REND=ROOT/'.local/renders/batch1';REF=ROOT/'.local/refs/batch1'
BG=(25,30,37); PANEL=(39,46,55); WHITE=(235,240,244); CYAN=(144,221,236); MUTED=(166,180,195)
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
def font(n):return ImageFont.truetype(FONT,n)
def text(im,xy,s,n=18,color=WHITE):ImageDraw.Draw(im).text(xy,s,font=font(n),fill=color)
def tile(im,path,box,label='',crop=False):
    x,y,w,h=box;ImageDraw.Draw(im).rounded_rectangle((x,y,x+w,y+h),radius=8,fill=PANEL)
    if isinstance(path,Image.Image): src=path.convert('RGB')
    else:src=Image.open(path).convert('RGB')
    if crop:
        diff=ImageChops.difference(src,Image.new('RGB',src.size,src.getpixel((0,0)))).convert('L')
        bbox=diff.point(lambda v:255 if v>16 else 0).getbbox()
        if bbox:src=src.crop(bbox)
    src.thumbnail((w-8,h-30 if label else h-8),Image.Resampling.LANCZOS)
    im.paste(src,(x+(w-src.width)//2,y+(h-(30 if label else 0)-src.height)//2))
    if label:text(im,(x+9,y+h-25),label,14,MUTED)
def card_crop(name,row,col):
    src=Image.open(REF/(name+'_ref.png'))
    return src.crop((14+270*col,56+292*row,270+270*col,312+292*row))

def mech_review(name,title):
    source_name={'marine_lancer':'marine_lancer','recon_scyther':'recon_scyther'}[name]
    views=REND/name/('unarmed' if name=='marine_lancer' else '')
    w=1664;h=1655;out=Image.new('RGB',(w,h),BG)
    text(out,(20,16),title+'  /  Reference comparison',30)
    text(out,(20,57),'Supplied GWD5 sprite and R-channel mask  |  Actual exported OBJ renders',17,MUTED)
    for c,label in enumerate(['2D SOUTH','2D EAST','2D NORTH','3D SOUTH','3D EAST','3D NORTH']):text(out,(20+c*274,94),label,16,CYAN)
    rows=[('YOUNG / WILD',['03_front','04_side_right','06_back']),
          ('CONTROLLED / CYAN 0.5×',['11f_player_faction_front','11d_player_faction_side_right','11g_player_faction_back']),
          ('R-CHANNEL MASK / CYAN ZONE CHECK',['11f_player_faction_front','11d_player_faction_side_right','11g_player_faction_back']),
          ('ANCIENT / 100+ YEARS',['12b_ancient_south','12c_ancient_east','12d_ancient_north'])]
    for r,(label,render_views) in enumerate(rows):
        y=124+r*302;text(out,(20,y),label,16,CYAN)
        for c in range(3):tile(out,card_crop(source_name,r,c),(20+c*274,y+27,256,256))
        for c,v in enumerate(render_views):tile(out,views/(v+'.png'),(20+(c+3)*274,y+27,256,256))
    y=1353;text(out,(20,y),'ISOMETRIC / DETAIL / MOUNTED EQUIPMENT',17,CYAN)
    extra=[(REND/name/'01_iso_front_right.png','Mounted / front right'),(REND/name/'02b_iso_back_left.png','Back / left'),
           (REND/name/'09_head_closeup.png','Head / sensor'),(REND/name/'08_bottom_34.png','Ground / underside'),
           (REND/name/'11c_player_faction_top.png','Faction / top'),(REND/name/'10_ingame_zoom.png','Gameplay scale')]
    if name=='marine_lancer':
        extra[4]=(REND/name/'psy_equipped/01_iso_front_right.png','Psychic lance equipped')
        extra[5]=(REND/name/'weapons/charge_lance/13_standalone_ground.png','Charge lance / dropped')
    for c,(p,label) in enumerate(extra):tile(out,p,(20+c*274,y+30,256,256),label)
    path=REND/name/'review_comparison.png';out.save(path);print('SHEET',path)

def centipede_review():
    out=Image.new('RGB',(1390,1110),BG);name='centipede_sword';p=REND/name
    text(out,(20,18),'Centipede Sword  /  Burner body parity + plasma chainsaw',27)
    text(out,(20,58),'GWD5 uses the vanilla Burner sprite. Source PNGs copied read-only from the reference project.',15,MUTED)
    src=Path('/home/txc_king/dev/MechModel/.local/refs')
    for n in ['vanilla_burner_front','vanilla_burner_side','vanilla_burner_ctrl_front','vanilla_burner_ctrl_side']:
        shutil.copy2(src/(n+'.png'),REF/(n+'.png'))
    for c,label in enumerate(['2D SOUTH','2D EAST','3D FRONT / RIGHT','3D EAST','3D BACK / LEFT']):text(out,(20+c*274,95),label,15,CYAN)
    for r,(label,front,side,files) in enumerate([
        ('WILD / YOUNG','vanilla_burner_front','vanilla_burner_side',['01_iso_front_right','04_side_right','02b_iso_back_left']),
        ('CONTROLLED / VANILLA FACTION BANDS','vanilla_burner_ctrl_front','vanilla_burner_ctrl_side',['11_player_faction_blue','11d_player_faction_side_right','11e_player_faction_iso_left'])]):
        y=126+r*305;text(out,(20,y),label,17,CYAN)
        for c,n in enumerate([front,side]):
            image=Image.open(REF/(n+'.png')).convert('RGBA');bg=Image.new('RGBA',image.size,(66,70,78,255));bg.alpha_composite(image)
            tile(out,bg,(20+c*274,y+28,256,256))
        for c,v in enumerate(files):tile(out,p/(v+'.png'),(20+(c+2)*274,y+28,256,256))
    y=747;text(out,(20,y),'NATIVE AGE PREVIEW / SIX SEGMENTS / WEAPON DETAILS',17,CYAN)
    extra=[('12_ancient_100plus','Ancient / 100+'),('09_head_closeup','Burner face / optic'),('11c_player_faction_top','Twin nested faction bands'),
           ('weapons/plasma_sword/06_back','Plasma saw / profile'),('weapons/plasma_sword/13_standalone_ground','Plasma saw / dropped')]
    for c,(v,label) in enumerate(extra):tile(out,p/(v+'.png'),(20+c*274,y+30,256,256),label,crop=c>=3)
    text(out,(20,1065),'Exterior Burner forms retained; hidden mating surfaces trimmed for part and outline clearance.',15,MUTED)
    path=p/'review_comparison.png';out.save(path);print('SHEET',path)

def overview():
    out=Image.new('RGB',(1380,1810),BG)
    text(out,(26,18),'GWD5  /  BATCH 1',36);text(out,(27,66),'IsoRim Waylith 1.7 · Api 69+ · 3 mechanoids + 3 bespoke weapons',19,MUTED)
    names=['marine_lancer','recon_scyther','centipede_sword'];titles=['MARINE LANCER · 1.8','RECON SCYTHER · 1.8','CENTIPEDE SWORD · 3.0']
    for c,(name,title) in enumerate(zip(names,titles)):
        x=24+c*452;text(out,(x+5,113),title,21,CYAN)
        for r,(file,label) in enumerate([('01_iso_front_right','Wild / young'),('11_player_faction_blue','Controlled / cyan 0.5×'),('02b_iso_back_left','Back / side')]):
            folder=REND/name
            if name=='marine_lancer' and r>0:folder=folder/'unarmed'
            tile(out,folder/(file+'.png'),(x,150+r*440,424,424),label)
    text(out,(26,1484),'STANDALONE WEAPONS / SIDE PROFILES',22,CYAN)
    charge=json.loads((HERE/'manifest_weapon_marine_charge_lance.json').read_text())['total_triangles']
    gears=[('marine_lancer/weapons/charge_lance',f'Marine Charge Lance · {charge:,} tris'),
           ('marine_lancer/weapons/psy_lance','Marine Psy Lance · 236 tris'),
           ('centipede_sword/weapons/plasma_sword','Heavy Plasma Sword · 1,196 tris')]
    for c,(p,label) in enumerate(gears):tile(out,REND/p/'06_back.png',(24+c*452,1524,424,228),label,crop=True)
    text(out,(26,1775),'20 OBJ files · 0 topology issues · 0 BVH crossings · 288 articulated poses · live game review pending',16,MUTED)
    path=REND/'batch1_overview.png';out.save(path);print('SHEET',path)

if __name__=='__main__':
    mech_review('marine_lancer','Marine Lancer');mech_review('recon_scyther','Recon Scyther');centipede_review();overview()
