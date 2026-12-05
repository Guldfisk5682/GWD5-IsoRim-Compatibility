"""Exact final inventory, part counts, scale evidence, and verification report."""
from pathlib import Path
import json,hashlib
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];OUT=ROOT/'.local/renders/batch10b'
def main():
    verification=json.loads((HERE/'verification.json').read_text());native=json.loads((HERE/'api82_results.json').read_text())
    assert not verification['issues'] and native['api']==82 and native['droppedTriangles']==0
    for fam in ['exp_ergate','exp_march','exp_tyrant']:
        sources=json.loads((HERE/('render_sources_'+fam+'.json')).read_text())
        assert all(hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==digest for path,digest in sources.items()),'Preview source mismatch '+fam
        assert len(list((OUT/fam).glob('*.png')))==16
    lines=['# Batch 10B v2 - March and Tyrant sculptural refinement','',
        'March and Tyrant refined as isolated model assets and staged XML. The approved Ergate model, weapon and review images remain byte-identical. Active Defs, Patches, 1.7, LoadFolders, Batch10A and shared runtime were not edited. No git add or commit was run.','',
        'Geometry is authored directly in world cells with explicit scale 1. Fully formed Animals.SizeOf is verified as 1 through the installed Api82 DLL. XML drawSize and baseBodySize are not used as implicit mesh scale.','',
        '| Mechanoid | Equipped triangles | W x L x H cells | drawSize |','|---|---:|---|---:|']
    for fam,r in verification['mechs'].items():
        mf=json.loads((HERE/('manifest_'+fam+'.json')).read_text());w,l,h=r['world_dimensions_WLH']
        lines.append(f"| {mf['thingDef']} | {r['triangles']:,} | {w:.6f} x {l:.6f} x {h:.6f} | {mf['drawSize']} |")
    features=verification['v2_features']
    lines+=['','## Sculptural changes','',
        f"March shell width increases from {features['march_shell_width_v1']:.6f} to {features['march_shell_width_v2']:.6f} cells: **{(features['march_shell_ratio']-1)*100:.2f}% wider**. The complete winged stance spans 4.9 x 5.2 cells. Rolled chamber lips and a recessed dark-steel shield hub replace the thin wheel appearance. Four bastion shields have raised central keels, projecting shoulder fins, dark armored backs, recessed seam slits and grounded tips. The integrated cannon is Models/exp_march_cannon.obj.",
        '',
        'Tyrant has five distinct stepped, swept dorsal crests, a raised central ridge and an upturned curved tail. The optic face is fused into the broad chest carapace; the former separate head ball and OBJ are removed. Broad excavator gauntlets carry slate side armor and recessed rotary bearings angled toward both front and flank. Each amber wedge has two geometric chisel teeth separated by an open V-notch. Four narrow crawler modules fit beneath the abdomen instead of projecting sideways.',
        '',f"Independent vertical rays find **{len(features['tyrant_dorsal_peaks'])} dorsal peaks**. Every crawler vertex lies inside the body footprint from above. Both physical teeth on each gauntlet touch Y=0, with a measured open notch between their ground contacts.",
        '',f"Approved Ergate preservation: **{verification['approved_ergate']['files']} files checked, zero changed**. Baseline hashes: ergate_approved_hashes.json. V1 snapshots: snapshots/v1/."]
    lines+=['','## Exact part counts','','| OBJ stem | Triangles |','|---|---:|']
    for stem,r in verification['parts'].items():lines.append(f"| {stem} | {r['triangles']:,} |")
    weapon_tris=verification['parts']['exp_ergate_weapon']['triangles']
    lines+=['',f'Standalone BuildingDestroyer duplicates its mounted geometry at {weapon_tris} triangles and is bound to Gun_BuildingDestroyer. March cannon duplicates its integrated 216-triangle geometry for dropped-weapon support. These separate standalone exports are not counted twice in the equipped totals.','',
        '## Verification','',f"Installed native IsoRim Api {native['api']}: **{native['loaded']} actual ObjLoader.Load calls, {native['checks']} assertions, zero dropped triangles**.",
        'DLL: '+native['installedAssembly'],'SHA256: '+native['assemblySha256'],'',
        'All OBJ coordinates, native normals, and native outline hull coordinates are finite. Native normals are unit length and agree with the loaded outward winding; loaded signed volume is positive. Each exported connected mesh component has positive signed volume; all edges have incidence two with consistent winding. Zero faces below 1e-5 cell squared. Zero nonadjacent-triangle self intersections. Feet and digging tips contact Y=0 in the exported rest pose. Zero emissive materials.','']
    for fam,r in verification['mechs'].items():lines.append(f"- {fam}: {r['poses']} aim/gait/recoil poses, {r['pair_checks']:,} exact triangle BVH part-pair tests, {r['overlap_poses']} intersection poses.")
    lines+=['','The BVH test includes the concealed root anchors and every exported mechPart; no intersecting pair is excluded. Ground contact is tested at rest; normal leg articulation raises/lowers feet during gait. Recoil clearance is swept from 0 to 0.5 cells.','',
        'Both staged XML files parse successfully, with five unique ModelDef names and five unique thingDef bindings behind Api69. Every model path exists. Faction paint uses flush shared mesh faces and the same base ivory Kd as the unpainted carapace. Native Marked and Weathered calls pass. March uses an exact weapon=QCWF_MarchingDestroyerCannon slot under its upper body; native Mechs.Draw claims that slot and suppresses the generic held weapon fallback.','',
        'The native DLL loader and geometry are tested locally. These staged definitions have not been installed or observed in a live game, so gameplay animation, expansion-specific visual effects and in-game art remain a live-review limitation.','',
        '## Scale calibration','',
        'The lineup uses the installed Api82 vanilla Centipede mesh, the approved Batch4 Cataphract at scale 8/3, and the three new equipped models at scale 1. All subjects share one orthographic camera and a checkerboard with exact one-cell squares. No per-subject image scaling is used. The colonist is a neutral 1.75-cell mannequin with a separately outlined 1x1-cell footprint.','',
        'Verified footprints: approved Ergate 2.5 x 3.8, widened March v2 4.9 x 5.2, Tyrant 4.2 x 5.4. Ratios drawSize/3 remain 1.4, 2.0, and 2.0. March v2 deliberately widens the transverse shell and winged stance to match the requested bulk upgrade.','',
        '## Review PNGs','']
    for name in ['ref_sheet.png','ref_masks.png','exp10b_ergate_comparison.png','exp10b_march_comparison.png','exp10b_tyrant_comparison.png','exp10b_scale_lineup.png','exp_ergate_inspection.png','exp_march_inspection.png','exp_tyrant_inspection.png','weapon_closeup.png','weapon_profile.png']:
        assert (OUT/name).is_file();lines.append('- '+str((OUT/name).relative_to(ROOT)))
    lines+=['','The three inspection atlases include every individual model preview: young front, side, opposite flank, back, hero, top, underside, head closeup and play zoom; faction hero, side and top; native Ancient hero, front, side and back.','',
        '## Exact delivery files','']
    model_files=sorted(p for f in ['exp_ergate','exp_march','exp_tyrant'] for p in (ROOT/'Models').glob(f+'*') if p.is_file())
    for p in model_files:lines.append('- '+str(p.relative_to(ROOT)))
    lines+=['','Staged integration fragments:','',
        '- .local/scripts/batch10b/GWD5_Expanded_Models_10b.xml',
        '- .local/scripts/batch10b/GWD5_Expanded_Patches_10b.xml','',
        'Full local file inventory and SHA256 hashes are recorded in file_inventory.json. Runner transcripts are listed as live without a stable size or hash. Source builders, manifests, blend, native harness, verification JSON and render PNGs remain under the two authorized Batch10B local directories. Per-model render source hashes confirm the previews use the final delivered OBJ and MTL bytes.']
    (HERE/'REPORT.md').write_text('\n'.join(lines)+'\n')
    files=sorted(set(model_files+[p for root in [HERE,OUT] for p in root.rglob('*') if p.is_file()]))
    inventory=[]
    for p in files:
        if p.name in ('file_inventory.json','file_list.txt'):continue
        live=p.name.startswith('codex_')
        inventory.append(dict(path=str(p.relative_to(ROOT)),bytes=None if live else p.stat().st_size,
            sha256=None if live else hashlib.sha256(p.read_bytes()).hexdigest(),live_execution_log=live))
    (HERE/'file_inventory.json').write_text(json.dumps(inventory,indent=2));(HERE/'file_list.txt').write_text('\n'.join(r['path'] for r in inventory)+'\n')
    print('REPORT_BATCH10B_PASS',len(model_files),'model assets;',len(inventory),'review and source files')
if __name__=='__main__':main()
