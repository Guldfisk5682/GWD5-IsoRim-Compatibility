"""Render and compose Scheme B (3D Mechanoid Legion Parade) Workshop Preview.png."""
import math
import sys
from pathlib import Path

sys.dont_write_bytecode = True

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
MODELS = ROOT / "Models"
OUT = ROOT / ".local/renders/batch11"


def render_diorama() -> None:
    import bpy
    from mathutils import Euler, Matrix, Vector

    sys.path[:0] = [str(ROOT / ".local/scripts/batch9"), str(ROOT / ".local/tools")]
    import preview_render as pr
    from kit_batch9 import MAIN_HEIGHT, MOUNTS

    OUT.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 3
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 1
    scene.cycles.transmission_bounces = 0
    scene.cycles.transparent_max_bounces = 16
    scene.cycles.samples = 32
    scene.view_settings.view_transform = "Standard"

    # Deep navy-slate world background matching Better IsoRim MechModel aesthetic
    world = bpy.data.worlds.new("ParadeWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (
        pr.srgb_to_lin(0.071),
        pr.srgb_to_lin(0.090),
        pr.srgb_to_lin(0.129),
        1.0,
    )
    bg.inputs["Strength"].default_value = 0.85

    outline_mat = pr.make_outline_material()
    mat_cache = {}

    def get_mtl_palette(obj_path: Path) -> dict:
        pal = {}
        for line in obj_path.read_text(encoding="utf-8").splitlines():
            if line.startswith("mtllib "):
                pal.update(pr.parse_mtl(str(obj_path.parent / line[7:].strip())))
        return pal

    def make_studio_mat(key: str, rgb: tuple[float, float, float]):
        cache_key = (key, rgb)
        if cache_key in mat_cache:
            return mat_cache[cache_key]
        mat = pr.make_flat_bsdf(key + "_parade", rgb)
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        if bsdf:
            # Slight specular sheen on dark parts helps noir units read cleanly
            lum = 0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2]
            if lum < 0.28:
                bsdf.inputs["Roughness"].default_value = 0.68
                if "Specular IOR Level" in bsdf.inputs:
                    bsdf.inputs["Specular IOR Level"].default_value = 0.22
        mat_cache[cache_key] = mat
        return mat

    def load_unit(
        parts: list[tuple[str, tuple[float, float, float], float]],
        at: tuple[float, float, float],
        yaw_deg: float,
        scale: float = 1.0,
        outline_w: float = 0.018,
        auto_ground: bool = True,
    ) -> None:
        """Load one complete unit (each part = (rel_obj, local_offset, local_yaw_deg))."""
        imported = []
        for rel_obj, local_off, local_yaw in parts:
            name = Path(rel_obj).name
            if name.endswith("_anchor.obj") or name.endswith("_equipment_guard.obj"):
                continue
            obj_path = MODELS / name
            pal = get_mtl_palette(obj_path)
            bpy.ops.object.select_all(action="DESELECT")
            bpy.ops.wm.obj_import(filepath=str(obj_path))
            for obj in list(bpy.context.selected_objects):
                obj.data.transform(obj.matrix_world)
                obj.matrix_world = Matrix.Identity(4)
                for sl in obj.material_slots:
                    if sl.material:
                        bname = sl.material.name.split(".")[0]
                        if bname in pal:
                            sl.material = make_studio_mat(bname, pal[bname])
                for poly in obj.data.polygons:
                    poly.use_smooth = True
                if any(abs(v) > 1e-6 for v in local_off) or abs(local_yaw) > 1e-6:
                    lm = (
                        Matrix.Translation(Vector(local_off))
                        @ Matrix.Rotation(math.radians(local_yaw), 4, "Z")
                    )
                    obj.data.transform(lm)
                if abs(scale - 1.0) > 1e-6:
                    obj.data.transform(Matrix.Scale(scale, 4))
                imported.append(obj)

        if not imported:
            return

        if auto_ground:
            min_z = min(v.co.z for o in imported for v in o.data.vertices)
            if abs(min_z) > 1e-4:
                drop = Matrix.Translation((0.0, 0.0, -min_z))
                for o in imported:
                    o.data.transform(drop)

        unit_xf = (
            Matrix.Translation(Vector(at))
            @ Matrix.Rotation(math.radians(yaw_deg), 4, "Z")
        )
        for o in imported:
            o.matrix_world = unit_xf
            bpy.context.view_layer.update()
            pr.isorim_outline(o, outline_mat, outline_w)
            mod = o.modifiers.new("Crease70", "EDGE_SPLIT")
            mod.split_angle = math.radians(70.0)

    def simple_parts(names: list[str]) -> list[tuple[str, tuple[float, float, float], float]]:
        return [(n, (0.0, 0.0, 0.0), 0.0) for n in names]

    # --- BACK ROW (y ~ 8..13.5): Colossi & Core Structures ---
    exostrider_parts = [("exostrider_hull.obj", (0.0, 0.0, 0.0), 0.0),
                        ("exostrider_cannon_main.obj", (0.0, 0.0, MAIN_HEIGHT), -90.0)]
    for k, p in MOUNTS.items():
        exostrider_parts.append(
            ("exostrider_cannon_sub.obj" if k.startswith("sub") else "exostrider_cannon_charge.obj", p, -90.0)
        )
    load_unit(exostrider_parts, (-5.4, 9.5, 0.0), yaw_deg=12.0, outline_w=0.024)

    load_unit(simple_parts(["annihilator_assembled.obj"]), (5.4, 9.2, 0.0), yaw_deg=168.0, outline_w=0.024)

    cat_parts = [
        "cataphract_centipede_body.obj",
        "cataphract_centipede_seg2.obj",
        "cataphract_centipede_seg3.obj",
        "cataphract_centipede_seg4.obj",
        "cataphract_centipede_seg5.obj",
        "cataphract_centipede_seg6.obj",
        "cataphract_centipede_head.obj",
        "cataphract_centipede_bridge.obj",
        "cataphract_centipede_weapon_fy.obj",
    ]
    load_unit(simple_parts(cat_parts), (-12.2, 6.8, 0.0), yaw_deg=200.0, scale=2.66666667, outline_w=0.022)

    load_unit(simple_parts(["exp_bldg_march_capsule.obj"]), (11.8, 7.8, 0.0), yaw_deg=-20.0, outline_w=0.020)
    load_unit(
        [
            ("turret_gwd5_giant_base_charge.obj", (0.0, 0.0, 0.0), 0.0),
            ("turret_gwd5_giant_top_charge.obj", (0.0, 0.0, 1.535), -90.0),
        ],
        (0.0, 12.8, 0.0),
        yaw_deg=14.0,
        outline_w=0.020,
    )
    load_unit(simple_parts(["exp_bldg_band_node.obj"]), (11.2, 2.2, 0.0), yaw_deg=-20.0, outline_w=0.018)

    # --- MID ROW (y ~ 1.4..2.4): Expanded Superheavy Trio & Grenadier ---
    march_parts = [
        "exp_march_body.obj", "exp_march_head.obj",
        "exp_march_claw_l.obj", "exp_march_claw_r.obj",
        "exp_march_leg_lfront.obj", "exp_march_leg_lrear.obj",
        "exp_march_leg_rfront.obj", "exp_march_leg_rrear.obj",
        "exp_march_cannon.obj",
    ]
    load_unit(simple_parts(march_parts), (-5.6, 1.5, 0.0), yaw_deg=194.0, outline_w=0.020)

    ergate_parts = [
        "exp_ergate_body.obj", "exp_ergate_head.obj", "exp_ergate_weapon_mount.obj",
        "exp_ergate_leg_l1.obj", "exp_ergate_leg_r1.obj",
        "exp_ergate_leg_l2.obj", "exp_ergate_leg_r2.obj",
        "exp_ergate_leg_l3.obj", "exp_ergate_leg_r3.obj",
    ]
    load_unit(simple_parts(ergate_parts), (0.0, 2.2, 0.0), yaw_deg=180.0, outline_w=0.019)

    tyrant_parts = [
        "exp_tyrant_body.obj", "exp_tyrant_claw_l.obj", "exp_tyrant_claw_r.obj",
        "exp_tyrant_leg_l1.obj", "exp_tyrant_leg_l2.obj",
        "exp_tyrant_leg_r1.obj", "exp_tyrant_leg_r2.obj",
    ]
    load_unit(simple_parts(tyrant_parts), (5.6, 1.5, 0.0), yaw_deg=166.0, outline_w=0.020)

    gren_parts = [
        "exp_grenadier_carapace.obj", "exp_grenadier_face.obj", "exp_grenadier_mortar.obj",
        "exp_grenadier_leg_lf.obj", "exp_grenadier_leg_lr.obj",
        "exp_grenadier_leg_rf.obj", "exp_grenadier_leg_rr.obj",
    ]
    load_unit(simple_parts(gren_parts), (-10.2, 1.5, 0.0), yaw_deg=200.0, outline_w=0.016)

    # --- FRONT ROW (y ~ -3.8..-2.2): Vanguard Elite & Light Mechs ---
    load_unit(
        simple_parts(["black_tesseron_body.obj", "black_tesseron_upper.obj", "black_tesseron_head.obj", "black_tesseron_weapon.obj", "black_tesseron_wheel.obj"]),
        (-6.8, -2.7, 0.0), yaw_deg=198.0, scale=1.066667, outline_w=0.015,
    )
    load_unit(
        simple_parts(["black_scyther_body.obj", "black_scyther_upper.obj", "black_scyther_head.obj"]),
        (-4.6, -3.2, 0.0), yaw_deg=192.0, scale=1.066667, outline_w=0.014,
    )
    load_unit(
        simple_parts(["exp_knight_base.obj", "exp_knight_torso.obj", "exp_knight_head.obj", "exp_knight_weapon.obj"]),
        (-2.3, -3.4, 0.0), yaw_deg=187.0, outline_w=0.014,
    )
    load_unit(
        simple_parts(["exp_hermit_body.obj", "exp_hermit_shell.obj", "exp_hermit_claw_l.obj", "exp_hermit_claw_r.obj", "exp_hermit_leg_lfront.obj", "exp_hermit_leg_lrear.obj", "exp_hermit_leg_rfront.obj", "exp_hermit_leg_rrear.obj"]),
        (-0.7, -3.7, 0.0), yaw_deg=185.0, outline_w=0.013,
    )
    load_unit(
        simple_parts(["exp_bayonet_body.obj", "exp_bayonet_shell.obj", "exp_bayonet_claw_l.obj", "exp_bayonet_claw_r.obj", "exp_bayonet_leg_lfront.obj", "exp_bayonet_leg_lrear.obj", "exp_bayonet_leg_rfront.obj", "exp_bayonet_leg_rrear.obj"]),
        (0.9, -3.7, 0.0), yaw_deg=175.0, outline_w=0.013,
    )
    load_unit(
        simple_parts(["exp_phoenix_base.obj", "exp_phoenix_wheel.obj", "exp_phoenix_torso.obj", "exp_phoenix_head.obj", "exp_phoenix_weapon.obj"]),
        (2.6, -3.4, 0.0), yaw_deg=173.0, outline_w=0.014,
    )
    load_unit(
        simple_parts(["marine_lancer_body.obj", "marine_lancer_upper.obj", "marine_lancer_head.obj", "marine_lancer_weapon_charge.obj"]),
        (4.8, -3.2, 0.0), yaw_deg=168.0, outline_w=0.014,
    )
    load_unit(
        simple_parts(["black_lancer_body.obj", "black_lancer_upper.obj", "black_lancer_head.obj", "black_lancer_weapon.obj"]),
        (6.8, -2.7, 0.0), yaw_deg=162.0, scale=1.066667, outline_w=0.014,
    )
    load_unit(
        simple_parts(["exp_pit_truck_tracks.obj", "exp_pit_truck_cab.obj", "exp_pit_truck_scoop.obj", "exp_pit_truck_hopper.obj", "exp_pit_truck_hydraulics.obj"]),
        (9.1, -2.1, 0.0), yaw_deg=155.0, outline_w=0.014,
    )

    # --- TACTICAL SLATE FLOOR WITH SUBTLE PROCEDURAL GRID + HORIZON FADE ---
    bpy.ops.mesh.primitive_plane_add(size=120.0, location=(0.0, 5.0, -0.002))
    floor = bpy.context.object
    floor.name = "TacticalFloor"
    fmat = bpy.data.materials.new("TacticalFloorMat")
    fmat.use_nodes = True
    nt = fmat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.94
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.04

    texcoord = nt.nodes.new("ShaderNodeTexCoord")
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.0
    brick.inputs["Scale"].default_value = 1.0
    brick.inputs["Brick Width"].default_value = 1.0
    brick.inputs["Row Height"].default_value = 1.0
    brick.inputs["Mortar Size"].default_value = 0.028
    brick.inputs["Mortar Smooth"].default_value = 0.0
    # Dark slate tile + crisp subtle tactical grid line
    c_tile = (pr.srgb_to_lin(0.115), pr.srgb_to_lin(0.145), pr.srgb_to_lin(0.195), 1.0)
    c_grid = (pr.srgb_to_lin(0.175), pr.srgb_to_lin(0.225), pr.srgb_to_lin(0.295), 1.0)
    c_horizon = (pr.srgb_to_lin(0.071), pr.srgb_to_lin(0.090), pr.srgb_to_lin(0.129), 1.0)
    brick.inputs["Color1"].default_value = c_tile
    brick.inputs["Color2"].default_value = c_tile
    brick.inputs["Mortar"].default_value = c_grid
    nt.links.new(texcoord.outputs["Object"], brick.inputs["Vector"])

    # Distance-based fade into horizon color
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(texcoord.outputs["Object"], sep.inputs["Vector"])
    vec_math = nt.nodes.new("ShaderNodeVectorMath")
    vec_math.operation = "LENGTH"
    nt.links.new(texcoord.outputs["Object"], vec_math.inputs[0])
    map_r = nt.nodes.new("ShaderNodeMapRange")
    map_r.inputs["From Min"].default_value = 16.0
    map_r.inputs["From Max"].default_value = 34.0
    nt.links.new(vec_math.outputs["Value"], map_r.inputs["Value"])
    mix_col = nt.nodes.new("ShaderNodeMix")
    mix_col.data_type = "RGBA"
    nt.links.new(map_r.outputs["Result"], mix_col.inputs["Factor"])
    nt.links.new(brick.outputs["Color"], mix_col.inputs["A"])
    mix_col.inputs["B"].default_value = c_horizon
    nt.links.new(mix_col.outputs["Result"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    floor.data.materials.append(fmat)

    # --- THREE-POINT STUDIO LIGHTING ---
    def add_sun(name: str, rot_deg: tuple[float, float, float], energy: float, color=(1.0, 1.0, 1.0), angle_deg: float = 12.0):
        ld = bpy.data.lights.new(name, type="SUN")
        ld.energy = energy
        ld.color = color
        ld.angle = math.radians(angle_deg)
        lo = bpy.data.objects.new(name, ld)
        scene.collection.objects.link(lo)
        lo.rotation_euler = tuple(math.radians(a) for a in rot_deg)

    # Warm-white key from upper-front-left, cool slate fill from front-right, cyan rim from rear
    add_sun("Key", (46.0, 14.0, -34.0), 3.1, (1.0, 0.985, 0.96), 10.0)
    add_sun("Fill", (60.0, -18.0, 140.0), 1.45, (0.86, 0.93, 1.0), 22.0)
    add_sun("Rim", (-55.0, 0.0, 180.0), 1.65, (0.55, 0.85, 1.0), 16.0)

    # --- PERSPECTIVE HERO CAMERA (1280 x 720) ---
    cam_data = bpy.data.cameras.new("ParadeCam")
    cam_data.type = "PERSP"
    cam_data.lens = 40.0
    cam = bpy.data.objects.new("ParadeCam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.location = Vector((0.0, -31.8, 16.8))
    pr.look_at(cam, Vector((0.0, 3.0, 3.15)))

    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.film_transparent = False
    scene.render.filepath = str(OUT / "workshop_preview_raw.png")
    bpy.ops.render.render(write_still=True)


def compose_cover() -> None:
    from PIL import Image, ImageDraw, ImageFont

    raw_path = OUT / "workshop_preview_raw.png"
    out_path = OUT / "Preview.png"
    base = Image.open(raw_path).convert("RGBA")
    W, H = base.size

    # Top dark-navy gradient scrim keeping colossi readable under clean title text
    scrim = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    px = scrim.load()
    scrim_h = 138
    for y in range(scrim_h):
        t = y / scrim_h
        alpha = int(232 * ((1.0 - t) ** 1.35))
        for x in range(W):
            px[x, y] = (18, 23, 33, alpha)
    base = Image.alpha_composite(base, scrim)

    draw = ImageDraw.Draw(base)

    def font(size: int, bold: bool = True):
        paths = (
            [
                "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
            ]
            if bold
            else [
                "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
            ]
        )
        for p in paths:
            if Path(p).exists():
                return ImageFont.truetype(p, size)
        return ImageFont.load_default()

    title = "GWD5 IsoRim Compatibility"
    subtitle = "3D Models for Glitterworld Destroyer 5 & Expansion  ·  131 Models  ·  IsoRim 1.7"

    f_title = font(42, bold=True)
    f_sub = font(19, bold=False)

    tb = draw.textbbox((0, 0), title, font=f_title)
    tw = tb[2] - tb[0]
    draw.text(((W - tw) // 2, 16), title, font=f_title, fill=(246, 249, 252, 255))

    sb = draw.textbbox((0, 0), subtitle, font=f_sub)
    sw = sb[2] - sb[0]
    draw.text(((W - sw) // 2, 68), subtitle, font=f_sub, fill=(108, 196, 216, 255))

    # Crisp cyan divider matching Better IsoRim MechModel
    draw.line([(28, 102), (W - 28, 102)], fill=(91, 181, 201, 235), width=2)

    rgb = base.convert("RGB")
    rgb.save(out_path, format="PNG", optimize=True)
    size_bytes = out_path.stat().st_size
    if size_bytes > 950_000:
        # Quantize only if needed to guarantee safely below Steam's 1 MB limit
        q = rgb.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.FLOYDSTEINBERG)
        q.save(out_path, format="PNG", optimize=True)
        size_bytes = out_path.stat().st_size
    print(f"PREVIEW_SAVED={out_path} ({W}x{H}, {size_bytes:,} bytes)")


if __name__ == "__main__":
    if "--compose" in sys.argv:
        compose_cover()
    else:
        render_diorama()
