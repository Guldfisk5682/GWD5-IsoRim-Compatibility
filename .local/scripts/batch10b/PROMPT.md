# Batch 10B Task — GWD5 Expansion Heavy & Super-Heavy Giant Mechanoids (`Mech_Ergate`, `Mech_march`, `Mech_tyrant`)

You are working inside `/home/txc_king/dev/GWD5-IsoRim-Compatability` on **Batch 10B** of **GWD5 IsoRim Compatibility**, adding 3D model support for the **3 heavy/super-heavy boss mechanoids** of **Glitterworld Destroyer 5 Expansion** (`qiuci.GD5.Expansion`, Workshop `3550578949`) on RimWorld 1.7 / IsoRim Waylith (Api 69+, tested against installed Api 82).

## STRICT CONCURRENCY ISOLATION RULES (NON-NEGOTIABLE)
Another Codex worker is running concurrently on Batch 10A (6 small/medium mechanoids). You MUST ONLY create/modify files in:
- `Models/exp_ergate*`, `Models/exp_march*`, `Models/exp_tyrant*`
- `.local/scripts/batch10b/` (Python/Blender builders, `compose_batch10b.py`, `verify_batch10b.py`, `report_batch10b.py`, staged `GWD5_Expanded_Models_10b.xml`, staged `GWD5_Expanded_Patches_10b.xml`)
- `.local/renders/batch10b/`

**DO NOT touch** `Defs/`, `Patches/`, `1.7/`, `LoadFolders.xml`, `.local/scripts/runtime_merged/`, or any files belonging to Batch 1–9 or Batch 10A. **DO NOT run `git add` or `git commit`.**
**DO NOT modify** anything under `/home/txc_king/dev/MechModel/` or `/mnt/h/Steam/...` (strictly read-only).
Always invoke Blender as: `/home/txc_king/.local/bin/blender -b -t 4 --python-exit-code 1 -P ...`
Python with PIL: `/home/txc_king/.venvs/latticerun-vllm/bin/python`

---

## Step 1: Mandatory Ground-Truth Reading (Read-Only)
Before writing any geometry, inspect:
1. `/home/txc_king/dev/GWD5-IsoRim-Compatability/.local/docs/STYLE_BIBLE.md`, `.local/tools/iso_export.py`, `.local/tools/preview_render.py`
2. Our approved giant mechanoid scale calibration in `.local/scripts/batch4/` (`Mech_CataphractCentipede`, `drawSize 8.0`, `<scale>2.66666667</scale>` = `8/3` relative to vanilla Centipede's `drawSize 3.0`!) and `.local/scripts/batch5/` (`Mech_Annihilator v3`).
   - **CRITICAL SCALE RULE**: IsoRim `Mechs.Draw` uses `ModelDef.scale * Animals.SizeOf(pawn)` (it does NOT auto-read XML `drawSize` or `baseBodySize`!). Author each giant mechanoid directly at its true impressive world scale (or set explicit `<scale>` clearly verified in a 1:1 grid lineup against Vanilla Centipede `drawSize 3.0` and Cataphract Centipede `drawSize 8.0`!):
     - `Mech_Ergate` (`drawSize 4.2`, `bodySize 6.0`): ~`1.4×` vanilla Centipede span (~`2.5 × 3.8` cells)!
     - `Mech_march` (`drawSize 6.0`, `bodySize 12.8`): ~`2.0×` vanilla Centipede span (~`4.0 × 5.2` cells, imposing rolling fortress crab)!
     - `Mech_tyrant` (`drawSize 6.0`, `bodySize 12.8`): ~`2.0×` vanilla Centipede span (~`4.2 × 5.4` cells, imposing armored burrowing mole-cricket juggernaut)!
3. **GWD5 Expanded XMLs (Read-Only)** under `/mnt/h/Steam/steamapps/workshop/content/294100/3550578949/1.7/Cont/Defs/`:
   - `ThingDefs_Races/Races_Mechanoids_Ergate.xml`
   - `ThingDefs_Races/Races_Mechanoids_March.xml`
   - `ThingDefs_Races/Races_Mechanoids_Tyrant.xml`
   - `ThingDefs_Misc/Weapons/BuildingDestroyer.xml` (`Gun_BuildingDestroyer`) and `LegionWeapons.xml` (`QCWF_MarchingDestroyerCannon`)
4. **ALL 2D Reference Sprites (Read-Only)** under `/mnt/h/Steam/steamapps/workshop/content/294100/3550578949/Cont/Textures/`:
   - `Ergate_{south,east,north}.png`, `ErgateAncient_{south,east,north}.png` (+ check masks!)
   - `HermitCrab_{south,east,north}.png`, `HermitCrabAncient_{south,east,north}.png` (+ check masks!)
   - `MoleCricket_{south,east,north}.png`, `MoleCricketAncient_{south,east,north}.png` (+ check masks!)
   - `Things/Rangeweapon/BuildingDestroyer.png` and `miaomiaogongju.png`
   - Build a clean `.local/renders/batch10b/ref_sheet.png` showing South/East/North views of all 3 giants (+ Ancient variants + weapon) and inspect EVERY pixel visually before modeling!

---

## Step 2: Targets — High-Craft Vanilla Mechanoid Sculpting & Poly Discipline

**Aesthetic Mandate**: Strictly honor our established **RimWorld Vanilla Mechanoid Style** — **silky-smooth rounded ivory-white ceramic carapace plates (`#ECEBE4` / `#DAD8CE`), matte dark-charcoal under-chassis & articulated joints (`#2B2E33`), protruding convex glossy-black optics, crisp beveled armor panel seams, ZERO unrequested neon clutter!** Support IsoRim `<factionMaterials>` cleanly if the 2D sprites use `CutoutWithOverlay` accents.

### 1. `Mech_Ergate`（机械蚁狮，`drawSize 4.2`, `bodySize 6.0`）
- **2D Art Fidelity (`Ergate_{south,east,north}.png`)**:
  - Giant heavily-armored **6-legged mechanical antlion / siege ant**:
    - **Segmented bulbous curved ivory-white rear abdomen** (3–4 overlapping smooth beveled dome plates tapering cleanly to the rear, pitched gently upward in side view just like `Ergate_east.png`!);
    - **Armored narrow waist / thorax collar** flanked on left and right by **compact Diabolus-style dark-charcoal & muted crimson-red ribbed thermal cylinders** (clearly visible in `Ergate_east.png`!);
    - **Forward-sloped ivory-white armored ant head** with **protruding glossy-black multi-optic cluster** (1 large central + surrounding smaller convex optics) and twin dark mechanical mandibles underneath;
    - **6 articulated curved dark-charcoal mechanical insect legs** (`leg` motion parts in `<mechParts>`) grounded firmly on `Y = 0`!
- **Weapon (`Gun_BuildingDestroyer`, 建筑毁灭者)**:
  - Model `Models/exp_ergate_weapon.obj` (and standalone `ModelDef` for `Gun_BuildingDestroyer`, ~`450–650 tris`) faithful to `Things/Rangeweapon/BuildingDestroyer.png`, mounted cleanly on Ergate's flank/waist weapon slot!
- **Poly Budget**: `~3,800–4,800 tris` (equipped).

### 2. `Mech_march`（守御军团，`drawSize 6.0`, `bodySize 12.8`）
- **2D Art Fidelity (`HermitCrab_{south,east,north}.png`)**:
  - Colossal **nautilus-shelled siege hermit-crab fortress**:
    - **Massive spiral-chambered ivory-white heavy armored nautilus shell** (smooth multi-ribbed radial whorl plates curving in a dramatic ammonite spiral in `HermitCrab_east.png`, with clean recessed dark panel seams and a prominent **dark-steel recessed circular shield-generator hub** centered on each flank of the spiral coil!);
    - **Heavy dark-charcoal armored crab under-chassis & recessed multi-optic head** peeking beneath the front aperture of the giant shell;
    - **4 colossal sharp beveled ivory-white armored shield-claws / bastion legs** clustered across the front-lower arc (`leg` motion parts grounded firmly on `Y = 0` — forming a moving shield-wall!) plus a tucked recessed heavy siege cannon barrel (`QCWF_MarchingDestroyerCannon`, note `miaomiaogongju` sprite — suppress any floating 2D gun card so the integrated cannon reads cleanly in 3D!).
- **Poly Budget**: `~4,500–5,800 tris`.

### 3. `Mech_tyrant`（强袭暴君，`drawSize 6.0`, `bodySize 12.8`）
- **2D Art Fidelity (`MoleCricket_{south,east,north}.png`)**:
  - Colossal **armored burrowing mechanical mole-cricket juggernaut**:
    - **Sweeping, streamlined overlapping ivory-white dorsal carapace plates** rising to a sleek central dorsal crest ridge and sweeping gracefully down into a tapered armored tail (`MoleCricket_east.png`!);
    - **Low, muscular rounded armored head/prow** tucked between the forelimbs with **protruding glossy-black multi-optic eyes** (1 large main + surrounding smaller convex optics, matching `MoleCricket_south.png`!);
    - **TWO MASSIVE, ICONIC STREAMLINED EXCAVATOR CLAW-ARMS** flanking left and right of the head: broad teardrop-sculpted ivory-white armored gauntlets with **recessed circular dark-steel & cyan-grey rotary joint discs** on their outer flanks and **bold matte amber-orange (`#E28820`) reinforced digging-blade tips** grounded firmly at the front!
    - **Supporting rear armored crawler legs / stabilizer pods** tucked cleanly along the rear flanks (`Y = 0`), with smooth `<mechParts>` leg/claw articulation!
- **Poly Budget**: `~4,500–5,800 tris`.

---

## Step 3: Automated Verification & Visual Inspection (MANDATORY)
Write `compose_batch10b.py`, `verify_batch10b.py`, and `report_batch10b.py` under `.local/scripts/batch10b/`:
1. **Mesh & Api 82 Verification**:
   - Load every single OBJ via native IsoRim Api 82 `ObjLoader.Load(...)` (0 dropped tiny faces `1e-5`, 0 NaN/Inf, outward normals, grounded on `Y = 0`, 0 unintended severe BVH overlaps across `mechParts`).
   - Verify exact world-cell bounds match `drawSize 4.2` (`Ergate`) and `drawSize 6.0` (`March`, `Tyrant`) proportionally between Vanilla Centipede (`drawSize 3.0`) and Cataphract Centipede (`drawSize 8.0`)!
   - Validate staged `GWD5_Expanded_Models_10b.xml` & `GWD5_Expanded_Patches_10b.xml` are well-formed with zero duplicate `defName` / `thingDef`.
2. **Render Contact Sheets** into `.local/renders/batch10b/`:
   - `exp10b_ergate_comparison.png`: 2D South/East/North (+ Ancient) vs 3D Front / Side / Back / Isometric Hero renders of `Mech_Ergate` + close-up of `Gun_BuildingDestroyer`.
   - `exp10b_march_comparison.png`: 2D South/East/North (+ Ancient) vs 3D Front / Side / Back / Isometric Hero renders of `Mech_march`（守御军团）.
   - `exp10b_tyrant_comparison.png`: 2D South/East/North (+ Ancient) vs 3D Front / Side / Back / Isometric Hero renders of `Mech_tyrant`（强袭暴君）.
   - `exp10b_scale_lineup.png`: 1:1 RimWorld cell-grid giant lineup placing **Colonist (`1×1`)**, **Vanilla Centipede (`drawSize 3.0`)**, **`Mech_Ergate` (`4.2`)**, **`Mech_march` (`6.0`)**, **`Mech_tyrant` (`6.0`)**, and **`Cataphract Centipede` (`8.0`)** side-by-side!
3. **Visually inspect EVERY rendered PNG yourself** and refine if silhouettes, spiral shell ribs, mole-cricket excavator claws, or antlion curves look boxy or off-proportion!

When done, report: exact file list, triangle counts per mechanoid/part, world bounds (`W × L × H`), Api 82 load & BVH check results, and paths to all review PNGs.
