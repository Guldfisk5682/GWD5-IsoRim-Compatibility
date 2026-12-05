# Batch 10B v2 Refinement — Elevate `Mech_march` & `Mech_tyrant` Silhouettes to 10/10 2D Faithfulness

I visually inspected all 4 rendered sheets from Batch 10B v1!
- **`Mech_Ergate` + `Gun_BuildingDestroyer`**: **APPROVED as-is!** Looks fantastic from every angle — keep `Models/exp_ergate*` byte-identical!
- **`Mech_march`（守御军团）** and **`Mech_tyrant`（强袭暴君）** need targeted sculptural upgrades to match the bold, chunky, unmistakable silhouettes in `HermitCrab_{south,east,north}.png` and `MoleCricket_{south,east,north}.png` (stay strictly within Batch 10B paths: `Models/exp_march*`, `Models/exp_tyrant*`, `.local/scripts/batch10b/`, `.local/renders/batch10b/`; do NOT touch `exp_ergate*`, Batch 10A, or shared XMLs!):

## 1. `Mech_march`（守御军团）— Chunkier Wide Ammonite Shell & Multi-Finned Bastion Shield-Claws
Look closely at `2D Young / south`, `east`, `north` vs v1's `3D / FRONT`, `SIDE`, `BACK`:
- **Widen & Bulk Up the Spiral Shell**: In v1 `3D / FRONT` & `3D / HERO`, the spiral shell looks too narrow and thin (like a narrow wheel/tire). Widen the ammonite shell laterally by ~`20–25%` into a **broad, heavy, chunky chambered fortress shell** with deeper stepped radial armor plate overlaps and bold beveled lateral ridges framing the recessed circular shield hub!
- **Resculpt the 4 Front Shield-Claws into Multi-Finned Winged Bastion Shields**:
  - In v1, the 4 front claws looked like 4 plain smooth teardrop surfboards/almonds.
  - Look at `HermitCrab_south.png`, `_east.png`, `_north.png`: each claw is a **heavy layered multi-finned armored bastion shield** with a **sharp raised central armored spine, flanking jagged/winged upper shoulder fins** (flaring outward so the outer pair creates those bold pointed wing silhouettes visible even from `north`!), recessed dark mechanical seam slits, and sturdy pointed lower tips grounded cleanly at `Y = 0`!
- Keep the recessed front siege cannon barrel (`exp_march_cannon.obj`) and multi-optic face tucked cleanly behind/between the 4 bastion shields, and keep total equipped tris `<= 6,500` with 0 BVH overlaps!

## 2. `Mech_tyrant`（强袭暴君）— Dramatic Stepped Saw-Tooth Dorsal Crest, Curved Tail, Muscular Broad Excavator Gauntlets & Tucked Under-Treads
Look closely at `2D Young / south`, `east`, `north` vs v1's `3D / FRONT`, `SIDE`, `BACK`, `HERO`:
- **Resculpt the Body & Dorsal Crest (`MoleCricket_east.png` & `_south.png`)**:
  - Replace v1's flat triangular ramp back with **dramatic overlapping stepped shark-fin / mole-cricket dorsal armor plates**: a **bold raised pointed shoulder crest peak** curving cleanly down along **5 stepped serrated/overlapping beveled carapace plates** into a **gently upturned, tapered armored tail** (just like `MoleCricket_east.png`!)!
  - Seat the **rounded multi-optic armored head** seamlessly & muscularly into the broad tapered ivory chest prow (so the head merges organically into the chest carapace like `MoleCricket_south.png`, NOT a small round ball sticking out on a thin neck!).
- **Resculpt the 2 Massive Excavator Gauntlets (`MoleCricket_south.png` / `_east.png` / `_north.png`)**:
  - Replace v1's skinny smooth almond surfboards with **broad, heavy, sculpted teardrop-shield excavator gauntlets** hugging closer to the chest flanks:
    - Sharp pointed upper shoulder peaks rising dramatically beside the dorsal crest;
    - Broad **matte slate-grey armored side bevel/collar** wrapping cleanly around the recessed circular **dark-steel & cyan-grey rotary excavator hub**;
    - **Chunky split/notched dual-tooth amber-orange digging chisel blades** at the lower tips (matching the notched double-claw orange tips in `MoleCricket_south.png` & `_north.png`!) grounded cleanly on `Y = 0`!
- **Tuck the Under-Belly Crawlers Cleanly Underneath**:
  - Remove the 4 awkward protruding round black ball-nubs sticking out sideways from the rear flanks in v1 `3D / HERO` & `Dorsal silhouette`! Look at `MoleCricket_east.png` & `_north.png`: Tyrant's dark under-belly drive/crawler pods sit **tucked cleanly UNDER the curved armored abdomen** (visible as a sleek low dark mechanical under-carriage in side view, NOT 4 cartoon wheels sticking out the sides!).
- Keep total equipped tris `<= 6,000` with 0 BVH overlaps!

Re-run `compose_batch10b.py`, `verify_batch10b.py` (Api 82 load, 0 tiny faces, 0 BVH overlaps across all poses), and regenerate `exp10b_march_comparison.png`, `exp10b_tyrant_comparison.png`, and `exp10b_scale_lineup.png`. Visually inspect all 3 updated PNGs yourself before reporting back!
