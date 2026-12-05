# Batch 5 v3 Refinement — Physically Accurate Radial Hexapod Leg Stance on `Mech_Annihilator`

The user reviewed Batch 5 v2 and praised the silhouette & detail — **and spotted one super important 3D perspective & biomechanics issue in `player side` and `player hero`**:

In v2, all 3 pairs of legs (Front, Middle, Hind) were slanted **forward (`-Z`) parallel to each other** like 3 slanted skis! Looking closely at `Cont/Textures/Annihilator/Joint/Joints.png`, `Leg/LeftMid_Normal.png`, and `Leg/LeftHind_Normal.png`, the Annihilator is actually a **radially braced hexapod walker**:
- **Pair 1 — Front Legs (`LF` / `RF`)**: Keep angling **forward-downward (`-Z` and slightly outward `±X`)** — KEEP our great v2 front legs and torso geometry intact!
- **Pair 2 — Middle Legs (`LM` / `RM`)**: Must brace **LATERALLY OUTWARD-DOWNWARD (`±X`) perpendicular to the body centerline** (near-zero forward/backward slant along `Z`, matching the lateral middle struts in `Joints.png`!) to stabilize the flanks of the colossus!
  - In **Side view (`player side`)**, the middle leg should project nearly **vertical / straight downward** bracing the mid-body (NOT slanted forward parallel to the front leg!).
  - In **Front / Back views (`player front` / `player back`)**, the middle legs should clearly **splay outward symmetrically to the left and right** from their high mid-chassis hip sockets down to sturdy grounded feet at `Y = 0`!
  - Keep the chunky beveled ivory/light-grey flank armor plates and outward-facing cyan accent light strip matching `LeftMid_Normal.png`.
- **Pair 3 — Hind Legs (`LH` / `RH`)**: Must brace **BACKWARD-DOWNWARD (`+Z` and outward `±X`)** — **OPPOSITE the forward slant of the front legs!**
  - In **Side view (`player side`)**, the hind leg MUST clearly slant **BACKWARD (`+Z`)** to counterbalance the forward-slanting front legs, forming a physically rock-solid **A-frame / hexapod stance**!
  - In **Top / Isometric views**, keep the massive dark-grey/mid-grey armored shoulder/thigh shield on the upper-outer face and dark structural underside matching `LeftHind_Normal.png`, anchored cleanly into the backward-angled rear chassis struts (`Joints.png`), with heavy grounded feet planted firmly on `Y = 0`!

## Scope & Rules
- **KEEP INTACT**: Torso (`annihilator_torso*`), Front legs (`LF` / `RF`), Turret heads (`turret_annihilator_charge`, `turret_annihilator_arc`), and 7×7 Ruins (`annihilator_corpse*`) — DO NOT regress their visual quality!
- **UPDATE**:
  1. `annihilator_joints` (+ `_ancient`): Align the 6 radial hydraulic socket struts cleanly with `Joints.png` (front forward-outward, middle laterally outward `±X`, hind backward-outward `+Z/±X`).
  2. `annihilator_leg_lm` / `rm` (+ `_dmg`, `_ancient`) & `annihilator_leg_lh` / `rh` (+ `_dmg`, `_ancient`): Re-sculpt/re-orient the middle legs to splay laterally outward-downward (`±X`) and the hind legs to brace backward-downward (`+Z` & `±X`) with heavy grounded soles at `Y = 0`, zero socket detachment, and crisp broad armored silhouettes that stay strongly faithful to `Annihilator.png` from top-down/isometric view!
  3. Update `Pivots`, `FoldAxes`, `FoldDegrees`, and `Mounts` in `AnnihilatorRender.cs` (and Blender verification) so the seated concentric bearings, 4 flush turret decks, damaged stumps, and flight fold animation work cleanly with **0 BVH intersections across all tested poses** and **0 floating parts**!
  4. Keep total live triangles `<= 9,000`, `0` dropped tiny faces (`1e-5`), outward normals, and world bounds around `9.0–10.0` cells.
- **ISOLATION**: Only modify `Models/annihilator*`, `.local/scripts/batch5/`, `.local/renders/batch5/`. Do NOT touch `Defs/`, `Patches/`, `1.7/Assemblies/`, `runtime_merged/`, or Batch 6. Do NOT run `git add` or `git commit`.

Re-run full build (`compose_batch5.py`), verification (`verify_batch5.py`, Api 82 checks, `AnnihilatorRender.cs` compile check), and regenerate all review PNGs (`annihilator_comparison.png`, `annihilator_silhouette_overlay.png`, `annihilator_parts_and_turrets.png`, `annihilator_states.png`, `annihilator_scale_comparison.png`). Visually inspect `player side`, `player front`, `player back`, `player top`, and `player hero` yourself before reporting back!
