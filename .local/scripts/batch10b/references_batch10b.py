"""Read-only source atlas; writes only Batch 10B review assets."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import json
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
OUT=ROOT/'.local/renders/batch10b'
SRC=Path('/mnt/h/Steam/steamapps/workshop/content/294100/3550578949/Cont/Textures')
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
def font(n): return ImageFont.truetype(FONT,n)
def main():
    OUT.mkdir(parents=True,exist_ok=True)
    sheet=Image.new('RGB',(2160,1690),(232,233,229));d=ImageDraw.Draw(sheet)
    d.text((24,14),'BATCH 10B | ORIGINAL SPRITES - SOUTH / EAST / NORTH',font=font(28),fill=(26,30,33))
    metadata={}
    for row,base in enumerate(['Ergate','HermitCrab','MoleCricket']):
        for col,(anc,view) in enumerate((a,v) for a in ('','Ancient') for v in ('south','east','north')):
            p=SRC/f'{base}{anc}_{view}.png';im=Image.open(p).convert('RGBA')
            metadata[p.name]={'size':im.size,'alpha_bounds':im.getbbox()}
            x=col*360;y=65+row*460
            d.text((x+8,y),f'{base}{anc} / {view}',font=font(17),fill=(30,35,40))
            im.thumbnail((350,400),Image.Resampling.LANCZOS)
            sheet.paste(im,(x+(360-im.width)//2,y+35+(400-im.height)//2),im)
    for i,name in enumerate(['Things/Rangeweapon/BuildingDestroyer.png','Things/Rangeweapon/miaomiaogongju.png']):
        im=Image.open(SRC/name).convert('RGBA');metadata[name]={'size':im.size,'alpha_bounds':im.getbbox()}
        box=im.getbbox();im=im.crop(box) if box else im
        im.thumbnail((800,170),Image.Resampling.NEAREST)
        x=30+i*1060;d.text((x,1450),name,font=font(20),fill=(25,30,35));sheet.paste(im,(x,1500),im)
    sheet.save(OUT/'ref_sheet.png')
    masks=Image.new('RGB',(1800,1530),(224,226,223));md=ImageDraw.Draw(masks)
    for row,base in enumerate(['Ergate','HermitCrab','MoleCricket']):
        for col,view in enumerate(['south','east','north']):
            p=SRC/f'Mech_{base}_{view}.png';im=Image.open(p).convert('RGBA')
            r,g,b,a=im.split();metadata[p.name]={'size':im.size,'R_bbox':r.getbbox(),'R_extrema':r.getextrema(),'G_extrema':g.getextrema(),'B_extrema':b.getextrema()}
            for k,show in enumerate([im,Image.merge('RGBA',(r,r,r,Image.new('L',im.size,255)))]):
                x=(col*2+k)*300;y=row*510
                md.text((x+6,y+8),f'{base}/{view} '+('RGB' if k==0 else 'R PAINT'),font=font(16),fill=(20,25,30))
                show.thumbnail((296,460));masks.paste(show,(x+2,y+40),show)
    masks.save(OUT/'ref_masks.png')
    (HERE/'reference_metadata.json').write_text(json.dumps(metadata,indent=2))
if __name__=='__main__': main()
