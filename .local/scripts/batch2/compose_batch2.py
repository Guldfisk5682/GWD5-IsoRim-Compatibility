"""Six sprite/model comparison sheets, detail crops, and a unified overview."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];OUT=ROOT/'.local/renders/batch2'
KINDS=['militor','scyther','lancer','legionary','tesseron','apocriton']
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
def font(size):return ImageFont.truetype(FONT,size)
BG=(28,32,37);FG=(231,233,229);MUTED=(164,190,193)
def text(im,xy,s,size=18,color=FG):ImageDraw.Draw(im).text(xy,s,font=font(size),fill=color)
def tile(im,path,box,crop=None):
    img=Image.open(path).convert('RGB')
    if crop:img=img.crop(crop)
    img.thumbnail((box[2]-box[0],box[3]-box[1]),Image.Resampling.LANCZOS)
    im.paste(img,(box[0]+(box[2]-box[0]-img.width)//2,box[1]+(box[3]-box[1]-img.height)//2))
def detail(kind):
    folder=OUT/('black_'+kind)
    spec=dict(militor=('south.png',(90,246,420,420),'Leather belt / twin brass buckles'),
       scyther=('east.png',None,'Attached spine / flowing duster'),
       lancer=('north.png',(84,155,425,340),'Radio / teal indicators'),
       legionary=('north.png',None,'Straight overcoat / wrap collar'),
       tesseron=('east.png',(95,230,390,478),'Pocketed flap / exposed wheel'),
       apocriton=('north.png',(132,210,358,420),'Eight-tooth rear cog / mantle'))[kind]
    return folder/spec[0],spec[1],spec[2]
def main(selected=None):
    for kind in selected or KINDS:
        folder=OUT/('black_'+kind);m=json.loads((HERE/f'manifest_black_{kind}.json').read_text())
        im=Image.new('RGB',(1040,1240),BG)
        version='v3' if m.get('revision')=='batch2_v3' else 'v2'
        text(im,(24,16),f'BLACK {kind.upper()}  |  {version} Sprite / 3D review',25)
        text(im,(24,51),f"Fixed sage-grey + noir  |  {m['total_triangles']:,} triangles  |  512 px / 32 samples",16,MUTED)
        ref=Image.open(ROOT/f'.local/refs/batch2/black_{kind}_ref.png').convert('RGB')
        for i,(label,src) in enumerate(zip(['SOUTH','EAST','NORTH'],['south','east','north'])):
            x=22+i*340;text(im,(x,88),'2D '+label,17,MUTED)
            r=ref.crop((14+i*270,56,270+i*270,312));r=r.resize((316,316),Image.Resampling.LANCZOS);im.paste(r,(x,114))
            text(im,(x,447),'3D '+label,17,MUTED)
            tile(im,folder/(src+'.png'),(x,472,x+316,788))
        text(im,(22,810),'ISO / HEAD / TAILORING DETAIL',19,MUTED)
        for i,(src,label) in enumerate([('iso_front_right.png','Front-right iso'),('head_closeup.png','Hat / head close-up')]):
            x=22+i*340;tile(im,folder/src,(x,843,x+316,1159));text(im,(x,1172),label,16)
        p,crop,label=detail(kind);tile(im,p,(702,843,1018,1159),crop);text(im,(702,1172),label,14)
        im.save(folder/'review_comparison.png')
    overview=Image.new('RGB',(1480,1425),BG)
    text(overview,(24,16),'GWD5  |  BATCH 2 v3 — THE BLACK-CLAD SIX',30)
    text(overview,(24,58),'Front-right iso / back-left iso / key detail  •  Fixed noir palette  •  Solid reusable tailoring',17,MUTED)
    for n,kind in enumerate(KINDS):
        x=20+(n%2)*740;y=98+(n//2)*326;folder=OUT/('black_'+kind)
        text(overview,(x,y),f'BLACK {kind.upper()}',20)
        m=json.loads((HERE/f'manifest_black_{kind}.json').read_text());text(overview,(x+410,y+3),f"{m['total_triangles']:,} tris",16,MUTED)
        tile(overview,folder/'iso_front_right.png',(x,y+32,x+252,y+284))
        tile(overview,folder/'iso_back_left.png',(x+260,y+32,x+512,y+284))
        p,crop,label=detail(kind);tile(overview,p,(x+520,y+46,x+714,y+264),crop)
        text(overview,(x,y+291),'FRONT-RIGHT',12,MUTED);text(overview,(x+260,y+291),'BACK-LEFT',12,MUTED)
        short=dict(militor='Belt / twin brass buckles',scyther='Attached spine / duster',lancer='Radio / teal indicators',legionary='Straight coat / high collar',tesseron='Pocket / exposed wheel',apocriton='Eight-tooth rear cog')[kind]
        text(overview,(x+520,y+291),short,11,MUTED)
    text(overview,(24,1085),'STANDALONE WEAPONS & FOUR ORBITAL EMITTERS',21)
    props=[('weapon_high_charge_lance','High Charge Lance'),('weapon_needle_launcher_defence','Defence Needle Launcher')]+[('floating_cannon_'+s,l) for s,l in [('charge','Charge / blue'),('emp','EMP / white'),('bomb','Bomb / yellow'),('inferno','Inferno / red')]]
    for i,(name,label) in enumerate(props):
        x=20+i*244;src='13_standalone_ground.png' if name.startswith('weapon_') else '01_iso_front_right.png'
        tile(overview,OUT/name/src,(x,1120,x+230,1350));text(overview,(x,1362),label,14)
    text(overview,(24,1400),'Review artifact • Cycles + shared IsoRim outline renderer • no faction / ancient duplicate passes',12,MUTED)
    overview.save(OUT/'batch2_overview.png')
    grid=Image.new('RGB',(1400,1380),BG)
    views=['south','east','north','iso_front_right','iso_back_left','head_closeup','underside']
    for row,kind in enumerate(KINDS):
        for col,view in enumerate(views):
            x=col*200;y=row*230
            text(grid,(x+4,y+4),kind+' / '+view,12)
            tile(grid,OUT/('black_'+kind)/(view+'.png'),(x+4,y+24,x+196,y+216))
    grid.save(OUT/'inspection_grid.png')
    print('COMPOSED:',len(selected or KINDS),'review_comparison.png + batch2_overview.png')
if __name__=='__main__':
    import sys
    main([x.removeprefix('black_') for x in sys.argv[1:]] or None)
