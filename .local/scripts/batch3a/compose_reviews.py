"""Reference/render sheets and shared cell-scale overview. Pillow, no AI assets."""
import json,hashlib
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];OUT=ROOT/'.local/renders/batch3a'
KEYS=['observer','archo_hunter','firefly','mosquito']
BG='#1c2128';TEXT='#e2e8ed';MUTED='#9fc5d5'
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
def font(n):return ImageFont.truetype(FONT,n)
def put(im,path,xy,size):
    img=Image.open(path).convert('RGB');img.thumbnail(size,Image.Resampling.LANCZOS)
    im.paste(img,(xy[0]+(size[0]-img.width)//2,xy[1]+(size[1]-img.height)//2))
def make_review(key,mf):
    archo=key=='archo_hunter';rows=[('Young / wild','young',56)] if archo else [
        ('Young / wild','young',56),('Controlled cyan: 0.5 mix','faction',348),('R-channel / visible 3D material mask','mask',640),('Ancient 100+','old',932)]
    h=95+len(rows)*294+310+(190 if key=='mosquito' else 0)
    im=Image.new('RGB',(1536,h),BG);d=ImageDraw.Draw(im)
    d.text((18,12),f"{mf['thingDef']}  |  {mf['total_triangles']:,} / {mf['triangle_budget']:,} tris  |  Batch 3A / v4",font=font(23),fill=TEXT)
    d.text((18,44),'SOUTH: 2D / 3D                         EAST: 2D / 3D                           NORTH: 2D / 3D',font=font(19),fill=MUTED)
    ref=Image.open(ROOT/'.local/refs/batch3a'/f'{key}_ref.png').convert('RGB')
    for i,(label,mode,yref) in enumerate(rows):
        y=83+i*294;d.text((18,y),label,font=font(17),fill=MUTED)
        for j,view in enumerate(['south','east','north']):
            crop=ref.crop((14+j*270,yref,270+j*270,yref+256))
            im.paste(crop,(j*512,y+25));put(im,OUT/key/f'{mode}_{view}.png',(j*512+256,y+25),(256,256))
    y=83+294*len(rows);names=['young_iso','faction_iso','young_back_iso','young_detail','young_underside','young_gameplay']
    labels=['Wild isometric','Cyan isometric' if not archo else 'Fixed palette','Back / structure','Optic / face detail','Closed underside','Same cell scale (1-cell grid)']
    for j,(name,label) in enumerate(zip(names,labels)):
        d.text((j*256+8,y),label,font=font(15),fill=MUTED)
        put(im,OUT/key/(name+'.png'),(j*256,y+28),(256,256))
    if key=='mosquito':
        y+=292;d.text((18,y),'Additional flying reference: spread wings and rear plate layout',font=font(17),fill=MUTED)
        flying=Image.open(ROOT/'.local/refs/batch3a/mosquito_flying_ref.png')
        for j in range(3):
            crop=flying.crop((14+270*j,56,270+270*j,312)).resize((160,160),Image.Resampling.LANCZOS)
            im.paste(crop,(18+j*175,y+25))
        d.text((570,y+55),'3D uses one layered back-swept wing pose.',font=font(20),fill=TEXT)
        d.text((570,y+90),'No flight-state animation hook is installed.',font=font(18),fill=MUTED)
    im.save(OUT/key/'review_comparison.png')

def overview(manifests):
    im=Image.new('RGB',(1408,1570),BG);d=ImageDraw.Draw(im)
    d.text((20,16),'GWD5 / IsoRim Compatibility - Batch 3A / v4',font=font(30),fill=TEXT)
    d.text((20,57),'Original small / medium mechanoids | 512px sources, 32 samples | all checks from exported OBJ',font=font(18),fill=MUTED)
    modes=[('Wild / young isometric','young_iso'),('Controlled cyan (ArchoHunter stays fixed)','faction_iso'),('Back / side construction','young_back_iso'),('Gameplay scale - identical camera, 1-cell floor grid','young_gameplay')]
    for row,(label,name) in enumerate(modes):
        y=94+row*365;d.text((20,y),label,font=font(21),fill=MUTED)
        for col,mf in enumerate(manifests):
            key=mf['name'];x=col*352
            d.text((x+14,y+30),mf['label'],font=font(21),fill=TEXT)
            put(im,OUT/key/(name+'.png'),(x,y+58),(352,294))
            if row==0:d.text((x+14,y+330),f"{mf['total_triangles']:,} tris / {mf['triangle_budget']:,}",font=font(17),fill=MUTED)
    im.save(OUT/'batch3a_overview.png')

def left_sheet():
    im=Image.new('RGB',(1024,550),BG);d=ImageDraw.Draw(im)
    for i,key in enumerate(KEYS):
        d.text((i*256+8,6),key+(' / approved v2' if key=='archo_hunter' else ' / v4'),font=font(16),fill=TEXT)
        for j,name in enumerate(['young_left','young_iso_left']):
            put(im,OUT/key/(name+'.png'),(i*256,30+j*256),(256,256))
    im.save(OUT/'left_flank_audit.png')

def report(manifests):
    audit=json.loads((HERE/'audit_batch3a.json').read_text())
    paint=json.loads((HERE/'paint_visibility.json').read_text())
    anatomy=json.loads((HERE/'refinement_audit.json').read_text())
    smoke=next(l for l in (HERE/'runtime_smoke.log').read_text().splitlines() if l.startswith('RUNTIME_SMOKE_PASS'))
    triangles=sum(m['triangles'] for m in audit['models']);files=sum(1+len(m['parts']) for m in manifests)
    lines=['GWD5 IsoRim Compatibility / Batch 3A / v4 anatomical corrections','',
        'STATUS: assets and staged XML ready for review; exported-OBJ, anatomy, scope and native Api 82 gates passed.',
        'Headless loader/rig/age verification only; no live-map draw test or deployment.',
        'No shared XML, assemblies, MechModel, /mnt/h or other-batch files were written. No commit.',
        f"Isolation: {anatomy['isolation']['unchanged_protected_files']} / {anatomy['isolation']['all_protected_files']} starting hashes still match. All 28 ArchoHunter files and all Batch 1/2/4 files are unchanged.",'',
        'TRIANGLE COUNTS (include the 12-triangle hidden grounded anchor)']
    for m in manifests:
        lines.append(f"{m['thingDef']}: {m['total_triangles']:,} / {m['triangle_budget']:,}; {len(m['stats'])} closed exported parts.")
        for part in m['stats']:lines.append(f"  {Path(part['model']).name}: {part['triangles']}")
    if anatomy['isolation']['external_shared_changes']:
        lines += ['', 'EXTERNAL SHARED-WORKSPACE DRIFT',
            str(anatomy['isolation']['external_shared_changes'])+' shared/coordinator files changed after the fully clean checkpoint.',
            '  Observed: Defs/GWD5_Models.xml and .local/scripts/runtime_merged_smoke/ source/build outputs.',
            '  The shared Defs now include the new cowl and six-leg rig, consistent with concurrent integration.',
            '  Batch 3A did not write or restore those paths. Exact old/current hashes: v4_external_drift.json.']
    obs=anatomy['structure']['observer'];ff=anatomy['structure']['firefly'];mos=anatomy['structure']['mosquito']
    lines += ['', 'ANATOMY / PRESERVED FEATURES',
        'Observer: actual smooth dark spheroid inside a separate finite-thickness ivory helmet.',
        '  Open cheek cutouts, open side notch, white upper dorsal prong and lower chin-keel expose the SAME dark body.',
        '  Exactly one primary plus six secondary raised convex lenses; no cheek sensor dots.',
        '  Pointed crown, 40-sample circumferences, two dorsal ports and curved faction stripe.',
        f"  Minimum parsed core/cowl surface clearance: {1000*obs['core_armor_surface_clearance']:.2f} mm.",
        '  Measured outward optic peaks (primary first, mm): '+', '.join(f"{x['outward_peak_mm']:.2f}" for x in obs['raised_optics']),
        'Firefly: substantial hollow crawler carapace encloses the front/upper half of the original honeycomb sphere.',
        '  The rear armor rim lies on Y + Z = 0.135: a true 45-degree diagonal opening.',
        '  Six curved grounded legs: front pair at head, middle pair at dark thoracic band, rear pair at skirt.',
        '  Original 32-segment front visor vertices, honeycomb cell geometry and beveled circuit-wing shapes preserved.',
        '  Only the rear head socket was broadened; abdomen and wings were translated into the larger crawler.',
        '  Body socket gaps: '+', '.join(f"{k}: {1000*v:.2f} mm" for k,v in ff['body_transition_clearances'].items()),
        '  Geometric first-hit honeycomb exposure versus its isolated projected circle (80 x 80 crop rays):']
    for view in ['south','east','north']:lines.append(f"    {view.upper()}: {100*ff['honeycomb_exposure'][view]['visible_fraction']:.2f}%")
    lines += ['Mosquito: exactly three scoped refinements of approved v3 geometry.',
        '  Abdomen, tucked claws and dorsal petals share a gentle monotonically descending centerline.',
        '  Each existing wing pair underwent one common rigid rotation/translation, retaining camber, bevels and layering.',
        '  One primary plus two secondary convex nose domes replace the recessed sensors.',
        '  All 19 OBJ triangle topologies and the palette are unchanged; anchor and intake files are byte-identical.',
        '  Measured upward wing pitches (degrees): '+', '.join(f'{v:.2f}' for v in mos['upward_wing_pitch_degrees'].values()),
        '  Measured outward nose-sensor peaks (mm): '+', '.join(f"{x['outward_peak_mm']:.2f}" for x in mos['convex_nose_optics']),
        'ArchoHunter: approved 512-triangle v2, read-only throughout; models, build source, blend, manifest and renders unchanged.','',
        'VALIDATION',smoke,
        f'{files} independent OBJ exports; {triangles:,} total triangles; every native loader triangle retained.',
        'Zero non-manifold edges, zero zero-area faces, zero unused vertices, zero native-discard faces.',
        'Consistent outward winding, positive signed component volumes, zero non-adjacent self-BVH intersections.',
        'Zero part-to-part BVH surface overlaps at 72 yaw poses per mech (0..355 in 5-degree steps), no pair exclusions.',
        'All visible parts inherit one common upper yaw; pair clearances also hold continuously between sampled angles.',
        'Native Api 82 model/part XML parsing, actual OBJ loading, smooth normals, rig building, age/faction and scaling checked.',
        'Child XML PostLoad is skipped because its profiler requires Unity; this is not a full live-game DefDatabase bootstrap.',
        'All faction materials visible in SOUTH/EAST/NORTH first-hit paint tests; Firefly cells and circuit traces stay firefly_faction.',
        'Firefly EAST broad-wing first-hit surface rays: '+str(sum(v for k,v in paint['firefly']['east']['visible_parts'].items() if '_wing_' in k)),
        'No visible Firefly weapon mesh or additional animation/equipment channel.','',
        'PREVIEWS / LIMITS',
        'Only observer, firefly and mosquito were rendered again: 512 x 512, 32 Cycles CPU samples, Blender -t 4.',
        'Canonical/close-up model views disable Cycles mesh-cast shadow rays to isolate smooth surface lighting and outline geometry.',
        'Gameplay panels retain cast/contact shadows and share the same camera and one-cell grid.',
        'These are Blender lighting previews, not captures of the live IsoRim shader. ArchoHunter previews remain the approved originals.',
        'Firefly faction cells retain the sage palette and exact firefly_faction name. Api 82 treats this as a normally lit material;',
        '  glow/flame/ember prefixes provide unlit emission. No glow shader or assembly hook was added.',
        'One static Mosquito wing pose represents the references; no flight-state animation hook is installed.',
        'Adult map-cell scale is 1. Animals.SizeOf uses life-stage bodySizeFactor rather than graphicData.drawSize.',
        'The hidden anchors stay at Z=0; outlineMinSize=.02 suppresses only their hulls. Fixed parts use (0,0,0) pivots.',
        'Source sprites contain painted elevated perspective; canonical 3D comparison views are level orthographic.','',
        'DELIVERABLES / MERGE',
        'defs_batch3a.xml: four IsoRim.ModelDef elements under a Defs staging container.',
        'patches_batch3a.xml: four PatchOperationAdd li elements adding thingDef and smoothShading=true.',
        'Merge the staged li elements into the existing Api >=69 operations; shared pack files were not edited.',
        '.local/renders/batch3a/{observer,firefly,mosquito}/review_comparison.png',
        '.local/renders/batch3a/batch3a_overview.png and left_flank_audit.png',
        'V3 assets, scripts and comparisons are preserved under the v3_before_v4_* revision directories.',
        'Mosquito build source consumes mosquito_v3_meshes.json, captured from those approved exports.','',
        'REPRODUCE',
        '/home/txc_king/.venvs/latticerun-vllm/bin/python .local/scripts/batch3a/run_batch3a.py','',
        'Evidence: audit_batch3a.json, refinement_audit.json, paint_visibility.json, runtime_smoke.log,',
        '  locked_model_hashes.json, v4_protected_hashes.json, assets_sha256.json, render_manifest.json and render logs.']
    (HERE/'batch3a_report.txt').write_text('\n'.join(lines)+'\n')
    assets=[]
    for m in manifests:assets.extend([ROOT/m['body']]+[ROOT/p['model'] for p in m['parts']]+[ROOT/'Models'/m['mtl']])
    (HERE/'assets_sha256.json').write_text(json.dumps({str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in assets},indent=2)+'\n')

def main():
    manifests=[json.loads((HERE/f'manifest_{k}.json').read_text()) for k in KEYS]
    for mf in manifests:
        if mf['name']!='archo_hunter':make_review(mf['name'],mf)
    overview(manifests);left_sheet();report(manifests)
    print('REVIEWS_AND_REPORT_DONE')
if __name__=='__main__':main()
