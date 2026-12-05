"""Assemble the final report from completed verification evidence."""
from pathlib import Path
import json,hashlib,datetime
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
KINDS=['militor','scyther','lancer','legionary','tesseron','apocriton']
def main():
    audit=json.loads((HERE/'audit_batch2.json').read_text());assert audit['issues']==0
    regression=json.loads((HERE/'regression_batch1.json').read_text());assert regression['all_hashes_unchanged']
    kit=json.loads((HERE/'apparel_kit_validation.json').read_text());assert kit['passed']
    orbit=json.loads((HERE/'orbit_clearance.json').read_text());assert orbit['passed']
    refinements=json.loads((HERE/'v2_refinements.json').read_text());assert refinements['passed']
    showcase=json.loads((HERE/'audit_showcase.json').read_text());assert showcase['passed']
    snapshot=json.loads((HERE/'v2_snapshot.json').read_text())
    frozen=json.loads((HERE/'v3_preservation.json').read_text())
    v3=json.loads((HERE/'v3_geometry.json').read_text());assert v3['passed']
    for path,digest in frozen['protected'].items():
        assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==digest,('Protected v2 file changed',path)
    smoke=(HERE/'runtime_smoke.log').read_text();assert 'RUNTIME_SMOKE_PASS' in smoke
    lines=['GWD5 ISORIM COMPATIBILITY — BATCH 2 v3 FINAL REPORT',
       'Generated: '+datetime.datetime.now(datetime.timezone.utc).isoformat(),
       'Repository: '+str(ROOT),'',
       'DELIVERED: six Black-Clad mechanoids; two GWD5 standalone guns; four floating-cannon guns;',
       'solid reusable noir apparel kit; 3D crook cane; orbital-pod runtime helper; 12 new ModelDefs.',
       'Combined pack: 18 ModelDefs / 18 API-69 gated bindings / 52 OBJ files.',
       'Batch 1: original six def and patch nodes retained; all 23 protected OBJ/MTL SHA-256 hashes unchanged.',
       'No git commit. No write or deployment to MechModel or /mnt/h/.','',
       'v1 snapshot: '+snapshot['path'],
       'Approved v2 snapshot: '+frozen['snapshot'],
       'Approved Militor: body, upper, head and wheel OBJ bytes are identical to v1 (four SHA-256 checks).',
       '', 'v3 SURGICAL SCOPE AND PRESERVATION', '=================================',
       'Only black_apocriton and black_scyther were rebuilt and rendered.',
       'Only changed OBJ files: black_apocriton_upper.obj and black_scyther_upper.obj.',
       'All 54 other OBJ/MTL files, both XML files, runtime DLL, approved four-mech PNGs and weapon showcase are byte-identical to v2.',
       f"SHA-256 preservation checks: {len(frozen['protected'])} files; evidence v3_preservation.json.",
       'This also preserves Scyther body/head and Apocriton anchor/cane byte-for-byte. No lower skirt slimming was needed.',
       '', 'APOCRITON HAT CENTERING', '======================',
       'The complete hat + lily + tucked stem are moved as one rigid accessory frame.',
       'Frame translated forward +0.220 Y, seated -0.020 Z and pitched another 2 degrees forward.',
       'Final hat center: '+str(v3['hat_center_blender'])+' (Blender x,forward,up); total hat pitch -10 degrees.',
       'Hat crown now centers over the forward-tilted skull; front brim shades the brow and rear brim ends near the occiput.',
       'Hat/flower shape and relative tuck remain unchanged. Head pitch/flat occiput, flared cloak, cog and diagonal cane remain as approved.',
       '', 'SCYTHER AUTHENTIC DORSAL CRESCENT', '===============================',
       'Native source: /home/txc_king/dev/MechModel/.local/scripts/mantis/build_scyther.py (read-only).',
       f"All {v3['native_vertex_count']} native dorsal airfoil vertices retain the exact original shape and scale.",
       'No lower-curve compression, tip trimming, nonuniform scaling or stub substitution.',
       'Whole-blade rigid translation: '+str(v3['translation'])+' in Blender coordinates.',
       f"Native and exported full crescent height: {v3['native_height']:.6f} / {v3['exported_crescent_height']:.6f} authoring units.",
       f"Rigid-coordinate comparison error: {v3['rigid_translation_error']:.9g} (float precision only).",
       'A broad tapered organic spine ridge joins the blade root directly into the moving upper coat.',
       'Exported connectivity proves blade and coat are one connected component; original twin arm blades retained.',
       'Five-millimetre height slabs bound the entire lower body radial envelope against the exported dorsal metal surfaces.',
       f"Minimum conservative continuous-yaw radial gap: {v3['continuous_yaw_minimum_radial_clearance']:.6f} units ({1000*v3['continuous_yaw_minimum_radial_clearance']:.2f} mm).",
       'This radial separation covers all yaw angles; the normal 216 sampled yaw/recoil poses also pass.',
       'Evidence: scyther_dorsal_v3.json; audit_v3_geometry.py; v3_geometry.json.',
       '', 'APPROVED v2 DESIGN RETAINED', '==========================',
       'Apocriton head remains pitched forward 12 degrees with a closed angled occiput; cloak/cog/cane unchanged.',
       'Legionary: vanilla shoulder/bowl armor removed entirely; upper has zero sage shell/shade faces.',
       'Heavy straight overcoat retains 93.7% waist-to-hip width; tilted fedora seated 77mm lower on the ribbed dome.',
       'Tesseron: unbelted shoulder cape/duster retains 90.5% waist-to-hip width; horizontal body/upper seam.',
       'Lancer: waist transition measured 12.8% fuller than v1 at height .600; relaxed open duster.',
       'Lancer receiver clocked 22 degrees around its unchanged +Y firing axis to rest against the flared hip.',
       'Militor: only right gun and compact dark waist sleeve changed; approved tailoring, hat and chassis untouched.',
       'All four gun mounts fitted across 72 yaw headings and three recoil values, then moved outward 16mm.',
       'This is a sampled fitting margin in X; the independent final exported-OBJ audit verifies no surface intersections.',
       'Short dark waist sleeves bridge the visual mount; standalone GWD5 guns omit those sleeves.',
       'Retained v2 evidence: v2_refinements.json (approved absent armor, waist widths, horizontal lily, diagonal cane).',
       '', 'WEAPON PIVOTS (IsoRim x,up,forward; authoring units)', '===================================================']
    for kind,data in refinements['weapon_mounts'].items():
        lines.append(f"{kind}: v1 {data['v1_pivot']} -> v2 {data['v2_pivot']}; height lowered {data['height_drop']:.3f}")
    lines += ['',
       'TRIANGLE COUNTS (independently read from the exported OBJ)',
       '========================================================']
    tri={x['file']:x['triangles'] for x in audit['parts']}
    for kind in KINDS:
        mf=json.loads((HERE/f'manifest_black_{kind}.json').read_text())
        files=[mf['body']]+[p['model'] for p in mf['parts']]
        assert sum(tri[f] for f in files)==mf['total_triangles']
        lines.append(f"Black {kind.capitalize()}: {mf['total_triangles']:,} triangles")
        for f in files:lines.append(f'  {Path(f).name}: {tri[f]}')
    for name in ['weapon_high_charge_lance','weapon_needle_launcher_defence']+['floating_cannon_'+s for s in ['charge','emp','bomb','inferno']]:
        lines.append(f'{name}: {tri["Models/"+name+".obj"]} triangles')
    lines+=['','GEOMETRY AND MOTION AUDIT','=========================',
      f"{len(audit['parts'])} Batch 2 OBJ files: non-manifold edges = 0; zero-area faces = 0;",
      'inconsistent winding edges = 0; negative-volume connected components = 0;',
      'nonadjacent triangle self-intersection pairs = 0. Normals point outward.',
      'Every cloth panel, brim, lapel and collar has paired skins and closed hems.',
      'All active OBJ pairs included, including the contained Apocriton anchor.',
      'Yaw 0..355 degrees at 5-degree spacing; recoil 0, 0.25, 0.50 model units;',
      'Legionary legs additionally tested at -10, 0, +10 degrees, opposite phase.']
    for model in audit['models']:lines.append(f"  {model['name']}: {model['pose_count']} poses; {model['pair_checks']} part-pair BVH checks; {model['overlap_poses']} intersecting poses")
    lines+=['Total Batch 2 sampled poses: '+str(sum(m['pose_count'] for m in audit['models'])),
      'This is a sampled exported-surface audit, not a proof over every continuous pose or game physics.',
      'Batch 1 regression: '+json.dumps(regression['models']),
      'Independent evidence: audit_batch2.json; regression_batch1.json; batch1_baseline.json.','',
      'DESIGN AND REUSE','================',
      'Noir chassis Kd=(0.62,0.63,0.56); dark joints=(0.17,0.17,0.19); sensors=(0.08,0.08,0.09).',
      'Cloth/hat=(0.14,0.14,0.16); lapels=(0.22,0.22,0.25); ribbon=(0.34,0.34,0.36).',
      'No factionMaterials on any Black-Clad ModelDef. All six supplied race graphics are fixed Cutout/no mask.',
      'Single graphic age stage: native Mechs.OtherLook does not request a weathered alternate for them.',
      'Scyther/Lancer/Legionary/Tesseron use scale=1.066667, preserving vanilla chassis dimensions and pivots.',
      'Waist skirts follow body; cape/collar/lapels/head follow upper, with a closed articulation seam.',
      'Neck/head sockets use an exact head envelope with 9 mm Euclidean clearance.',
      'Scyther original arm blades preserved; full native dorsal crescent rigidly positioned and fused to a tapered spine ridge.',
      'Apocriton retains the vanilla S-core, spear shield, six curved wing-blades and seven optics; head reshaped as requested.',
      'Shoulder/mid/low armor petals fully hidden beneath the mantle and the unused gun socket are omitted.',
      'This avoids the source mid-petal frame fold and spends polygons on visible tailoring instead.',
      'Lily is on wearer RIGHT (+X), viewer LEFT in SOUTH. Back cog has exactly eight teeth and an open bore.',
      'Standalone GWD5 guns retain the same receiver/barrel geometry, in canonical ground orientation without waist sleeves.',
      'MiniShotgun/BeamGraser/Cane extra showcase OBJs are preview-only; no duplicate vanilla weapon defs.',
      'noir_apparel_kit.py public primitives: fedora, coat_panel, lapels, belt, pocket, solid_patch.',
      'fedora(hollow=True, thickness=...) supplies a physically closed shell with an open human head cavity.',
      'coat_panel(profiles=[height,width,front_depth,back_depth], opening=..., thickness=...) fits human torsos.',
      'coat_panel(hem_wave=0) makes an exactly horizontal garment seam; lily supports tilt/scale/stem_tuck.',
      f"Portable apparel verification: {len(kit['cases'])} hat/windbreaker cases at scales 0.72, 1.0 and 1.35 passed.",
      'No Phase 2 Apparel_GD_BlackHat or Apparel_GD_BlackWindbreaker bindings added in this batch.','',
      'CANE / FLOATING CANNON RUNTIME FINDINGS','=======================================',
      'Installed DLL: /mnt/h/Steam/steamapps/workshop/content/294100/3819577715/1.7/Assemblies/IsoRim.dll',
      'Api.Version was executed and verified as 82 by the real-assembly smoke harness.',
      'Decompiled Patches.RenderPawnAt_Prefix calls Mechs.Draw; on success it calls AimPies.ModelPawnExtras',
      'and returns false. The normal PawnRenderer tree, including GWD5 custom child nodes, does not render.',
      'GWD5 Cane is an ordinary PawnRenderNode using GD3.PawnRenderNodeWorker_Cane, not a custom Cane node class.',
      'Its worker hides dead/downed pawns and fades on BlackApocriton.preventCaneDrawTick.',
      'That worker is bypassed by native 3D mech drawing. This pack supplies a solid black/silver fixed 3D cane.',
      'CANE LIMITATION: fixed 3D cane does not reproduce the native throw, fade, swing or destruction animation.',
      'It follows the posed 3D rig on corpses/downed pawns, instead of the 2D worker\'s dead/downed hide rule.',
      'The underlying GWD5 abilities/projectiles continue to run; their custom 2D cane animation is not replayed.',
      'A helper is NOT necessary merely to show the supplied fixed cane. Animated parity would need a further hook.',
      '',
      'FloatingCannon nodes are also bypassed. Standalone weapon ModelDefs alone would leave all four pods hidden.',
      'NoirRenderExtras in GWD5IsoRimCompat.dll adds a scoped postfix to real Mechs.Draw for BlackTesseron only.',
      'It reads live CompFloatingCannon.gun, Angle (=tick angle + Props.angle), curRotation, offset and TurretDestroyed.',
      'The four current native phases are 0/90/180/270 degrees, radius 0.8; GWD5 continues to update/fire the comps.',
      'Emitter yaw corrects Props.angleOffset for native +X OBJ aiming; native offset is -90 degrees.',
      'Pods draw 1.13 cells above the base plus hover/platform lift using native DynamicModels.DrawLocal,',
      'including IsoRim floor placement, vertical squash, outlines and smooth normals. No 2D nodes are duplicated.',
      'Dead/downed pawns and destroyed turrets do not receive these extra draws.',
      'Continuous-angle radial/vertical envelope checks also separate the four pods from the full model and each other.',
      'Minimum conservative model/pod clearance: '+str(round(min(c['minimum_gap'] for c in orbit['checks']),6))+' cells; see orbit_clearance.json for assumptions.',
      'The helper preserves Batch 1 MarineWeaponSelection by compiling the original source unchanged.',
      'Evidence: isorim82_Patches.cs; runtime/NoirRenderExtras.cs; runtime_smoke/Program.cs.',
      'Runtime helper unchanged in v3: geometry-only fixes need no DLL rebuild. Existing Release DLL re-tested below.',
      smoke.strip(),
      'RUNTIME LIMIT: real DLL loading, native material/weathering/glow functions, Harmony installation,',
      'live GWD5 comp property semantics and guards were tested headlessly. No live-map GPU/gameplay replay was run.',
      'Do not interpret the Cycles previews or headless smoke pass as an in-game visual sign-off.','',
      'VISUAL DELIVERABLES','===================',
      '.local/renders/batch2/batch2_overview.png',
      'Only black_apocriton/ and black_scyther/ PNGs and comparison sheets regenerated in v3, at 512px / 32 samples.',
      'The other four approved mech renders are preserved; overview reuses those approved images.',
      '.local/renders/batch2/black_weapons_showcase.png — approved v2 sheet preserved byte-for-byte.',
      'Nine props, each flat profile + 3/4 iso + dropped pose; this showcase was not rebuilt or re-rendered in v3.',
      'Props: HighChargeLance, NeedleLauncher_Defence, MiniShotgun, BeamGraser, BlackCane, Charge/EMP/Bomb/Inferno pods.',
      'Showcase also includes front/back isometrics of adult BlackTesseron with all four orbiting emitters.',
      'Orbital fixture uses runtime phase/radius/height and illustrative outward aim; it is an offline render.',
      f"Showcase geometry: {len(showcase['parts'])} preview-only OBJ, zero topology/self-intersection issues; {showcase['composite_pair_checks']} composite pair checks, zero overlaps.",
      'Each black_<mech>/ directory contains 512px, 32-sample south/east/north, both isos, head_closeup,',
      'underside, additional left/top views and review_comparison.png. In-game scale thumbnail is 180px.',
      'Each standalone gun/pod directory contains its 512px / 32-sample isometric and ground previews.',
      'No redundant faction-tint or ancient render passes were produced.']
    for kind in KINDS:
        folder=ROOT/'.local/renders/batch2'/('black_'+kind)
        for name in ['south','east','north','iso_front_right','iso_back_left','head_closeup','underside','review_comparison']:
            assert (folder/(name+'.png')).is_file(),(kind,name)
        lines.append(str((folder/'review_comparison.png').relative_to(ROOT)))
    lines+=['','BUILD / VERIFICATION ENTRY POINTS','=================================',
       'V3 scope: run only build_black_apocriton.py and build_black_scyther.py with Blender.',
       'V3 checks: audit_batch2.py; audit_v3_geometry.py; validate_batch2.py; RuntimeSmoke.',
       'V3 renders: python render_batch2.py black_apocriton black_scyther',
       'V3 sheets: python compose_batch2.py apocriton scyther',
       'build_batch2.py [--render] is the legacy whole-batch pipeline and was NOT used in v3.',
       'build_black_{militor,scyther,lancer,legionary,tesseron,apocriton}.py — individual model builds.',
       'build_floating_cannons.py — all four pod weapons. Lancer/Legionary builds also export standalone guns.',
       'build_showcase_assets.py; audit_showcase.py; render_showcase.py; compose_weapons_showcase.py.',
       'render_batch2.py; compose_batch2.py; audit_v2_refinements.py; report_batch2.py.',
       'dotnet build runtime/GWD5IsoRimCompat.csproj -c Release',
       'dotnet run --project runtime_smoke/RuntimeSmoke.csproj -c Release (run from repository root).',
       'All Blender builds use /home/txc_king/.local/bin/blender and repository iso_export.py.',
       'All local source, .blend, manifests, validation logs and renders remain under .local/.']
    (HERE/'batch2_report.txt').write_text('\n'.join(lines)+'\n')
    print('WROTE',HERE/'batch2_report.txt')
if __name__=='__main__':main()
