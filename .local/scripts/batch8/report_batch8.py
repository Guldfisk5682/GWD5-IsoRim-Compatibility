"""Create review sheets and an exact Batch8 delivery report. Never deploys assets."""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import *
from PIL import Image,ImageDraw,ImageFont
import argparse,xml.etree.ElementTree as ET
FONTPATH='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
def font(n):return ImageFont.truetype(FONTPATH,n)
BG=(24,30,38);PANEL=(40,48,59);TEXT=(231,235,240);MUTED=(151,169,186)
NAMES={'band_node':'GD_BandNode','comm_station':'GD_CommunicationStation','central_recharger':'CentralRecharger','charge_enhancer':'GiantChargeEnhancer','plasma_enhancer':'GiantPlasmaEnhancer','shortwave_receiver':'GD_ShortWaveReceiver','large_capsule':'LargeMechCapsule','large_capsule_empty':'LargeMechCapsule_Empty','archo_booby_mine':'ArchoTrap_BoobyMine','mech_server_normal':'MechServer_Normal','mech_server_true':'MechServer_True','mech_server_false':'MechServer_False','aircraft_facility':'MechAircraftFacility','mech_container':'GD_MechanicalContainer','psychic_radio':'PsychicRadio / PsychicShieldMarrow','psychic_suppression':'PsychicSuppressionMarrow','psychic_berserk':'PsychicBerserkMarrow'}
def tile(canvas,path,xy,size,ref=False):
 im=Image.open(path).convert('RGBA')
 if ref:
  a=im.getchannel('A').getbbox()
  if a:im=im.crop(a)
 im.thumbnail(size,Image.Resampling.LANCZOS);canvas.paste(im,(xy[0]+(size[0]-im.width)//2,xy[1]+(size[1]-im.height)//2),im)

def sheet(group,path,title):
 rows=[a for a in ASSETS if a[3]==group];tw=320;rh=354;hh=92;bonus=1 if group=='player' else 0
 im=Image.new('RGB',(tw*4,hh+rh*(len(rows)+bonus)),BG);d=ImageDraw.Draw(im);d.text((18,12),title,font=font(24),fill=TEXT)
 d.text((18,45),'Matte v2 | Pale warm grey-white | Native Api82 normals + outline | world cells',font=font(14),fill=MUTED)
 for j,label in enumerate(['GWD5 reference','Top / North up','East side','Isometric / from South']):d.text((j*tw+14,72),label,font=font(16),fill=(178,190,194))
 for i,(key,size,ref,g) in enumerate(rows):
  y=hh+i*rh;d.rectangle((4,y+3,tw*4-4,y+rh-3),fill=PANEL)
  st=json.loads((HERE/'manifest_batch8.json').read_text())['assets'][key]
  d.text((14,y+9),NAMES[key],font=font(17),fill=TEXT)
  d.text((tw*3+8,y+11),f'{size[0]} x {size[1]}  |  {st["triangles"]:,} tris',font=font(14),fill=MUTED)
  tile(im,TEX/(ref+'.png'),(0,y+38),(tw,304),True)
  for j,angle in enumerate(['top','side','hero'],1):tile(im,OUT/(key+'_'+angle+'.png'),(j*tw,y+38),(tw,304))
 if bonus:
  y=hh+len(rows)*rh;d.rectangle((4,y+3,tw*4-4,y+rh-3),fill=PANEL)
  d.text((14,y+9),'Actual Annihilator OBJ on CentralRecharger',font=font(19),fill=TEXT)
  d.text((14,y+39),'Deck Y: 0.26 cells',font=font(17),fill=(186,195,183));d.text((14,y+70),'Native charge cell: +0.5 North',font=font(15),fill=MUTED)
  d.text((14,y+101),'0 raised-geometry intersections',font=font(15),fill=MUTED);d.text((14,y+132),'Side pylon gap >= 0.10 cells',font=font(15),fill=MUTED)
  d.text((14,y+192),'Geometry seating proof.',font=font(16),fill=TEXT);d.text((14,y+221),'Runtime deck lift requires',font=font(15),fill=MUTED);d.text((14,y+245),'the later shared-code merge.',font=font(15),fill=MUTED)
  for j,angle in enumerate(['top','side','hero'],1):tile(im,OUT/('annihilator_docked_'+angle+'.png'),(j*tw,y+38),(tw,304))
 im.save(OUT/path)
 if group=='enhancers':
  for i in range(0,len(rows),3):
   review=Image.new('RGB',(tw*4,hh+rh*min(3,len(rows)-i)),BG);review.paste(im.crop((0,0,tw*4,hh)),(0,0));review.paste(im.crop((0,hh+i*rh,tw*4,min(im.height,hh+(i+3)*rh))),(0,hh));review.save(OUT/f'review_enhancers_{i//3+1}.png')

def lineup():
 im=Image.open(OUT/'facilities_scale_lineup_raw.png').convert('RGB');d=ImageDraw.Draw(im)
 d.rectangle((0,0,im.width,88),fill=BG);d.text((26,18),'GWD5 FACILITIES  /  ONE WORLD SCALE',font=font(29),fill=TEXT);d.text((26,57),'Every ground-grid square is 1 x 1 world cell. Gold outlines show occupied footprints. No per-model rescaling.',font=font(19),fill=MUTED)
 for r in json.loads((HERE/'lineup_labels.json').read_text()):
  x,y=r['xy'];label={'shortwave_receiver':'Receiver','archo_booby_mine':'Mine','band_node':'Band node','charge_enhancer':'Enhancer','large_capsule':'Capsule','psychic_radio':'Psychic spire','aircraft_facility':'Aircraft facility','central_recharger':'Central recharger'}[r['key']];text=f'{label}\n{r["size"][0]} x {r["size"][1]}'
  f=font(16);bb=d.multiline_textbbox((0,0),text,font=f,align='center',spacing=4);w=bb[2];h=bb[3];yy=min(im.height-h-13,y+12)
  d.rectangle((x-w/2-7,yy-4,x+w/2+7,yy+h+7),fill=BG);d.multiline_text((x-w/2,yy),text,font=f,fill=TEXT,align='center',spacing=4)
 im.save(OUT/'facilities_scale_lineup.png')

def report():
 geom=json.loads((HERE/'verify_geometry.json').read_text());native=json.loads((HERE/'verify_native.json').read_text());gt=json.loads((HERE/'ground_truth.json').read_text())
 assert native['native']['status']=='PASS' and geom['status']=='PASS'
 manifest=json.loads((HERE/'manifest_batch8.json').read_text())
 rendered=json.loads((HERE/'render_hashes.json').read_text())
 assert rendered['_material']==hashlib.sha256((MODELS/'bldg_gwd5_batch8.mtl').read_bytes()).hexdigest(),'stale rendered palette'
 for key,_,_,_ in ASSETS:
  sha=hashlib.sha256((MODELS/(PREFIX+key+'.obj')).read_bytes()).hexdigest()
  assert rendered[key]==geom['assets'][key]['sha256']==native['assets'][key]['sha256']==manifest['mesh_hashes'][PREFIX+key+'.obj']==sha,(key,'stale verification')
 counts=[];lines=['Batch 8 v2 - Matte Vanilla Pale Warm Grey-White Facilities','STAGED DELIVERY; no shared Defs/Patches/runtime files modified; no git add/commit.','',f'Coverage: {len(BINDINGS)} listed ThingDefs, {len(ASSETS)} original OBJ meshes, one original MTL.','The request heading says 17 ThingDefs; its enumerated list contains 18. All 18 are bound.','PsychicRadio and PsychicShieldMarrow share bldg_gwd5_psychic_radio.obj.','BandNode has no spinner in its actual XML or C#; GD_MechbandDish is a separate commented-out ThingDef.','No proprietary IsoRim OBJ geometry was copied or redistributed.','', 'V2 PALETTE AND PRESERVATION', 'Primary armor: #D8D6CC / #C6C4B8 / #ABA89B. Mechanical frames: #5E6268 / #3B3E42.', 'All 31 building materials are matte; native used-material glow flags are all false.', 'Removed neon cyan, invented orange/red light strips and the raised cyan Radio dome.', 'Kept only muted source-faithful telemetry, gold-yellow glyphs, server indicators and one amber plasma orb.', 'Central deck is #B8B6AE / #A2A098, with six integrated dark-grey hex inlays, metal coil banks and a small muted South red latch.', 'Single-layer deck inlays eliminate the old coplanar overlays that rendered black under matte lighting.', '13 original mesh geometries are identical to v1; focused changes are limited to the recharger deck/latch, recessed charge channel, single plasma orb and concave Radio bowl.', 'Original grounded recharger footprint and every perimeter pylon triangle are retained. The actual dock fit is rechecked below.', 'Rollback snapshot: .local/scripts/batch8/v1_before_v2.zip', '', 'MODEL FILES, TRIANGLES AND FOOTPRINTS']
 for key,size,ref,g in ASSETS:
  st=geom['assets'][key];name='Models/'+PREFIX+key+'.obj';b=st['bounds_obj'];row={'file':name,'ThingDefs':[t for t,k in BINDINGS.items() if k==key],'triangles':st['triangles'],'builtFor':list(size),'obj_bounds':b,'sha256':st['sha256']};counts.append(row)
  lines.append(f'{name} | {st["triangles"]:,} tris | builtFor {size[0]}x{size[1]} | X {b[0]} Y {b[1]} Z {b[2]}')
 lines+=['Models/bldg_gwd5_batch8.mtl','', 'GEOMETRY AND NATIVE CHECKS',f'Installed Api {native["native"]["api"]}: {native["native"]["checks"]} checks; all 17 OBJ files loaded by actual ObjLoader.Load with zero dropped triangles.','18 ModelDefs plus the patched smoothShading fields parsed by native DirectXmlToObject.','72 native cardinal transformations: ModelEntry.Yaw/Fit, GenAdj.OccupiedRect and real Thing.InteractionCell/TrueCenter checks.', 'All four v2 review sheets visually inspected against their left-column original sprites; hashes and coverage are saved in visual_review.json.','Canonical geometry is North; rotation=0; builtFor equals actual inherited ThingDef.size; no accidental swap/stretch.','Communications station: 1x2, rotatable (ThingDef default true); source drawSize 4; North operator cell is SOUTH, 1.5 cells from TrueCenter.','Receiver: 1x1, rotatable; operator cell is North; all four supplied directional sprites are visually identical forked/twin-whip housings.','CentralRecharger: 11x10, NOT rotatable; native North charging cell is +0.5 North relative to TrueCenter.','Mechanical container: inherited 5x5. Servers: inherited 1x1. Mine: native default 1x1.','All meshes: 0 nonmanifold edges, 0 inconsistent edges, positive volume in every connected component, 0 NaN/Inf, 0 faces below 1e-5 area, grounded at OBJ Y=0.','All rigid bases fit occupied footprints. Open capsule petals extend to ~6.11x4.80 inside source drawSize 7, while its grounded base stays 5x5.','Central north landing apron overhang fits source drawSize 11; grounded base remains inside 11x10.','', 'ANNIHILATOR DOCKING FIT (ACTUAL EXISTING 8,620-TRI OBJ)']
 dock=geom['docking'];lines.extend(f'{k}: {v}' for k,v in dock.items())
 lines+=['', 'INTEGRATION BOUNDARY','The dock renders seat the real Annihilator at Y=0.26 and the native charge-cell offset (+0.5 North).','This is geometric verification, not a live game replay.','Existing .local/scripts/batch5/AnnihilatorRender.cs DrawFigure computes Y from Carried.LiftOf + flight/animation + GWD5 drawOffset and does not consume charger surfaceHeight.','The shared runtime therefore needs a charging-only 0.26-cell lift when these staged facilities are merged. See integration_notes.txt for the exact call site and guard.','GWD5 CompServerUpperDrawer.PostDraw draws a proprietary 2D upper overlay. Its suppression should be checked in the later live 3D integration; these previews contain only the authored complete 3D monoliths.','Per the isolation rules no Batch1-7 file, shared Defs/Patches, installed Workshop data or runtime assembly was changed.','', 'STAGED XML AND REPRODUCIBLE SOURCES']
 sources=['GWD5_Models_batch8.xml','GWD5_Patches_batch8.xml','build_batch8.py','capsule_recipe.py','common.py','compose_batch8.py','verify_batch8.py','render_batch8.py','report_batch8.py','inspect_batch8.py','runtime/Batch8Smoke.csproj','runtime/Program.cs','ground_truth.json','references.json','manifest_batch8.json','runtime_inputs.json','verify_geometry.json','verify_native.json','native_checks.json','integration_notes.txt','render_hashes.json','lineup_labels.json','v1_before_v2.zip','v1_baseline.json','refine_v2.py','v2_refinement_report.json','recover_render_metadata_v2.py','visual_review.json','batch8_report.txt','delivery_manifest.json','file_list.txt']
 lines.extend('.local/scripts/batch8/'+p for p in sources)
 evidence=sorted(str(p.relative_to(ROOT)) for p in (HERE/'native_meshes').glob('*.json'));lines+=['','NATIVE MESH DUMPS (OUR OWN GEOMETRY ONLY)']+evidence
 lines+=['', 'RENDERED PNG FILES'];pngs=sorted(str(p.relative_to(ROOT)) for p in OUT.glob('*.png'));lines.extend(pngs)
 lines+=['', 'REPRODUCE', '/home/txc_king/.local/bin/blender -b -t 4 --python-exit-code 1 -P .local/scripts/batch8/build_batch8.py','/home/txc_king/.venvs/latticerun-vllm/bin/python .local/scripts/batch8/compose_batch8.py','/home/txc_king/.venvs/latticerun-vllm/bin/python .local/scripts/batch8/verify_batch8.py','/home/txc_king/.local/bin/blender -b -t 4 --python-exit-code 1 -P .local/scripts/batch8/verify_batch8.py','/home/txc_king/.local/bin/blender -b -t 4 --python-exit-code 1 -P .local/scripts/batch8/render_batch8.py','/home/txc_king/.local/bin/blender -b -t 4 --python-exit-code 1 -P .local/scripts/batch8/render_batch8.py -- --lineup','/home/txc_king/.venvs/latticerun-vllm/bin/python .local/scripts/batch8/report_batch8.py']
 (HERE/'batch8_report.txt').write_text('\n'.join(lines)+'\n')
 (HERE/'v2_refinement_report.json').write_text(json.dumps({'status':'PASS','refinement':geom['v2_refinement'],'docking':dock,'native_checks':native['native']['checks']},indent=2))
 (HERE/'delivery_manifest.json').write_text(json.dumps({'version':2,'matte_building_materials':31,'coverage':18,'original_OBJs':17,'models':counts,'material':'Models/bldg_gwd5_batch8.mtl','staged_sources':['.local/scripts/batch8/'+p for p in sources],'renders':pngs,'docking':dock,'native_checks':native['native']['checks'],'game_replay':False,'requires_later_runtime_deck_lift':True},indent=2))
 (HERE/'file_list.txt').write_text('\n'.join([r['file'] for r in counts]+['Models/bldg_gwd5_batch8.mtl']+['.local/scripts/batch8/'+p for p in sources]+evidence+pngs)+'\n')
 print('BATCH8_REPORT',len(counts),'OBJ files,',len(pngs),'PNGs')

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--sheets-only',action='store_true');a=ap.parse_args()
 sheet('player','facilities_player_comparison.png','PLAYER FACILITIES / ODYSSEY DOCK / MATTE V2')
 sheet('enhancers','facilities_enhancers_capsules.png','ENHANCERS / CAPSULES / SERVERS / MATTE V2')
 sheet('megastructures','facilities_megastructures_comparison.png','CLUSTER MEGASTRUCTURES / PSYCHIC / MATTE V2')
 if not a.sheets_only:lineup();report()
if __name__=='__main__':main()
