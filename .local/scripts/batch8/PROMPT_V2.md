# Batch 8 v2 Refinement — Unify Palette to Vanilla Mechanoid Pale Grey-White & Remove Unrequested Neon Highlights

The user inspected Batch 7 + Batch 8 and gave clear overarching art-direction feedback:
**Unify the entire building style to RimWorld vanilla mechanoid pale warm grey-white (`淡灰白色`), stay highly faithful to each 2D sprite's actual colors, and strip redundant glowing neon highlights that don't exist in the 2D art!**

Keep strict concurrency isolation (ONLY touch `Models/bldg_gwd5_*`, `.local/scripts/batch8/`, `.local/renders/batch8/`; DO NOT touch `Defs/`, `Patches/`, `1.7/`, `runtime_merged/`, or Batch 7; DO NOT run `git add`/`commit`).

## Required Palette & 2D-Faithfulness Refinements (Keep All Verified Footprints, Geometry Integrity & `CentralRecharger` Y=0.26 Docking Clearance!)

1. **Global Vanilla Mech Palette Discipline**:
   - Primary armor: **matte pale warm grey-white / light olive-ivory (`#D8D6CC`, `#C6C4B8`, `#ABA89B`)**;
   - Secondary mechanical recesses & steel frames: **matte cool-neutral grey / charcoal (`#5E6268`, `#3B3E42`)** (avoid harsh pitch-black surfaces unless the 2D sprite is genuinely dark);
   - **STRIP ALL UNREQUESTED NEON-CYAN (`#1CE8FF`) AND NEON-ORANGE GLOWING LIGHT STRIPS/DOMES!** Only keep subtle, muted accents where the 2D sprite genuinely depicts them!

2. **Specific Building Corrections (Match Left-Column 2D Reference Sprites Closely!)**:
   - **`CentralRecharger` (`AnnihilatorCharger.png`)**:
     - Change the dark slate deck to the **2D art's matte pale warm grey-silver (`#B8B6AE` / `#A2A098`)** docking deck with 6 crisp recessed dark-grey hexagonal foot pads, matte metallic central ribbed coil core (with the small muted red latch tab at the South center matching `AnnihilatorCharger.png`), and clean low-contrast industrial perimeter curbing — **REMOVE all blazing neon-cyan perimeter light dashes and glowing cyan center ring!** (Preserve exact `Y = 0.26` deck height and zero-collision Annihilator docking fit!)
   - **`GiantChargeEnhancer` (`GiantChargeEnhancer.png`)**:
     - Unify to clean **matte pale warm grey-white** H-framed stepped armor matching `GiantChargeEnhancer.png`, with ONLY a subtle **muted pale ice-grey (`#B4C4CC`)** central recessed prism channel — **REMOVE the bright glowing neon-cyan side window blocks!**
   - **`GiantPlasmaEnhancer` (`GiantPlasmaEnhancer.png`)**:
     - Unify outer hull to matte pale warm grey-white matching `GiantPlasmaEnhancer.png`, keeping ONLY the single central warm amber-orange recessed plasma orb (tone down heavy black contrast around the collar into matte dark-grey steel).
   - **`LargeMechCapsule` & `LargeMechCapsule_Empty` (`LargeMechCapsule.png` / `_empty.png`)**:
     - **CRITICAL**: Look at `LargeMechCapsule.png`! The outer ribbed hull is **PALE WARM GREY-WHITE / LIGHT GREY armor** (NOT pitch-black!!), with medium-grey structural bands and the warm muted gold-yellow circular emblem on the front nose.
     - Recolor both closed and opened capsule shells to **pale warm grey-white ribbed armor** with matte dark-grey interior lining, and **REMOVE the blazing neon-cyan glowing floor strips** inside `LargeMechCapsule_Empty` (use clean matte dark-steel interior deck rails matching `LargeMechCapsule_empty.png`!).
   - **`PsychicRadio` / `PsychicShieldMarrow` (`PsychicRadio.png`), `PsychicSuppressionMarrow` (`PsychicSuppressionMarrow.png`), `PsychicBerserkMarrow` (`PsychicBerserkMarrow.png`)**:
     - Look closely at their 2D art: they are **matte pale olive-ivory / pale grey-white monolithic blocks** on a dark-grey notched plinth with thin **muted pale-yellow** circuit etchings — **REMOVE the blazing neon-cyan dome, cyan side bars, and bright neon-orange/red glowing strips!** Keep their 3 distinct upper silhouettes (concave circular emitter recess on Radio/Shield, stepped rectangular blocks on Suppression, split asymmetric dark-accent monolith on Berserk) using authentic matte pale grey-white / olive-ivory + subtle muted yellow circuit lines (and only a very subtle muted dark-red inner slit on Berserk if needed).
   - **`GD_MechanicalContainer` (`MechanicalContainer.png`)**:
     - Unify to clean **matte pale warm grey-white** armored container hull matching `MechanicalContainer.png`, with subtle dark seam lines and small matte telemetry screen — **REMOVE the glowing cyan bottom light bar!**
   - **`GD_BandNode`, `GD_CommunicationStation`, `GD_ShortWaveReceiver`, `MechAircraftFacility`, `ArchoTrap_BoobyMine`, `MechServer_*`**:
     - Keep their great geometry; subtly soften any over-saturated neon lights into clean matte 2D-faithful vanilla tones (pale warm grey-white main housings on `BandNode`, `CommStation`, `AircraftFacility`, and `MechServer` frames; muted slate-blue telemetry screen on `BandNode` matching `GDBandNode.png`; subtle muted antenna collar bands).

Re-run `compose_batch8.py`, `verify_batch8.py` (352 Api 82 checks, 0 tiny faces, Annihilator docking fit at `Y = 0.26` & `+0.5 North`), and regenerate all 4 review sheets under `.local/renders/batch8/`. Visually inspect every updated sheet yourself side-by-side with the 2D sprites on the left before reporting back!
