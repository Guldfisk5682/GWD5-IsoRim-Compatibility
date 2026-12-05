"""Verify, render and compose the four requested review sheets.
Use PIL Python specified in task. --compose-only reuses verified render tiles.
"""
import sys,json,subprocess,argparse,os
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[3];HERE=Path(__file__).resolve().parent;OUT=ROOT/'.local/renders/batch6'
TEX=Path('/mnt/h/Steam/steamapps/workshop/content/294100/3550544871/Cont/Textures')
BODIES=['male','female','thin','fat','hulk'];VIEWS=['front','back','side','iso']
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
def font(n):return ImageFont.truetype(FONT,n)
def img(path):return Image.open(path).convert('RGBA')
def ref(name):
 im=img(TEX/name);box=im.getbbox()
 if box:im=im.crop(box)
 return im

def sheet(filename,title,subtitle,rows,cols,cell=390):
 top=110;labelh=35;w=cols*cell;h=top+len(rows)*(cell+labelh)
 canvas=Image.new('RGB',(w,h),(32,39,48));draw=ImageDraw.Draw(canvas);draw.text((22,17),title,font=font(27),fill=(238,240,244));draw.text((22,61),subtitle,font=font(16),fill=(180,191,204))
 for r,row in enumerate(rows):
  for c,(label,source) in enumerate(row):
   x,y=c*cell,top+r*(cell+labelh);draw.rectangle((x+5,y+3,x+cell-5,y+cell+labelh-4),fill=(64,73,86));draw.text((x+13,y+9),label,font=font(18),fill=(235,239,247))
   im=source.copy() if isinstance(source,Image.Image) else img(OUT/source)
   im.thumbnail((cell-20,cell-20),Image.Resampling.LANCZOS);canvas.paste(im,(x+(cell-im.width)//2,y+labelh+(cell-im.height)//2),im if im.mode=='RGBA' else None)
 canvas.save(OUT/filename)

def compose():
 hatref=ref('Apparel/GD_BlackHat.png');beltref=ref('PolarizedLight.png')
 rows=[]
 for prefix,label,reference in [('hat_alone','Hat / standalone',hatref),('hat_worn','Hat / official head',ref('Apparel/GD_BlackHat_south.png')),('belt_alone','Belt / native frame',beltref)]:
  rows.append([(label+' / 2D',reference)]+[(v.capitalize(),prefix+'_'+v+'.png') for v in ['front','side','back','iso']])
 rows.append([('Belt worn / Male', 'bare_belt_male_iso.png'),('Male front','bare_belt_male_front.png'),('Fat front','bare_belt_fat_front.png'),('Hulk front','bare_belt_hulk_front.png'),('Native fit','bare_belt_hulk_iso.png')])
 sheet('apparel_hat_belt_comparison.png','Batch 6 | Rangers\' bowler and Polarized Light','Fixed charcoal / pale silver. Three native unlit gold rails. OBJ -Z forward.',rows,5,350)
 rows=[[(x,ref(y)) for x,y in [('2D south','Apparel/GD_BlackWindbreaker_Male_south.png'),('2D east','Apparel/GD_BlackWindbreaker_Male_east.png'),('2D north','Apparel/GD_BlackWindbreaker_Male_north.png'),('2D Backlight north','Apparel/Backlight_Male_north.png')]],[(v.capitalize(),f'coat_male_{v}.png') for v in ['front','side','back','iso']]]
 sheet('apparel_windbreaker_comparison.png','Batch 6 | Rangers\' windbreaker','Male on official upper + lower + head. Raised silver scrolls and turned brocade facings.',rows,4,460)
 rows=[[(b.capitalize()+' / '+v,f'ensemble_{b}_{v}.png') for b in BODIES] for v in VIEWS]
 sheet('apparel_all_bodies_fit.png','Batch 6 | Five independently tailored builds','Rows: Front / Back / Side / Isometric. Official BodyScales; native WornGear.Place belt fit.',rows,5,420)
 rows=[[('Hat / '+v,'hat_worn_'+v+'.png') for v in ['front','side','iso']],[(b.capitalize()+' / bare front',f'bare_belt_{b}_front.png') for b in ['male','fat','hulk']],[(b.capitalize()+' / bare isometric',f'bare_belt_{b}_iso.png') for b in ['male','fat','hulk']]]
 sheet('apparel_over_vanilla_check.png','Batch 6 | Standalone wear sanity check','Hat on the actual head; belt on bare Male / Fat / Hulk, with native horizontal auto-fit.',rows,3,450)

def compose_windbreaker():
 rows=[[(x,ref(y)) for x,y in [('2D south','Apparel/GD_BlackWindbreaker_Male_south.png'),('2D east','Apparel/GD_BlackWindbreaker_Male_east.png'),('2D north','Apparel/GD_BlackWindbreaker_Male_north.png'),('2D Backlight north','Apparel/Backlight_Male_north.png')]],[(v.capitalize(),f'coat_male_{v}.png') for v in ['front','side','back','iso']]]
 sheet('apparel_windbreaker_comparison.png',"Batch 6 v2 | Victorian cloak-windbreaker",'Continuous shoulder drape, curved silver scrollwork, and fitted waist. Approved hat and belt retained.',rows,4,460)
 rows=[[(b.capitalize()+' / '+v,f'ensemble_{b}_{v}.png') for b in BODIES] for v in VIEWS]
 sheet('apparel_all_bodies_fit.png','Batch 6 v2 | Five independently tailored builds','Rows: Front / Back / Side / Isometric. Smooth cloak silhouette; native WornGear.Place belt fit.',rows,5,420)

def report():
 r=json.loads((HERE/'verification.json').read_text());rt=json.loads((HERE/'runtime_verification.json').read_text());assert r['pass'] and rt['pass']
 # Compare the independent Python simulation to all ten calls into the installed DLL.
 for fit in rt['belt_placements']:
  key=fit['body']+('_coat' if fit['dressed'] else '_bare');p=r['belt_fits'][key]
  assert abs(p['sx']-fit['sx'])<2e-6 and abs(p['sz']-fit['sz'])<2e-6,(key,p,fit)
 (HERE/'render_manifest.json').write_text(json.dumps({'native_api':rt['api'],'native_outline_width':.03,'source':'Installed ObjLoader.Load hull plus SmoothFigures.NormalsOf','model_sha256':{p.name:__import__('hashlib').sha256(p.read_bytes()).hexdigest() for p in (ROOT/'Models').glob('apparel_gd_*.obj')},'tiles':sorted(p.name for p in OUT.glob('*.png') if p.name.startswith(('ensemble_','coat_','hat_','belt_','bare_')))},indent=2))
 models=sorted((ROOT/'Models').glob('apparel_gd_*'));scripts=sorted(p for p in HERE.iterdir() if p.is_file());pngs=sorted(OUT.glob('*.png'))
 lines=['Batch 6 v2 apparel refinement','',f'Geometry audit: PASS. Installed IsoRim Api {rt["api"]}: native XML / OBJ / glow / palette / WornGear.Place PASS.','No in-game scene has been exercised; renderer uses the official geometry and native fitting matrices.','', 'Shipped models (each OBJ has a same-stem MTL):']
 for name,st in r['geometry'].items():lines.append(f'  Models/{name}: {st["triangles"]} tris; min area {st["min_area"]:.9f}; closed components {st["closed_components"]}; hygiene PASS')
 lines+=['','Approved hat / belt OBJ, MTL, builder and blend SHA256s unchanged: '+str(r.get('approved_assets_unchanged')),'Required coat surface clearance >= 0.010. Triangle cap 2000.','','Exact torso-to-garment minimum distances, before BodyScales:']
 for b,f in r['body_fits'].items():lines.append(f'  {b}: {f["min_surface_clearance"]:.9f}; minimum radial gap {f["min_radial_clearance"]:.9f}; protruding vertices/samples {f["protruding_samples"]}; triangle crossings {f["triangle_crossings"]}')
 lines+=['','Fat / Hulk waist changes against approved v1:']
 for b,fields in r.get('waist_change_v1',{}).items():
  for f,v in fields.items():lines.append(f'  {b} {f}: {v["v1"]:.9f} -> {v["v2"]:.9f}; reduction {v["reduction_percent"]:.3f}%')
 gap_path=HERE/'waist_v2_comparison.json'
 if gap_path.exists():
  lines+=['','Rear-corner belt gap comparison (52 section rays per build at Y=0.296, after native fitting and BodyScales):']
  for b,v in json.loads(gap_path.read_text()).items():
   lines.append(f'  {b}: mean radial gap {v["v1"]["mean_radial_gap"]:.9f} -> {v["v2"]["mean_radial_gap"]:.9f}; reduction {v["mean_gap_reduction_percent"]:.3f}%')
 lines+=['','Belt auto-fit: native scan y=[0.25,0.35], gap=0.006, clamps=[0.7,2.4], no Y stretch.']
 for b,f in r['belt_fits'].items():lines.append(f'  {b}: sx={f["sx"]:.9f}, sz={f["sz"]:.9f}; exact gap={f["min_surface_clearance"]:.9f}; crossings={f["triangle_crossings"]}')
 h=r['hat_fit'];lines+=['',f'Hat exact head clearance {h["min_head_clearance"]:.9f}; scalp sample gap {h["min_scalp_clearance"]:.9f}; brim low={h["brim_low"]:.9f} vs stock {h["official_brim_low"]:.3f}; eye gap={h["eye_vertical_clearance"]:.9f}.','', 'Staged bindings:', '  Apparel_GD_BlackHat -> ApparelModelDef, slot Head.', '  Apparel_GD_BlackWindbreaker -> ApparelModelDef, slot Body, under Hidden; five bodyModels plus Male fallback.', '  GD_PolarizedLight -> WornGearDef, mount belt. No tintMaterials: fixed colours.', '', 'Verified native behavior:', '  People.Dress tests Shell before OnSkin/Middle, sets coat and continues; bare upper/lower remain drawn.', '  under Hidden suppresses mid/shirt overlays and vest under-coat; it does not suppress the bare upper/lower.', '  The continuous cloak supplies the outer drape, collar and inner vest/tunic; reference upper has no arms.', '  Non-stuff materials keep Kd; glow_* is unlit in the real Api 82 ObjLoader.', '  Child selects Thin with identity BodyScales, followed by People.SizeFor uniform life-stage sizing. Hat and head share headWide.', '', 'Documented fit decisions:', '  A strict ellipse at the specified native half-bounds clips stock chamfered torso corners.', '  The strap uses a p=4 subtly squared ellipse at nominal 0.19 x 0.132 and a 0.007/0.004 top flare; native Place is unchanged.', '  Exact fit numbers are on triangulated surfaces, using vertex/triangle and all edge/edge minima, plus triangle intersection tests.', '  The requested strict area 1e-5 gate passes; actual Api 82 ObjLoader skips cross squared <1e-12 (area <5e-7).', '  Fat_south texture is entirely transparent; Fat geometry was independently fitted from its actual upper and duster.', '', 'Exact primary file list:']
 lines += [str(p.relative_to(ROOT)) for p in models+scripts]
 lines+=['','Every rendered PNG:']+[str(p.relative_to(ROOT)) for p in pngs]
 (HERE/'batch6_report.txt').write_text('\n'.join(lines)+'\n')
 # Full inventory includes native smoke-build dependencies, logs, meshes and every PNG.
 allfiles=sorted(set([*models,*[p for p in HERE.rglob('*') if p.is_file()],*[p for p in OUT.rglob('*') if p.is_file()],HERE/'file_list.txt']))
 (HERE/'file_list.txt').write_text('\n'.join(str(p.relative_to(ROOT)) for p in allfiles)+'\n')
 print('\n'.join(lines[:30]));print('SHEETS',len(pngs),'PNG files; exact inventory ->',HERE/'file_list.txt')

if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--compose-only',action='store_true');ap.add_argument('--windbreaker-only',action='store_true');args=ap.parse_args()
 if not args.compose_only:
  blender='/home/txc_king/.local/bin/blender'
  subprocess.run([blender,'-b','-t','4','--python-exit-code','1','-P',str(HERE/'verify_batch6.py')],check=True,cwd=ROOT)
  env=dict(os.environ,DOTNET_CLI_TELEMETRY_OPTOUT='1',DOTNET_GENERATE_ASPNET_CERTIFICATE='false',DOTNET_CLI_HOME=str(HERE/'runtime/home'),NUGET_PACKAGES=str(HERE/'runtime/packages'))
  subprocess.run(['/home/txc_king/.dotnet/dotnet','run','--project',str(HERE/'runtime/Batch6Smoke.csproj'),'-c','Release','--',str(ROOT)],check=True,cwd=ROOT,env=env)
  subprocess.run([blender,'-b','-t','4','--python-exit-code','1','-P',str(HERE/'render_batch6.py')]+(['--','--windbreaker-only'] if args.windbreaker_only else []),check=True,cwd=ROOT)
 (compose_windbreaker() if args.windbreaker_only else compose());report()
