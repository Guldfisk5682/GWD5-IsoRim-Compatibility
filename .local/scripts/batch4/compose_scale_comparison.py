"""Add exact dimension labels around one unchanged Blender world render."""
from pathlib import Path
import json
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];OUT=ROOT/'.local/renders/batch4'
def main():
 data=json.loads((HERE/'scale_comparison.json').read_text());models=data['models'];native_scale=models['cataphract']['scale']
 font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
 def ft(size):return ImageFont.truetype(font,size)
 canvas=Image.new('RGB',(1600,1350),(26,31,38));draw=ImageDraw.Draw(canvas)
 draw.text((28,20),'1:1 WORLD-SCALE PROOF',font=ft(34),fill=(235,239,243))
 draw.text((28,67),'ONE SHARED ORTHOGRAPHIC CAMERA  |  FLOOR GRID = 1 x 1 RIMWORLD CELL  |  FULLY FORMED / UNARMED',font=ft(19),fill=(171,191,210))
 raw=Image.open(OUT/'scale_comparison_scene.png').convert('RGB');assert raw.size==(1600,1000)
 canvas.paste(raw,(0,110))
 for i,(key,m) in enumerate(models.items()):
  x=28+i*800;y=1130;color=(94,215,236) if key=='vanilla' else (247,214,82)
  draw.text((x,y),('LEFT: VANILLA CENTIPEDE' if key=='vanilla' else 'RIGHT: CATAPHRACT CENTIPEDE'),font=ft(25),fill=color)
  draw.text((x,y+39),f'drawSize {m["drawSize"]:.1f}  |  bodySize {m["bodySize"]:.1f}  |  <scale> '+('1.0' if key=='vanilla' else f'{native_scale:.8f}'),font=ft(20),fill=(229,234,239))
  w,l,h=m['world_dimensions_WLH'];draw.text((x,y+72),f'W {w:.3f} x L {l:.3f} x H {h:.3f} cells',font=ft(24),fill=(229,234,239))
  draw.text((x,y+108),'Better IsoRim vanilla-parity body' if key=='vanilla' else 'Accepted v2 body; height includes bridge + antenna',font=ft(17),fill=(166,185,203))
 draw.text((28,1298),f'Configured model scale: {native_scale:.8f}x. BodySize is not an additional linear multiplier. Mesh bounds exclude outlines.',font=ft(19),fill=(177,197,215))
 canvas.save(OUT/'scale_comparison.png')
 print('SCALE_LABELS_PASS: shared world render retained at its original pixel dimensions.')
if __name__=='__main__':main()
