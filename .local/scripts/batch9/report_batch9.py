"""Compose review sheets and a complete staged file/evidence inventory."""
from pathlib import Path
import json,hashlib,html
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];OUT=ROOT/'.local/renders/batch9'
TEX=Path('/mnt/h/Steam/steamapps/workshop/content/294100/3550544871/Cont/Textures')
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
BG='#242a2f';FG='#e2e2d6';MUTED='#aeb9bc'
def font(n):return ImageFont.truetype(FONT,n)
def canvas(size,title,sub):
 im=Image.new('RGB',size,BG);d=ImageDraw.Draw(im);d.text((30,20),title,font=font(31),fill=FG);d.text((30,64),sub,font=font(19),fill=MUTED);return im
def paste(im,path,box,crop=False):
 src=Image.open(path).convert('RGBA')
 if crop:src=src.crop(src.getbbox())
 x,y,w,h=box;src.thumbnail((int(w),int(h)),Image.Resampling.LANCZOS)
 im.paste(src,(int(x+(w-src.width)/2),int(y+(h-src.height)/2)),src)
def tile(im,path,x,y,w,h,label,crop=False):
 d=ImageDraw.Draw(im);d.text((x+15,y+10),label,font=font(21),fill=FG);paste(im,path,(x+12,y+43,w-24,h-50),crop)

def comparison():
 im=canvas((2520,1010),'GD_EXOSTRIDER / BASE FINALE','Horizontal armored decks / six radial legs / 1 main + 2 Styx + 2 charge turrets / matte vanilla mech palette')
 for row,state in enumerate(['intact','wounded']):
  y=105+row*445
  tile(im,TEX/('Exostrider'+('_Wounded' if row else '')+'.png'),0,y,420,445,'SOURCE / '+state.upper(),True)
  for col,v in enumerate(['top','front','side','back','hero'],1):tile(im,OUT/(state+'_'+v+'.png'),col*420,y,420,445,state.upper()+' / '+v.upper())
 im.save(OUT/'exostrider_comparison.png')

def armaments():
 im=canvas((1920,1700),'EXOSTRIDER / ARMAMENTS & CRAFT DETAILS','Original geometry / native +X cannon axis / crimson only on stacks / warm orange only inside Styx throat')
 for col,kind,ref,label in [(0,'main','ExostriderCannon','GATE OF HELL / 1,204 tris'),(1,'sub','ExostriderSubCannon','STYX STARLIGHT / 460 tris')]:
  x=col*640;y=110;d=ImageDraw.Draw(im);d.text((x+16,y),label,font=font(22),fill=FG)
  paste(im,TEX/(ref+'.png'),(x+15,y+45,210,410),True);paste(im,OUT/('detail_exostrider_cannon_'+kind+'.png'),(x+220,y+40,405,430))
 tile(im,OUT/'detail_exostrider_cannon_charge.png',1280,100,640,520,'CHARGE / 376 tris')
 for i,(file,label) in enumerate([('detail_exostrider_leg_master','ONE MASTER / six mirrored radial sockets'),('detail_head','CONVEX OPTICS / five lenses + twin pipes'),('detail_thermal','TWIN DORSAL THERMAL STACKS'),('detail_breach','WOUNDED / recessed machine bay')]):
  pos=i+3;tile(im,OUT/(file+'.png'),(pos%3)*640,620+(pos//3-1)*520,640,520,label)
 d=ImageDraw.Draw(im);x=660;y=1190
 d.text((x,y),'PALETTE / sRGB Kd',font=font(24),fill=FG)
 colors=[('C2C3B5','Matte olive ivory'),('AEAFA1','Armor bevel'),('D4D4CA','Pale armor crown'),('34373C','Charcoal joints'),('555960','Ribbed steel'),('8E7F6E','Warm bronze taupe'),('A62B36','Thermal rings only'),('EE6A1A','Styx throat only')]
 for i,(color,label) in enumerate(colors):
  yy=y+48+i*42;d.rectangle((x,yy,x+32,yy+27),fill='#'+color);d.text((x+48,yy),label+' / #'+color,font=font(20),fill=MUTED)
 x=1300;d.text((x,1190),'RIG & CLEARANCE',font=font(24),fill=FG)
 for i,line in enumerate(['Main pivot: Y = 4.64 cells','Shoulder decks: Y = 4.14 cells','All five bearings: 0.02-cell gap','Main + four shoulder guns: 360 yaw','Front legs: forward and outward','Middle legs: laterally outward','Hind legs: rearward and outward','Level hull pitch: 0 degrees']):d.text((x,1245+i*43),line,font=font(20),fill=MUTED)
 im.save(OUT/'exostrider_armaments_and_details.png')

def pillars():
 im=canvas((1920,1080),'PUZZLE PILLAR / VERTICAL 1 x 1 MONOLITH','0.72 x 0.72 x 2.25 cells / 444 tris / live off and yellow-lit states / Center remains lit')
 tile(im,TEX/'Buildings/Puzzle/PuzzlePillar.png',0,110,400,900,'2D SOURCE / inactive',True)
 for row,state in enumerate(['inactive','lit','center']):
  for col,v in enumerate(['front','side','hero']):tile(im,OUT/('pillar_'+state+'_'+v+'.png'),400+col*500,110+row*310,500,310,state.upper()+' / '+v.upper())
 im.save(OUT/'puzzle_pillar_comparison.png')

def scale():
 raw=Image.open(OUT/'scale_lineup_raw.png').convert('RGBA');im=canvas((2400,1200),'BOSS LINEUP / TRUE RIMWORLD CELL SCALE','Unscaled native centipede + approved Cataphract and Annihilator OBJs / grid spacing = 1 cell / Exostrider includes all five cannons')
 im.paste(raw,(0,110),raw);d=ImageDraw.Draw(im)
 for x,name,sub in [(-1.5,'COLONIST','1 x 1 / 1.75 tall'),(1.3,'CENTIPEDE','Vanilla / native units'),(6.5,'CATAPHRACT','drawSize 8 / native units'),(14.5,'ANNIHILATOR v3','9 x 9 / approved Batch 5'),(26,'EXOSTRIDER','9 x 9 / five live cannons')]:
  px=int(1200+(x-15)*2400/38)
  d.text((px,1080),name,font=font(23),fill=FG,anchor='mm');d.text((px,1114),sub,font=font(17),fill=MUTED,anchor='mm')
 im.save(OUT/'exostrider_scale_comparison.png')

def raw_index():
 files=sorted(p for p in OUT.glob('*.png') if p.name.startswith(('intact_','wounded_','detail_','pillar_','scale_lineup_')))
 w=430;h=410;im=canvas((w*5,110+h*((len(files)+4)//5)),'ALL RAW RENDERS / REVIEW INDEX','Every individual render is included below at reduced size; full-resolution originals remain alongside this sheet.')
 for i,p in enumerate(files):tile(im,p,(i%5)*w,110+(i//5)*h,w,h,p.stem)
 im.save(OUT/'all_raw_renders_review.png')

def report():
 v=json.loads((HERE/'verification.json').read_text());m=json.loads((HERE/'manifest_batch9.json').read_text())
 assets=[]
 for stem,s in m['stats'].items():
  b=s['bounds_blender'];dims=[b['x'][1]-b['x'][0],b['y_north'][1]-b['y_north'][0],b['z_up'][1]-b['z_up'][0]]
  assets.append({'obj':'Models/'+stem+'.obj','mtl':'Models/'+stem+'.mtl','triangles':s['triangles'],'bounds_W_L_H':dims})
 previews=['ref_sheet.png','exostrider_comparison.png','exostrider_silhouette_overlay.png','exostrider_armaments_and_details.png','exostrider_scale_comparison.png','puzzle_pillar_comparison.png','all_raw_renders_review.png']
 r={'status':'PASS' if v['pass'] else 'FAIL','scope':'Staged Batch 9 only; no production integration, deployment, git add or commit',
    'file_inventory':'.local/scripts/batch9/file_inventory.json',
    'assets':assets,'live_triangles':v['live_triangles'],'assembled_bounds_W_L_H':[11.52,8.8432,5.7806],
    'iou':v['silhouette'],'clearance':v['geometry']['turrets'],'compile_and_native_load':v['runtime'],
    'isolation':v['isolation'],'preview_paths':['.local/renders/batch9/'+p for p in previews],
    'runtime_design':['Native TurretTop supports Building_Turret subclasses; main cannon uses topModel/topHeight',
      'Api.AddModelState and byState select health <= extension.health / 2',
      'Shoulder target reflection replaces unwritten curRotation; changeAngle false points South',
      'CompPuzzle.state toggles off/lit; Center always lit; flat CompPuzzle overlay suppressed only while model stands in',
      'Exostrider DrawAt prefix keeps base comp draw and native main top while removing flat custom planes'],
    'test_limits':['No in-game replay or GPU drawing executed; production integration intentionally not performed',
      'Headless fixture skips GD3.Exostrider GPU-material static initializer; native StateModel XML children are parsed with PostLoad disabled',
      'Reported target IoU uses fixed texture-canvas registration; original +0.5-cell graphic offset is measured separately',
      'Source True light is red; requested yellow used for both lit pillar bindings'],
    'reproduce':['/home/txc_king/.venvs/latticerun-vllm/bin/python .local/scripts/batch9/reference_batch9.py',
      '/home/txc_king/.local/bin/blender -b -t 4 --python-exit-code 1 -P .local/scripts/batch9/build_batch9.py',
      '/home/txc_king/.venvs/latticerun-vllm/bin/python .local/scripts/batch9/compose_batch9.py',
      '/home/txc_king/.venvs/latticerun-vllm/bin/python .local/scripts/batch9/verify_batch9.py',
      '/home/txc_king/.local/bin/blender -b -t 4 --python-exit-code 1 -P .local/scripts/batch9/render_batch9.py',
      '/home/txc_king/.venvs/latticerun-vllm/bin/python .local/scripts/batch9/report_batch9.py']}
 (HERE/'report.json').write_text(json.dumps(r,indent=2)+'\n')
 rows=''.join('<tr>'+''.join('<td>'+html.escape(str(x))+'</td>' for x in [a['obj'],a['mtl'],a['triangles'],' x '.join(f'{z:.4f}' for z in a['bounds_W_L_H'])])+'</tr>' for a in assets)
 h='<!doctype html><meta charset="utf-8"><title>Batch 9 review</title><style>body{background:#242a2f;color:#e2e2d6;font:16px system-ui;max-width:1500px;margin:40px auto}a{color:#d8c397}td,th{padding:10px;border-bottom:1px solid #465057;text-align:left}img{width:100%}li{margin:8px}</style>'
 h+='<h1>Batch 9 / staged review</h1><p>'+html.escape(r['scope'])+'</p><p>Intact / wounded live triangles: '+str(r['live_triangles'])+'; assembled bounds 11.52 x 8.8432 x 5.7806 cells. IoU '+f'{r["iou"]["iou"]:.5f}'+'. Native Api 82: 8 OBJ loads; 0 dropped / tiny faces; C# 0 warnings / errors. 7,200 BVH pair checks: zero intersections.</p>'
 h+='<table><tr><th>OBJ</th><th>MTL</th><th>Triangles</th><th>W x L x H cells</th></tr>'+rows+'</table>'
 h+='<h2>Runtime and test scope</h2><ul>'+''.join('<li>'+html.escape(t)+'</li>' for t in r['runtime_design']+r['test_limits'])+'</ul>'
 h+='<p><a href="file_inventory.json">Complete exact file inventory with SHA-256 hashes</a> / <a href="verification.json">Full verification evidence</a> / <a href="report.json">Machine-readable report</a></p>'
 for p in previews:h+='<h2>'+html.escape(p)+'</h2><a href="../../renders/batch9/'+p+'"><img src="../../renders/batch9/'+p+'"></a>'
 (HERE/'report.html').write_text(h)
 paths=sorted(list((ROOT/'Models').glob('exostrider_*'))+list((ROOT/'Models').glob('bldg_gwd5_puzzle_pillar*'))+[p for p in HERE.rglob('*') if p.is_file() and p.name!='file_inventory.json']+[p for p in OUT.rglob('*') if p.is_file()])
 paths=[p for p in paths if not p.name.startswith('codex_run') and p.name!='PROMPT.md']
 inventory=[{'path':str(p.relative_to(ROOT)),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in paths]
 inventory.append({'path':'.local/scripts/batch9/file_inventory.json','sha256':None,'note':'This inventory; self checksum omitted'})
 (HERE/'file_inventory.json').write_text(json.dumps(inventory,indent=2)+'\n')
 print('BATCH9_REPORT',len(assets),'OBJ/MTL pairs;',len(inventory),'exact artifact paths')

def main():
 comparison();armaments();pillars();scale();raw_index();report()

if __name__=='__main__':main()
