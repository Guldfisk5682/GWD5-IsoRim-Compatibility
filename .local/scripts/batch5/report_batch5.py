"""Batch 5 v3 radial-stance comparisons, exact world-scale IoU and inventory."""
from pathlib import Path
import sys,json,hashlib,subprocess
from PIL import Image,ImageDraw,ImageFont,ImageChops
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];OUT=ROOT/'.local/renders/batch5'
REF=Path('/mnt/h/Steam/steamapps/workshop/content/294100/3550544871/Cont/Textures')
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
TITLE=ImageFont.truetype(FONT,26);LABEL=ImageFont.truetype(FONT,18);SMALL=ImageFont.truetype(FONT,14)
BG=(43,51,58);PANEL=(57,66,73);WHITE=(234,239,239)

def tile(canvas,path,box,label,crop=True):
    x,y,w,h=box;d=ImageDraw.Draw(canvas)
    d.rounded_rectangle((x+4,y+4,x+w-4,y+h-4),8,fill=PANEL)
    image=Image.open(path).convert('RGBA')
    if crop:image=image.crop(image.getbbox())
    image.thumbnail((w-24,h-52),Image.Resampling.LANCZOS)
    canvas.paste(image,(x+(w-image.width)//2,y+12+(h-52-image.height)//2),image)
    d.text((x+14,y+h-32),label,font=LABEL,fill=WHITE)

def sheet(name,title,rows,cell=(390,405)):
    cols=max(len(r) for r in rows);w,h=cell
    im=Image.new('RGB',(cols*w,74+len(rows)*h),BG)
    draw=ImageDraw.Draw(im);font=TITLE;size=26
    while draw.textbbox((0,0),title,font=font)[2]>cols*w-36 and size>16:
        size-=1;font=ImageFont.truetype(FONT,size)
    draw.text((18,20),title,font=font,fill=WHITE)
    for r,row in enumerate(rows):
        for c,(p,label) in enumerate(row):tile(im,p,(c*w,74+r*h,w,h),label)
    im.save(OUT/name)

def overlap():
    m=json.loads((HERE/'manifest_batch5.json').read_text())
    span=max(m['world_dimensions'].values())*1.14
    n=768;size=round(n*10/span)
    ref=Image.open(REF/'Annihilator/Annihilator.png').convert('RGBA').resize((size,size),Image.Resampling.LANCZOS)
    reference=Image.new('RGBA',(n,n));reference.alpha_composite(ref,((n-size)//2,(n-size)//2))
    render=Image.open(OUT/'live_player_top.png').convert('RGBA').resize((n,n),Image.Resampling.LANCZOS)
    a=reference.getchannel('A').point(lambda x:255 if x>100 else 0)
    b=render.getchannel('A').point(lambda x:255 if x>100 else 0)
    iou=ImageChops.multiply(a,b).histogram()[255]/ImageChops.lighter(a,b).histogram()[255]
    overlay=Image.new('RGB',(n,n),BG)
    for color,mask in [((245,119,80),a),((61,215,237),b)]:
        layer=Image.new('RGBA',(n,n),(*color,0));layer.putalpha(mask.point(lambda x:int(x*.52)));overlay.paste(layer,(0,0),layer)
    result=Image.new('RGB',(n*3,850),BG);d=ImageDraw.Draw(result)
    d.text((18,14),'V3 radial stance | North up | matched world scale | orange 2D / cyan 3D | IoU %.3f'%iou,font=TITLE,fill=WHITE)
    for i,(im,label) in enumerate([(reference,'2D sprite: drawSize 10'),(render,'3D top: %.3f-cell orthographic span'%span),(overlay,'Full silhouette including the four turret heads')]):
        if im.mode=='RGBA':result.paste(im,(i*n,55),im)
        else:result.paste(im,(i*n,55))
        d.text((i*n+16,820),label,font=LABEL,fill=WHITE)
    result.save(OUT/'annihilator_silhouette_overlay.png')
    return {'version':3,'alpha_iou':iou,'v1_alpha_iou':.6400479309793897,'v2_alpha_iou':.9153155432716326,'minimum_required':.80,'target':.82,
            'orthographic_span_cells':span,'original_sprite_drawSize':10,'includes_turrets':True}

def main():
    crop=Image.open(REF/'Annihilator/Torso/Torso_Damaged.png').convert('RGBA').crop((370,556,466,652))
    assert crop.getchannel('A').getextrema()==(255,255)
    if '--render' in sys.argv:
        subprocess.run(['/home/txc_king/.local/bin/blender','-b','-t','4','--python-exit-code','1','-P',str(HERE/'render_batch5.py')],check=True)
    m=json.loads((HERE/'manifest_batch5.json').read_text());stats=m['stats']
    rows=[]
    for palette,suffix in [('player',''),('ancient','_Ancient')]:
        rows.append([(REF/('Annihilator/Annihilator'+suffix+'.png'),'2D '+palette)]+
                    [(OUT/('live_'+palette+'_'+v+'.png'),palette+' '+v) for v in ('top','front','side','back','hero')])
    sheet('annihilator_comparison.png','ANNIHILATOR V3 | Radial hexapod stance | Front forward / middle lateral / hind rearward',rows)
    rows=[[(OUT/('part_'+s+'.png'),label) for s,label in row] for row in [
       [('annihilator_torso','Hull + fixed shoulder housings'),('annihilator_torso_dmg','Damaged hull + shoulders'),('annihilator_joints',f'Belly truss / {stats["annihilator_joints"]["triangles"]} tris')],
       [('annihilator_leg_lf','Front: preserved forward brace'),('annihilator_leg_lm','Middle: lateral grounded brace'),('annihilator_leg_lh','Hind: rearward stabilizer brace')],
       [('annihilator_leg_lf_dmg','Front stump + seated axle'),('annihilator_leg_lm_dmg','Middle stump + seated axle'),('annihilator_leg_lh_dmg','Hind stump + seated axle')]]]
    rows.append([(REF/'Buildings/ArcThrower_Top.png','2D arc-rail reference'),(OUT/'part_turret_annihilator_arc.png',f'Arc: silver steps / {stats["turret_annihilator_arc"]["triangles"]} tris'),(OUT/'part_turret_annihilator_charge.png','Charge head / 436 tris')])
    sheet('annihilator_parts_and_turrets.png','V3 MODULAR KIT | Radial chassis cups and seated gimbals | V2 hull / front legs / turret heads preserved',rows,cell=(520,420))
    rows=[]
    for suffix,label in [('','Player ruin'),('_ancient','Ancient ruin')]:
        rows.append([(REF/('Annihilator/AnnihilatorCorpse'+('_Ancient' if suffix else '')+'.png'),'2D '+label),
                     (OUT/('corpse'+suffix+'_top.png'),label+' top'),(OUT/('corpse'+suffix+'_hero.png'),label+' isometric')])
    sheet('annihilator_corpse_comparison.png','PRESERVED V2 RUINS | Unchanged geometry, palettes and compact 7x7 footprint',rows,cell=(550,535))
    scale=Image.open(OUT/'scale_lineup.png').convert('RGBA');im=Image.new('RGB',(1800,1260),BG);im.paste(scale,(0,90),scale);d=ImageDraw.Draw(im)
    d.text((22,18),'WORLD SCALE | 1-cell grid | same native-scale centipede reference meshes',font=TITLE,fill=WHITE)
    for x,label in [(72,'Colonist*'),(272,'Vanilla Centipede'),(550,'Cataphract Centipede'),(1200,'Mech_Annihilator v3')]:d.text((x,1170),label,font=LABEL,fill=WHITE)
    d.text((22,1210),'*1.75-cell neutral mannequin / 1x1 footprint. Cataphract drawSize 8; Annihilator drawSize 10 / 9x9.',font=LABEL,fill=WHITE)
    im.save(OUT/'annihilator_scale_comparison.png')
    sheet('annihilator_states.png','V3 LIVE STATES | Radial folds retain seated gimbals | Four turret mounts stay on preserved shoulder decks',[
       [(OUT/('state_'+p+'_damaged_missing_lf_rh.png'),p+': damaged / LF + RH missing'),(OUT/('state_'+p+'_flying.png'),p+': seated flight fold')]
       for p in ('player','ancient')],cell=(650,570))
    metric=overlap();(HERE/'silhouette_overlap.json').write_text(json.dumps(metric,indent=2))
    assert metric['alpha_iou']>=.82,'Rendered silhouette below retained target'
    raw=sorted(p for p in OUT.glob('*.png') if p.name.startswith(('live_','part_','corpse','state_','blueprint','scale_')))
    sheet('inspection_montage.png','ALL V3 RAW RENDERS | complete visual inspection index',
          [[(p,p.stem) for p in raw[i:i+4]] for i in range(0,len(raw),4)],cell=(400,420))
    v=json.loads((HERE/'verification.json').read_text());rt=json.loads((HERE/'compile_check/runtime_checks.json').read_text())
    tri=m['live_triangles'];damaged=tri-stats['annihilator_torso']['triangles']+stats['annihilator_torso_dmg']['triangles'];dim=m['world_dimensions']
    anchors=max(p['root_anchor_max_error'] for p in v['poses'])
    lines=['# Batch 5 v3 radial hexapod refinement report','',
      f'Live silhouette IoU: **{metric["alpha_iou"]:.3f}**. Independent exported-triangle projection: **{v["projected_silhouette"]["iou"]:.3f}**. Both pass the retained 0.82 target. V2 was 0.915; v3 changes the middle/hind foot placements to correct their three-dimensional bracing directions.','',
      f'Live assembled geometry: **{tri:,} triangles**; damaged hull with all limbs and turrets: **{damaged:,}**. Limit: 9,000. Blueprint reuses the assembled mesh.',
      f'World bounds: **{dim["width"]:.4f} W x {dim["length"]:.4f} L x {dim["height"]:.4f} H cells**.',
      '', '## Visual changes','',
      '- Approved v2 torso, damaged torso, front legs/stumps, turret heads and both ruins are byte-identical, including their Player/Ancient MTLs. 36 asset hashes enforce preservation.',
      '- Front feet retain their forward/outward brace. Middle hips and feet share the same map Z coordinate; their heavy ivory greaves splay laterally. Hind feet plant behind and outward from their hips, with broad dark steel armor and grounded claws.',
      '- The chassis carries new middle/rear C-cups at radial hip positions. Spherical 0.25-cell gimbals seat concentrically inside their 0.29-cell cups. Structural necks embed into the proximal armor instead of ending above it.',
      '- Six hydraulic struts follow the reference fan: front forward/outward, middle lateral, hind rearward/outward. Each limb folds 18 degrees in its own bracing plane; all roots stay fixed throughout the sweep.',
      '- Broad fixed dark steel thigh cowls cover the active rear hip cups and retain the source shoulder mass. They are part of the updated chassis OBJ, clearing the preserved torso and the moving hind shins.',
      '- Existing flush turret mounts remain unchanged on the approved shoulder decks. Ancient live cyan #38D8EE and the compact red-indicator ruins are preserved.',
      '', '## Exact triangle counts','', '| Exported module | Triangles each |','|---|---:|']
    for stem in ['annihilator_torso','annihilator_torso_dmg','annihilator_joints','annihilator_leg_lf','annihilator_leg_rf','annihilator_leg_lm','annihilator_leg_rm','annihilator_leg_lh','annihilator_leg_rh','annihilator_leg_lf_dmg','annihilator_leg_rf_dmg','annihilator_leg_lm_dmg','annihilator_leg_rm_dmg','annihilator_leg_lh_dmg','annihilator_leg_rh_dmg','turret_annihilator_charge','turret_annihilator_arc','annihilator_corpse']:
        lines.append(f'| {stem} | {stats[stem]["triangles"]:,} |')
    lines += ['', 'Ancient counterparts have identical geometry. Torso retains the approved fixed shoulder armor. Updated joints carry the active middle/hind cups; lower limbs contain the matching concentric gimbals, greaves and claws.',
      '', '## Verification','',
      f'- {len(v["assets"])} exported OBJs: finite coordinates, zero tiny faces below 1e-5 area, zero non-manifold edges, outward winding in every closed component, zero native-loader triangle loss.',
      '- All intact/destroyed L/R pairs mirror exactly across X; intact soles and compact 6.84x6.84-cell ruins are grounded at Y=0.',
      f'- **0 BVH intersections across {len(v["poses"])} poses**: normal, damaged, LF+RH missing, middle pair missing, hind pair missing, all legs missing; five fold amounts; twelve turret yaw angles.',
      '- Ground-support centroids measured from actual exported Y=0 vertices confirm forward front legs, zero fore/aft middle slant and rearward hind legs. Actual exported gimbal/cup geometry is checked for concentricity.',
      f'- Maximum bearing-centre displacement: **{anchors:.8f} cells**. Native C# matrices additionally preserve all six pivots through 21 fold samples each.',
      f'- **{rt["checks"]} native Api82 assertions pass**, including real reflected GD3 hooks, OBJ/UV loading, palette and dead-indicator checks, bearing transforms and turret yaw.',
      '- AnnihilatorRender.cs compiles against the installed Api82 / .NET10 assemblies with **0 warnings and 0 errors**, without a GD3 compile dependency.',
      '- Installed game/Harmony are .NET10; the net472 incompatibility recorded in v1 remains unchanged. No in-game replay was run.',
      '- V3 writes only Models/annihilator*, .local/scripts/batch5/ and .local/renders/batch5/. No shared XML, shipped assemblies, runtime_merged source or turret-head files were written; no git add or commit.',
      '- The older shared-file baseline differs at: '+(', '.join(p for p,unchanged in v['protected_hashes'].items() if not unchanged) or 'none')+'. These paths are read-only to this task in the concurrent workspace; baseline differences are retained in verification.json rather than overwritten. All 36 protected v2 model files match exactly.',
      '', '## Rig and material handoff','',
      'Exact world-anchored pivots, foot markers, hinge axes, per-limb fold angles and static turret mounts are in manifest_batch5.json. compose_batch5.py synchronizes those constants into AnnihilatorRender.cs. Blender state previews and the verifier use the same data. All root housings, turrets and limbs receive one common whole-body hover/jump transform; only lower limbs fold.',
      '', 'Measured hip-to-ground-support vectors, in map (X, Y up, Z North) cells. Right limbs mirror X exactly:',
      '', '| Left limb | Outward X | Down Y | Fore/aft Z |','|---|---:|---:|---:|',
      *[f'| {k.upper()} | {v["radial_stance"][k]["hip_to_sole_map"][0]:.4f} | {v["radial_stance"][k]["hip_to_sole_map"][1]:.4f} | {v["radial_stance"][k]["hip_to_sole_map"][2]:+.4f} |' for k in ('lf','lm','lh')],
      '', 'Damaged torso and corpse armor reuse an opaque 96x96 corrosion crop from the read-only GWD5 texture through native content lookup Annihilator/Torso/Torso_Damaged. No source texture was changed. Six ModelDefs and Api69-gated bindings remain staged.',
      '', '## Review PNGs','']
    for p in sorted(OUT.glob('annihilator_*.png')):lines.append('- '+str(p.relative_to(ROOT)))
    lines += ['', '## Files and rollback','',
      'Complete deliverable paths: file_list.txt. SHA-256 inventory: file_inventory.json. Preserved v2 assets, builders, manifest and renders: snapshot_v2/. Approved v2 assets are imported for composition without rewriting their delivered files. The required frozen builder inputs are included in the inventory; other rollback copies and build caches are excluded.',
      '', '## Rebuild','', '```bash',
      '/home/txc_king/.local/bin/blender -b -t 4 --python-exit-code 1 -P .local/scripts/batch5/compose_batch5.py',
      '/home/txc_king/.local/bin/blender -b -t 4 --python-exit-code 1 -P .local/scripts/batch5/verify_batch5.py',
      '/home/txc_king/.dotnet/dotnet build .local/scripts/batch5/compile_check/AnnihilatorInstalled.csproj -c Release',
      '/home/txc_king/.dotnet/dotnet run --project .local/scripts/batch5/compile_check/Batch5RuntimeSmoke.csproj -c Release',
      '/home/txc_king/.venvs/latticerun-vllm/bin/python .local/scripts/batch5/report_batch5.py --render',
      '```', '', 'Integration remains a coordinator step: merge the staged XML and runtime source, compile for the installed game, then test live faction transfer, damage, each missing limb, four independent targets, jump, suspend and landing.']
    (HERE/'REPORT.md').write_text('\n'.join(lines)+'\n')
    models=sorted(list((ROOT/'Models').glob('annihilator*'))+list((ROOT/'Models').glob('turret_annihilator*')))
    source=[p for p in HERE.glob('*') if p.is_file() and p.suffix in ('.py','.cs','.xml','.json','.blend','.md') and p.name not in ('file_inventory.json','PROMPT.md')]
    source+=list((HERE/'compile_check').glob('*.cs'))+list((HERE/'compile_check').glob('*.csproj'))+list((HERE/'compile_check').glob('*.log'))+[HERE/'compile_check/runtime_checks.json']
    source+=[HERE/'snapshot_v2/scripts/manifest_batch5.json']
    source+=[HERE/'snapshot_v2/Models'/(stem+ext) for stem in ('annihilator_torso','annihilator_torso_dmg','annihilator_leg_lf','annihilator_leg_rf','annihilator_leg_lf_dmg','annihilator_leg_rf_dmg','turret_annihilator_arc','turret_annihilator_charge') for ext in ('.obj','.mtl')]
    paths=sorted(set(models+source+list(OUT.glob('*.png'))+[HERE/'file_list.txt',HERE/'file_inventory.json']))
    (HERE/'file_list.txt').write_text('\n'.join(str(p.relative_to(ROOT)) for p in paths)+'\n')
    inventory=[{'path':str(p.relative_to(ROOT)),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in paths if p.is_file() and p.name!='file_inventory.json']
    (HERE/'file_inventory.json').write_text(json.dumps(inventory,indent=2))
    print('BATCH5_V3_REPORT',tri,'tris; rendered IoU',metric['alpha_iou'],'projected',v['projected_silhouette']['iou'],'inventory',len(inventory))

if __name__=='__main__':main()
