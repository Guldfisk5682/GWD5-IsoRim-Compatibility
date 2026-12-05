"""Compose clean sprite/model comparisons; never rescale lineup subjects."""
from pathlib import Path
import json
from PIL import Image,ImageDraw,ImageFont,ImageOps
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];OUT=ROOT/'.local/renders/batch10b'
SRC=Path('/mnt/h/Steam/steamapps/workshop/content/294100/3550578949/Cont/Textures')
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
BG=(235,236,232);FG=(31,39,43)
def font(n):return ImageFont.truetype(FONT,n)
def tile(sheet,path,box,label,crop=False):
    d=ImageDraw.Draw(sheet);x,y,w,h=box
    d.rounded_rectangle((x,y,x+w,y+h),12,fill=(247,247,244))
    d.text((x+12,y+10),label,font=font(20),fill=FG)
    im=Image.open(path).convert('RGBA')
    if crop and im.getbbox():im=im.crop(im.getbbox())
    im.thumbnail((w-18,h-47),Image.Resampling.LANCZOS)
    sheet.paste(im,(x+(w-im.width)//2,y+39+(h-47-im.height)//2),im)
def main():
    weapon_tris=json.loads((HERE/'build_stats.json').read_text())['exp_ergate_weapon']['triangles']
    names=[('exp_ergate','Ergate','Mech_Ergate | mechanical antlion'),('exp_march','HermitCrab','Mech_march | siege hermit-crab fortress'),('exp_tyrant','MoleCricket','Mech_tyrant | burrowing mole-cricket')]
    for fam,ref,title in names:
        mf=json.loads((HERE/('manifest_'+fam+'.json')).read_text());sheet=Image.new('RGB',(1920,1840),BG);d=ImageDraw.Draw(sheet)
        d.text((24,14),'BATCH 10B v7 / '+title,font=font(30),fill=FG)
        d.text((24,55),f"drawSize {mf['drawSize']} | explicit ModelDef.scale 1 | authored in RimWorld cells",font=font(20),fill=FG)
        for j,anc in enumerate(['','Ancient']):
            for k,view in enumerate(['south','east','north']):
                tile(sheet,SRC/f'{ref}{anc}_{view}.png',(20+k*630,94+j*300,610,290),f'2D {anc or "Young"} / {view}',crop=True)
        for i,view in enumerate(['front','side','back','hero']):
            tile(sheet,OUT/fam/f'young_{view}.png',(20+(i%2)*945,710+(i//2)*405,925,395),'3D / '+view.upper())
        for i,(path,label) in enumerate([(OUT/fam/'old_hero.png','Native Api82 Ancient / 100+'),(OUT/fam/'faction_hero.png','Player faction paint'),
            (OUT/'weapon_closeup.png',f'BuildingDestroyer / {weapon_tris} tris') if fam=='exp_ergate' else (OUT/fam/'young_top.png','Dorsal silhouette')]):
            tile(sheet,path,(20+i*630,1530,610,295),label)
        sheet.save(OUT/('exp10b_'+fam.removeprefix('exp_')+'_comparison.png'))
        # All individual output PNGs are included at readable size for inspection.
        paths=sorted((OUT/fam).glob('*.png'));cols=4;rows=(len(paths)+cols-1)//cols
        atlas=Image.new('RGB',(1920,65+rows*465),BG);ad=ImageDraw.Draw(atlas)
        ad.text((22,12),fam+' / ALL EXPORTED-MESH REVIEW VIEWS',font=font(27),fill=FG)
        for i,p in enumerate(paths):tile(atlas,p,(12+(i%cols)*480,62+(i//cols)*465,456,450),p.stem)
        atlas.save(OUT/(fam+'_inspection.png'))
    scene=Image.open(OUT/'scale_lineup_scene.png').convert('RGB')
    # Crop unused sky/floor uniformly; every subject keeps the same pixel scale.
    crop_top=210;scene=scene.crop((0,crop_top,2400,1050));footer=100+scene.height+20
    line=Image.new('RGB',(2400,footer+120),BG);line.paste(scene,(0,100));ld=ImageDraw.Draw(line)
    ld.text((24,16),'BATCH 10B | 1:1 WORLD-CELL GIANT LINEUP',font=font(35),fill=FG)
    ld.text((24,61),'One camera / 1 cell grid / actual ModelDef scales / no independent image resizing',font=font(22),fill=FG)
    data=json.loads((HERE/'scale_lineup.json').read_text())
    for e in data['models']:
        x,y=e['label_pixel'];y+=100-crop_top
        name=e['name'];text=f"{name}\ndrawSize {e['drawSize']}"
        if e['key']=='colonist':text='Colonist\n1 x 1 cell'
        if e['key']=='cataphract':text+=' | scale 8/3'
        ld.multiline_text((x,y+12),text,anchor='ma',align='center',font=font(17),fill=(250,251,248),stroke_width=1,stroke_fill=(26,33,36))
    x=20
    for i,e in enumerate(data['models']):
        w,l,h=e['world_dimensions_WLH'];xx=20+i*398
        ld.text((xx,footer),e['name'],font=font(19),fill=FG)
        ld.text((xx,footer+31),f'W {w:.3f} x L {l:.3f} x H {h:.3f}',font=font(18),fill=FG)
        ld.text((xx,footer+60),'cells | 1 x 1 reference' if i==0 else f"drawSize {e['drawSize']} / 3 = {e['drawSize']/3:.3f}x",font=font(17),fill=FG)
    line.save(OUT/'exp10b_scale_lineup.png')
    print('COMPOSE_BATCH10B_PASS')
if __name__=='__main__':main()
