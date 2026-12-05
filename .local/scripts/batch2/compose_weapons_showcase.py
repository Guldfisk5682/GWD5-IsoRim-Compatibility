"""Dedicated nine-weapon multi-angle sheet and the four-pod orbital fixture."""
from pathlib import Path
from PIL import Image
from compose_batch2 import text,tile,BG,MUTED,OUT
def main():
    specs=[('high_charge_lance','HIGH CHARGE LANCE','Black Lancer'),('needle_launcher_defence','DEFENCE NEEDLE LAUNCHER','Black Legionary'),
      ('mini_shotgun','MINI-SHOTGUN','Black Militor'),('beam_graser','BEAM GRASER','Black Tesseron'),('black_cane','BLACK CANE','Black Apocriton')]
    specs += [('floating_'+k,'FLOATING CANNON: '+label,'Orbital emitter') for k,label in [('charge','CHARGE'),('emp','EMP'),('bomb','BOMB'),('inferno','INFERNO')]]
    sheet=Image.new('RGB',(1536,3830),BG)
    text(sheet,(24,18),'BLACK-CLAD WEAPONS & ORBITAL PROPS — v2',30)
    text(sheet,(24,61),'Exact 3D geometry • 512px / 32 samples per view • Preview-only vanilla weapon props add no duplicate bindings',16,MUTED)
    for x,label in [(270,'FLAT PROFILE'),(690,'3/4 ISOMETRIC'),(1110,'GROUND / DROPPED')]:text(sheet,(x,99),label,18,MUTED)
    for i,(name,label,owner) in enumerate(specs):
        y=133+i*336;folder=OUT/'showcase'/name
        words=label.split();lines=['']
        for w in words:
            if len(lines[-1])+len(w)>20:lines.append('')
            lines[-1]+=(' ' if lines[-1] else '')+w
        for j,line in enumerate(lines):text(sheet,(20,y+92+j*25),line,17)
        text(sheet,(20,y+167),owner,15,MUTED)
        for col,view in enumerate(['profile','01_iso_front_right','13_standalone_ground']):
            x=252+col*420;tile(sheet,folder/(view+'.png'),(x,y,x+320,y+320))
    y=3170;text(sheet,(24,y),'BLACK TESSERON — FOUR-POD ORBITAL SETUP',25)
    text(sheet,(24,y+40),'Native phases 0° / 90° / 180° / 270° • Radius 0.8 cells • Height 1.13 cells • Adult chassis scale 1.066667',17,MUTED)
    text(sheet,(24,y+70),'Illustrative outward aiming pose built from runtime dimensions; this is an offline preview, not a game capture.',16,MUTED)
    for col,view in enumerate(['01_iso_front_right','02b_iso_back_left']):
        x=210+col*650;tile(sheet,OUT/'showcase/tesseron_orbit'/(view+'.png'),(x,y+111,x+512,y+623))
    sheet.save(OUT/'black_weapons_showcase.png')
    print('COMPOSED',OUT/'black_weapons_showcase.png')
if __name__=='__main__':main()
