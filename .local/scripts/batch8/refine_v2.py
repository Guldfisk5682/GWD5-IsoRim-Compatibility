"""Reproducible v2 source refinement, with Batch8-only rollback snapshot."""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
import json,zipfile,hashlib
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
sys.path.insert(0,str(HERE))
from common import ASSETS,PREFIX,MODELS,OUT,read_obj

def fingerprint(path):
 v,f,_,_=read_obj(path)
 return hashlib.sha256(json.dumps(sorted(tuple(sorted(v[i] for i in face)) for face in f),separators=(',',':')).encode()).hexdigest()

archive=HERE/'v1_before_v2.zip';baseline=HERE/'v1_baseline.json'
if not archive.exists():
 assets=[MODELS/(PREFIX+k+'.obj') for k,_,_,_ in ASSETS]+[MODELS/'bldg_gwd5_batch8.mtl']
 sources=[p for p in HERE.iterdir() if p.is_file() and p.suffix in ['.py','.xml','.json','.txt'] and p.name!='refine_v2.py']
 sources.extend([HERE/'runtime/Program.cs',HERE/'runtime/Batch8Smoke.csproj'])
 renders=list(OUT.glob('*.png'))
 with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
  for p in assets+sources+renders:z.write(p,str(p.relative_to(ROOT)))
 baseline.write_text(json.dumps({'archive':str(archive.relative_to(ROOT)),'assets':{k:{'sha256':hashlib.sha256((MODELS/(PREFIX+k+'.obj')).read_bytes()).hexdigest(),'geometry_fingerprint':fingerprint(MODELS/(PREFIX+k+'.obj'))} for k,_,_,_ in ASSETS}},indent=2))
 print('V1_SNAPSHOT',archive)
else:raise SystemExit('v1 snapshot exists; source edits were already applied. Do not reapply.')

p=HERE/'common.py';s=p.read_text();start=s.index('# Sprite hues:');end=s.index('\ndef read_obj',start)
s=s[:start]+'''# v2: all building materials are matte; no glow_/flame_/ember_ identifiers.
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
 'deck_silver':'#B8B6AE','deck_shade':'#A2A098','hex_pad':'#686B68',
 'coil_metal':'#9B9D97','coil_highlight':'#C2C2B9','rib_steel':'#8D8F8B',
 'receiver_gray':'#9A9C99'
}.items()}
''' +s[end:];p.write_text(s)

p=HERE/'build_batch8.py';s=p.read_text()
for a,b in {'glow_cyan':'telemetry_blue','glow_ice':'pale_ice','glow_yellow':'etch_yellow','glow_amber':'plasma_amber','glow_red':'indicator_red','glow_green':'indicator_green'}.items():s=s.replace("'"+a+"'","'"+b+"'")
# BandNode has slate blue, not emissive ice-white, telemetry and muted collars.
s=s.replace("(.09,.021,.09),'pale_ice'", "(.09,.021,.09),'telemetry_blue'")
s=s.replace(".052,.105,'etch_yellow'", ".052,.105,'neutral_indicator'")
# No invented cyan accent on the communications transceiver.
s=s.replace("(.08,.02,.30),'telemetry_blue'", "(.08,.02,.30),'armor_shade'")
s=s.replace("(.15,.018,.021),'pale_ice'", "(.15,.018,.021),'neutral_indicator'")
# Preserve every existing deck/support/pylon vertex; replace only their materials.
start=s.index('def recharger():');end=s.index('\ndef enhancer(',start);r=s[start:end]
r=r.replace("(10.94,9.94,.22),'dark'", "(10.94,9.94,.22),'deck_shade'").replace("(10.55,9.54,.05),'steel'", "(10.55,9.54,.05),'deck_silver'").replace("(8.80,.73,.04),'steel'", "(8.80,.73,.04),'deck_silver'")
r=r.replace("2.05,.03,'dark'", "2.05,.03,'deck_shade'").replace("1.87,1.69,.018,'pale_ice'", "1.87,1.69,.018,'coil_metal'").replace("1.64,.028,'steel'", "1.64,.028,'coil_metal'").replace(".74,.018,'dark'", ".74,.018,'deck_shade'").replace(".62,.49,.012,'telemetry_blue'", ".62,.49,.012,'coil_metal'")
r=r.replace(".30,.78,'dark'", ".30,.78,'steel'").replace("(.025,.25,.26),'telemetry_blue'", "(.025,.25,.26),'deck_shade'")
r=r.replace(".64,.026,'dark'", ".64,.026,'hex_pad'").replace(".51,.44,.016,'olive_shade'", ".51,.44,.016,'hex_pad'").replace(".40,.014,'steel'", ".40,.014,'hex_pad'")
r=r.replace("(.10,.43,.014),'pale_ice'", "(.10,.43,.014),'deck_shade'").replace("(.78,.22,.10),'armor_shade'", "(.78,.22,.10),'coil_highlight'").replace("(.94,.06,.016),'bronze_dark'", "(.94,.06,.016),'deck_shade'").replace("(.56,.10,.01),'etch_yellow'", "(.56,.10,.01),'deck_shade'")
r=r.replace(' return m', " # Small subdued red latch on the SOUTH control hatch, from the reference.\n m.slab((0,-3.88,.279),(1.05,.62,.06),'coil_metal',.015)\n m.box((0,-3.90,.316),(.40,.09,.025),'indicator_red')\n return m")
s=s[:start]+r+s[end:]
# A single recessed non-emissive amber orb, no second red cone.
s=s.replace("m.cylinder((0,0,1.06),.73,.87,'dark'", "m.cylinder((0,0,1.06),.73,.87,'steel'")
s=s.replace("m.ring((0,0,1.54),.56,.40,.12,'steel',16);m.cylinder((0,0,1.54),.35,.34,'plasma_amber',12,r2=.19)", "m.ring((0,0,1.54),.56,.40,.12,'rib_steel',16)\n  orb=[[(r*math.cos(i*math.tau/12),r*math.sin(i*math.tau/12),z) for i in range(12)] for r,z in [(.12,1.42),(.29,1.48),(.31,1.56),(.25,1.64),(.12,1.69)]]\n  start=len(m.f);m.loft(orb,'plasma_amber');m.m[-1]='plasma_highlight'")
s=s.replace("  m.cylinder((0,0,1.80),.17,.19,'indicator_red',8,r2=.05)\n",'')
s=s.replace("(0,0,1.619),(.27,2.10,.035),'pale_ice'", "(0,0,1.57),(.27,2.10,.035),'pale_ice'").replace("(.08,.33,.56),'telemetry_blue'", "(.08,.33,.56),'olive_light'")
# Neutral receiver housing, clean matte aircraft rails and container seams.
s=s.replace("(.88,.82,.34),'steel'", "(.88,.82,.34),'receiver_gray'").replace("(.48,.16,.15),'steel'", "(.48,.16,.15),'receiver_gray'")
s=s.replace("(.11,.27,.035),'pale_ice'", "(.11,.27,.035),'rib_steel'").replace("(.62,.018,.033),'pale_ice'", "(.62,.018,.033),'telemetry_blue'").replace("(.60,.02,.045),'telemetry_blue'", "(.60,.02,.045),'steel'")
# Pale monolith housings; edge pieces become matte armor, not extra light bars.
s=s.replace("(.57,3.85,1.50),'dark'", "(.57,3.85,1.50),'armor_shade'")
s=s.replace("signal={'radio':'pale_ice','suppression':'etch_yellow','berserk':'indicator_red'}[kind]", "signal='olive_shade'")
start=s.index(" if kind=='radio':");end=s.index(" elif kind=='suppression':",start)
s=s[:start]+''' if kind=='radio':
  # A closed shallow concave bowl, replacing the raised cyan dome.
  start=len(m.f)
  bowl=[[(r*math.cos(i*math.tau/16),.45+r*math.sin(i*math.tau/16),z) for i in range(16)] for r,z in [(.84,2.54),(.94,2.63),(.94,2.78),(.76,2.78),(.64,2.65),(.30,2.61)]]
  m.loft(bowl,'olive_light')
  for i in range(16):m.m[start+1+3*16+i]='olive_shade'
  m.m[-1]='olive_shade'
  for x in [-.95,.95]:m.box((x,-.15,2.57),(.13,.79,.16),'olive_shade')
''' +s[end:]
s=s.replace("(.22,.022,.15),'etch_yellow'", "(.22,.022,.15),'olive_shade'").replace("(.18,.035,.51),'plasma_amber'", "(.18,.035,.51),'slit_red'").replace("(.76,.028,.10),'indicator_red'", "(.76,.028,.10),'olive_shade'")
# Archotech retains its distinct muted olive/gold rather than turning white.
s=s.replace("start=len(m.f);m.loft(rings,'olive')", "start=len(m.f);m.loft(rings,'archo_olive')")
s=s.replace("'version':", "'version':")
s=s.replace("manifest['surface_heights']=SURFACES;manifest['bindings']=BINDINGS", "manifest['version']=2;manifest['surface_heights']=SURFACES;manifest['bindings']=BINDINGS\n manifest['palette_direction']='Matte vanilla pale warm grey-white; muted sprite-faithful accents; no emissive building materials.'")
s=s.replace("comment='GWD5 Batch 8 original hard-surface facilities. Sprite-faithful olive, bronze and signal palettes.'", "comment='GWD5 Batch 8 v2: matte vanilla pale warm grey-white. Muted sprite-faithful accents; no emissive building materials.'")
p.write_text(s)

p=HERE/'capsule_recipe.py';s=p.read_text()
s=s.replace('def shell(y,depth,outer,inner,mat):', 'def shell(y,depth,outer,inner,mat,lined=False):')
s=s.replace("   m.profile(points,depth,(0,0,0),mat,R@Matrix.Translation(Vector((0,y,0))))", "   start=len(m.f);m.profile(points,depth,(0,0,0),mat,R@Matrix.Translation(Vector((0,y,0))))\n   if lined:\n    for i in range(6,11):m.m[start+2+i]='lining'")
s=s.replace("(1.71,1.69),'dark')", "(1.71,1.69),'armor_shade',True)")
s=s.replace("(.42,.48,.43),'dark'", "(.42,.48,.43),'armor_shade'")
s=s.replace("for y in [-1.85,1.85]:m.profile(section,.14,(0,y,0),'dark')", "for y in [-1.85,1.85]:\n   start=len(m.f);m.profile(section,.14,(0,y,0),'armor_shade');m.m[start+(1 if y<0 else 0)]='lining'")
s=s.replace("'glow_cyan'", "'steel'").replace("'glow_yellow'", "'emblem_gold'")
p.write_text(s)

# Retain the native check count while requiring every used building material to be matte.
p=HERE/'runtime/Program.cs';s=p.read_text().replace('Check(m.material.Distinct().Where(i=>m.materials[i].name.StartsWith("glow_")).All(i=>m.materials[i].glow),"native emissive material flags "+file);','Check(m.material.Distinct().All(i=>!m.materials[i].glow),"native v2 all used building materials matte "+file);');p.write_text(s)
print('V2_SOURCE_REFINEMENT_APPLIED')
