# Batch 6 v2 Refinement — Smooth Victorian Cloak Silhouette & Refined Baroque Filigree on `Apparel_GD_BlackWindbreaker`

I visually inspected all 4 rendered contact sheets from Batch 6 v1!
- **`Apparel_GD_BlackHat`**: **APPROVED as-is!** Looks fantastic on the head from every angle — DO NOT break or alter it!
- **`GD_PolarizedLight`**: **APPROVED as-is!** Looks super crisp on all bare & clothed bodies — keep it intact!
- **`Apparel_GD_BlackWindbreaker`** (all 5 body types): Already zero-clipping and great proportions, and **3 targeted aesthetic upgrades** will elevate it from 8.5/10 to a true 10/10 faithful 3D translation of `GD_BlackWindbreaker_{south,east,north}.png` + `Backlight_north.png` (keep strict concurrency isolation — ONLY touch `Models/apparel_gd_*`, `.local/scripts/batch6/`, `.local/renders/batch6/`):

1. **Smooth Flowing Cape-Coat Silhouette (Eliminate Boxy Sleeve Blocks & Sharp Shoulder Spikes)**:
   - Compare `2D south` / `2D east` / `2D north` against v1's 3D `Front` / `Side` / `Back` in `apparel_windbreaker_comparison.png`:
   - In the 2D art, `GD_BlackWindbreaker` is a **graceful, sweeping A-line gothic mantle / cloak-windbreaker** with **smoothly sloped rounded shoulders** and a continuous flowing outer drape (NO protruding boxy rectangular sleeve blocks sticking out to the sides, and NO sharp angular shoulder spikes sticking up at the upper corners in `Back` view, especially noticeable on `Fat` and `Hulk`!).
   - Reshape the outer cloak shell and upper shoulder drape on all 5 builds (`male`, `female`, `thin`, `fat`, `hulk`) so the shoulders slope smoothly and naturally over `person_<build>_upper.obj` like a tailored sweeping cape-coat, tapering smoothly into the flared lower hem (like `2D south` & `2D north`) while maintaining `>= 0.010` zero-poke-through clearance everywhere!
   - Also keep the **high flared collar** cleanly curved around the neck (`2D south` & `2D east`) with continuous silver-grey edge piping, and smooth the two front pointed shoulder-capelet flaps so they drape flush along the upper chest slope rather than sticking forward as thick rectangular slabs in `Side` view.

2. **Refine Front Filigree & Backlight Crest into Graceful Curved Scrollwork** (budget up to `~1,800–2,000 tris` per body build — plenty of headroom!):
   - **Front Capelet Filigree (`2D south` / `2D east`)**: Replace the simple single-loop wire shapes on the front flaps with **graceful diagonal sweeping curved scroll-feather ribbons** following the pointed lower-outer edge of each chest capelet flap (clean multi-segment curved bevel ribbons in bright silver-white `#ECEFF5`, flush against the flap surface!).
   - **Back Emblem (`2D Backlight north`)**: Replace the jagged/angular stick-like back ornament with a **smooth, elegant, symmetrical baroque scroll-wing emblem**:
     - Upper horizontal arched twin scroll-wings flaring gently upward at their tips (`~10–12` curve segments per wing for silky smooth silhouette!),
     - Small central diamond/bow knot + vertical teardrop pendant at the middle,
     - Twin large sweeping C-scroll curls curving downward and outward underneath — clearly echoing `Backlight_Male_north.png` from both `Back` and `Iso` views!

3. **Contour Lower Waist Slightly on `Fat` & `Hulk` for Snugger Belt Fit**:
   - In `apparel_all_bodies_fit.png` (`Fat / iso` and `Hulk / iso`), the outer windbreaker flared slightly wide laterally/posteriorly at belt height (`y ∈ [0.25, 0.35]`), causing IsoRim's `WornGear.Place` to stretch the belt slightly away from the rear corners. Keeping the cape's smooth silhouette a bit closer to the body contour around `y ∈ [0.25, 0.35]` (while still strictly `>= 0.010` clear of `person_fat_upper` / `person_hulk_upper`!) and letting the flare begin cleanly below the waist will make the `PolarizedLight` belt hug even tighter across all 5 builds!

Re-run windbreaker build, full `verify_batch6.py` clearance + Api 82 + 10-fit belt audit (0 poke-throughs, 0 tiny faces), and re-render `apparel_windbreaker_comparison.png` and `apparel_all_bodies_fit.png`. Visually inspect the updated renders yourself before reporting back!
