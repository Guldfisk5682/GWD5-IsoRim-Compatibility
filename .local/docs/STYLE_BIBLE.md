# GWD5 IsoRim Compatibility — Modeling & Engineering Style Bible

This style bible captures every proven aesthetic and technical standard from **Better IsoRim MechModel** so every batch in `GWD5-IsoRim-Compatability` stays 100% consistent with vanilla RimWorld + IsoRim Waylith 1.7 (Api 69+).

## 1. Visual Aesthetic (Vanilla-Faithful Rounded + Crisp Accents)
- **Silhouettes first**: Match the target 2D RimWorld sprite's front (`south`), back (`north`), and side (`east`/`west`) proportions faithfully at gameplay zoom (`64–128 px`) AND close-up.
- **Plump & rounded shells with intentional crisp bevels**:
  - Primary white/ivory armor plates must feel solid, curved, and softly chamfered/rounded (never sharp boxy prisms or flat paper planes).
  - Reserve **crisp edges / clean crease lines** for armor seams, visors, sensor rims, weapon rails, blade bevels, and armored collars so IsoRim's Api 69 `<smoothShading>true</smoothShading>` + outline shader reads cleanly without blobby shading or hairline creases.
  - Strictly monotonic convexity on curved domes/carapaces (avoid concave saddles that create false crease artifacts under smooth shading).
- **Color & Material Palette (`.mtl`)**:
  - **Wild / Young (`0–99`) Shell**: Warm RimWorld ivory white (`Kd ~ 0.87–0.91`), soft light-grey secondary trim (`Kd ~ 0.65–0.73`), dark charcoal mechanical joints/undercarriage (`Kd ~ 0.16–0.22`), deep matte black visor/sensor recess (`Kd ~ 0.08–0.11`), glossy lens glint highlight (`Kd ~ 0.28–0.34` or subtle specular band), warm amber/red/cyan energy accents only where shown in the GWD5 sprite.
  - **Faction Paint Material (`*_faction`)**: Dedicated material name listed in `<factionMaterials>` (IsoRim 1.7 mixes `Faction.AllegianceColor` at `0.5` strength, identical to RimWorld `CutoutWithOverlay` R-channel masks).
    - **Paint zones MUST follow the extracted R-channel mask (`_northm / _southm / _eastm / _westm`) faithfully!** Do not guess paint zones when the mask explicitly shows exact stripes, pauldrons, crests, or flank bands.
    - Keep `*_faction` base `Kd` aligned with the wild ivory shell (`~0.88, 0.87, 0.84`) so uncontrolled wild mechs look completely unified and player-controlled mechs tint crisply.
  - **Ancient (`100+`)**: Handled automatically by IsoRim/RimWorld tinting, verified via `preview_render.py`'s `100+` grey-olive tint preview.
- **Weapons**:
  - Mounted cleanly on the mechanoid's right flank/arm (or exact mount point per sprite) with real physical clearance (`>= 20–40 mm` gap or intentional mounting bracket — zero BVH overlap with body parts!).
  - Every mechanoid weapon also gets a standalone ground/dropped `IsoRim.ModelDef` (`<thingDef>...</thingDef>`) exported from the exact same geometry oriented cleanly for ground display.

## 2. IsoRim 1.7 Technical & Coordinate Rules
- **Coordinate System**:
  - In Blender scripts: `+X` = right (East), `+Y` = forward (South in RimWorld facing), `+Z` = up.
  - `iso_export.py` converts Blender coordinates to IsoRim OBJ coordinates (`X = +x, Y = +z, Z = -y` or matching `iso_export.py` conventions — ALWAYS use `.local/tools/iso_export.py`!).
  - Ground plane at `Z = 0` in Blender (`Y = 0` in exported OBJ). Feet/treads/undercarriage must sit cleanly on `Z = 0` with no floating and no negative-Z sinking.
- **Part Hierarchy & Motion**:
  - Use `<mech>true</mech>` + `<mechParts>` (`upper`, `fixed`, `weapon`, `turret`, `leg` as appropriate).
  - Match pivot points accurately so yaw (`90° / 180° / 270°`) and weapon recoil (`0.50`) never clip the torso or head!
  - Wrap `<thingDef>` + `<smoothShading>true</smoothShading>` in `Patches/GWD5_Models.xml` gated by `IsoRimPackGate.PatchOperation_IfIsoRimApi` (`<minVersion>69</minVersion>`), identical to `Better IsoRim MechModel`.
- **Geometry Quality Gates (MANDATORY before reporting any model ready)**:
  - **Zero non-manifold edges**, zero degenerate/zero-area faces, consistent outward normals.
  - **Zero BVH part-to-part intersections/overlaps** across exported `.obj` files (including across motion poses: yaw + recoil!).
  - **Reasonable triangle budget**:
    - Small/medium mechanoids (`drawSize 1.1–2.0`): `~1,800 – 3,800` tris total.
    - Large/centipede-class mechanoids (`drawSize 2.5–4.0`): `~3,000 – 5,500` tris total.
    - Boss/colossal mechanoids (`drawSize 6.0–10.0`): `~5,000 – 9,000` tris total.
    - Standalone weapons: `~300 – 1,200` tris.
- **Toolchain**:
  - Blender 4.5.16 LTS: `/home/txc_king/.local/bin/blender -b --python-exit-code 1`
  - Python w/ PIL: `/home/txc_king/.venvs/latticerun-vllm/bin/python`
  - Preview renderer: `.local/tools/preview_render.py`

## 3. Existing Better IsoRim Reference Scripts (Read-Only Library)
Whenever building a derived mechanoid (e.g., Marine Lancer, Recon Scyther, Sword Centipede, Black-clad variants), inspect and reuse the proven topology, scale, materials, and pivot conventions from:
`/home/txc_king/dev/MechModel/.local/scripts/`
- `mantis/build_lancer.py`, `mantis/build_scyther.py`
- `centipede/build_centipede_blaster.py`, `centipede/build_centipede_burner.py`, `centipede/build_centipede_gunner.py`
- `militor/`, `legionary/`, `tesseron/`, `apocriton/`, `pikeman/`, `termite/`, etc.
Never modify anything inside `/home/txc_king/dev/MechModel/` or `/mnt/h/`.
