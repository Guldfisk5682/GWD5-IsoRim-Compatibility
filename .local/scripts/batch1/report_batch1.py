"""Write the final plain-text report and a clean, self-contained mod ZIP."""
import json,hashlib,zipfile
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];R=ROOT/'.local/renders/batch1'

def main():
    audit=json.loads((HERE/'audit_batch1.json').read_text());assert audit['issues']==0
    paint_log=(HERE/'paint_visibility.log').read_text()
    assert paint_log.count('PAINT_VISIBILITY_PASS')==2 and 'Traceback' not in paint_log
    lines=['GWD5 IsoRim Compatibility - Batch 1','Repository: '+str(ROOT),'',
           'MODEL TRIANGLES (equipped geometry, including hidden anchor where present)']
    m=json.loads((HERE/'manifest_marine_lancer.json').read_text());by={s['name']:s['triangles'] for s in m['stats']}
    common=sum(v for k,v in by.items() if '_weapon_' not in k)
    lines += [f"Marine Lancer: {common+by['marine_lancer_weapon_charge']:,} charge / {common+by['marine_lancer_weapon_psy']:,} psy; {sum(by.values()):,} across both alternative files."]
    for stem in ['recon_scyther','centipede_sword','weapon_marine_charge_lance','weapon_marine_psy_lance','weapon_heavy_plasma_sword']:
        mf=json.loads((HERE/('manifest_'+stem+'.json')).read_text());lines.append(f"{stem}: {mf['total_triangles']:,}")
    lines += ['','INDEPENDENT EXPORTED OBJ AUDIT','Every row: triangles; authoring bounding box X / forward Y / up Z; non-manifold; zero area; inconsistent winding; negative components.']
    for p in audit['parts']:
        lines.append(f"{p['file']}: {p['triangles']} tris; {p['bounds']}; non_manifold_edges={p['non_manifold_edges']}; zero_area_faces={p['zero_area_faces']}; winding={p['inconsistent_edges']}; negative_components={p['negative_components']}")
    lines+=['','BVH POSES']
    for m in audit['models']:lines.append(f"{m['name']}: {m['pose_count']} poses, {m['pair_checks']} OBJ-pair checks, {m['overlap_poses']} overlap poses")
    lines += ['Yaw: 0/45/90/135/180/225/270/315 degrees. Recoil: 0/0.25/0.50 forward-axis retreat. Lateral melee stress: -0.04/0/+0.04 cells.',
              '288 articulated poses / 3,672 active OBJ-pair checks. Independent topology and BVH issues: 0.',
              'Standalone models each have one OBJ; their distinct-OBJ-pair overlap check is vacuous. Internal disconnected details are not a self-intersection audit.',
              *audit['notes'],'','NATIVE / XML VERIFICATION',
              (HERE/'runtime_smoke.log').read_text().strip(),(HERE/'validation.log').read_text().strip(),
              (HERE/'paint_visibility.log').read_text().strip(),
              'Runtime adapter build: 0 warnings, 0 errors. Both alternative render slots and selected off-screen native muzzle slot covered by smoke checks.',
              'Native loader / hook checks ran against the available IsoRim Api 82 DLL; the XML gate was checked at 68, 69 and 82.',
              'The tested IsoRim DLL SHA256 matches the installed Workshop runtime; see runtime_reference.json.',
              '','DELIVERABLES',str(ROOT/'Models'),str(ROOT/'Defs/GWD5_Models.xml'),str(ROOT/'Patches/GWD5_Models.xml'),
              str(ROOT/'1.7/Assemblies/GWD5IsoRimCompat.dll'),str(ROOT/'1.7/Assemblies/IsoRimPackGate.dll')]
    for stem in ('marine_lancer','recon_scyther','centipede_sword'):lines.append(str(HERE/('build_'+stem+'.py')))
    lines += [str(R/'batch1_overview.png')]+[str(R/n/'review_comparison.png') for n in ('marine_lancer','recon_scyther','centipede_sword')]
    lines+=['','CAVEATS / SESSION CONTINUITY',
            'Live in-game appearance, equipment toggling and combat have not been exercised. Blender renders simulate native smooth shading, outlines, 0.5 faction tint and 100+ weathering.',
            'The installed GWD5 1.7 XML comments out CompProperties_ChangeWeapon. This pack supports either equipped weapon and does not enable or change that gameplay comp.',
            'Burner exterior forms/material zones are source-derived. Hidden mating volumes were trimmed with 40 mm clearance for clean separate parts and outlines; the whole source body was translated down 0.015 cells to meet Z=0.',
            'No files in MechModel or /mnt/h were modified. Source script hashes verified. No git commit was run.',
            'Build scripts, source derivatives, manifests, native adapter sources, logs and previews live under the gitignored .local directory.',
            'For refinements, edit the requested build script only, rerun it, wire_batch1.py, audit_batch1.py, validate_batch1.py, affected preview renders, compose_batch1.py, then this report.',
            'Canonical render command: python3 .local/scripts/batch1/render_batch1.py --res 512 --samples 32',
            'Composition/report commands use /home/txc_king/.venvs/latticerun-vllm/bin/python.',
            'Blender geometry booleans use the vendored local manifold3d 3.5.5 wheel in .local/tools/_deps.',
            'Archive contains only About/, 1.7/, Defs/, Patches/, Models/; no dependency on the Better IsoRim model pack.']
    assert 'RUNTIME_SMOKE_PASS' in (HERE/'runtime_smoke.log').read_text()
    assert 'VALIDATION_PASS' in (HERE/'validation.log').read_text()
    required=['south','east','north','iso_front_right','iso_back_left','head_closeup','player_faction','ancient_100plus']
    for mech in ('marine_lancer','recon_scyther','centipede_sword'):
        for view in required:assert (R/mech/(view+'.png')).is_file(),(mech,view)
        # Every mandatory visual review angle in one local review grid.
        views=['01_iso_front_right','03_front','04_side_right','05_side_left','06_back','07_top','08_bottom_34','09_head_closeup',
               '10_ingame_zoom','11_player_faction_blue','11f_player_faction_front','12_ancient_100plus']
        grid=Image.new('RGB',(1048,874),(25,30,37));draw=ImageDraw.Draw(grid)
        for i,view in enumerate(views):
            image=Image.open(R/mech/(view+'.png')).convert('RGB');image.thumbnail((250,250))
            x=12+(i%4)*260;y=12+(i//4)*286;grid.paste(image,(x,y))
            draw.text((x,y+255),view,font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',12),fill=(220,230,240))
        grid.save(R/mech/'geometry_review_grid.png')
    package_files=[]
    for folder in ('About','1.7','Defs','Patches','Models'):
        package_files += [p for p in (ROOT/folder).rglob('*') if p.is_file()]
    release=ROOT/'.local/releases/GWD5-IsoRim-Batch1.zip';release.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(release,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for p in sorted(package_files):z.write(p,Path('GWD5-IsoRim-Compatability')/p.relative_to(ROOT))
    hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in package_files}
    (HERE/'batch1_baseline.sha256.json').write_text(json.dumps(hashes,indent=2))
    lines += ['', 'PACKAGE: '+str(release),'Package SHA256: '+hashlib.sha256(release.read_bytes()).hexdigest()]
    report=HERE/'batch1_report.txt';report.write_text('\n'.join(lines)+'\n')
    print('\n'.join(lines[:11]));print('REPORT',report);print('PACKAGE',release)

if __name__=='__main__':main()
