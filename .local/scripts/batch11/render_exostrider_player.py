"""Render ivory-white player Exostrider vs base Exostrider comparison sheet."""
import sys
sys.dont_write_bytecode = True
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / ".local/renders/batch11"


def render_all() -> None:
    import math
    import bpy
    from mathutils import Vector, Matrix

    sys.path[:0] = [str(ROOT / ".local/scripts/batch9"), str(ROOT / ".local/tools")]
    import preview_render as pr
    from kit_batch9 import MAIN_HEIGHT, MOUNTS

    OUT.mkdir(parents=True, exist_ok=True)

    def load(path: Path, at=(0, 0, 0), angle=0) -> None:
        pal = {}
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.startswith("mtllib "):
                pal.update(pr.parse_mtl(str(path.parent / line[7:].strip())))
        mats = {k: pr.make_flat_bsdf(k + "_b11exo", c) for k, c in pal.items()}
        bpy.ops.object.select_all(action="DESELECT")
        bpy.ops.wm.obj_import(filepath=str(path))
        for obj in list(bpy.context.selected_objects):
            obj.data.transform(obj.matrix_world)
            obj.matrix_world = Matrix.Identity(4)
            for slot in obj.material_slots:
                if slot.material:
                    slot.material = mats.get(slot.material.name.split(".")[0], slot.material)
            for poly in obj.data.polygons:
                poly.use_smooth = True
            obj.matrix_world = (
                Matrix.Translation(Vector(at))
                @ Matrix.Rotation(math.radians(angle), 4, "Z")
            )
            bpy.context.view_layer.update()
            pr.isorim_outline(obj, pr.make_outline_material(), 0.023)
            mod = obj.modifiers.new("Crease70", "EDGE_SPLIT")
            mod.split_angle = math.radians(70)

    def build_mounted(player: bool):
        stem = "exp_exostrider_player_hull" if player else "exostrider_hull"
        cfg = {
            "model_dir": str(ROOT / "Models"),
            "mtl": stem + ".mtl",
            "body": stem + ".obj",
            "parts": [],
            "smoothShading": True,
            "preview": {"outline_mode": "isorim"},
        }
        scene, cam, cam_data, *_ = pr.build_scene(cfg, "young")
        scene.render.film_transparent = True
        load(ROOT / "Models/exostrider_cannon_main.obj", (0, 0, MAIN_HEIGHT), -90)
        charge_obj = (
            "exp_exostrider_player_cannon_charge.obj"
            if player
            else "exostrider_cannon_charge.obj"
        )
        for key, pos in MOUNTS.items():
            fn = "exostrider_cannon_sub.obj" if key.startswith("sub") else charge_obj
            load(ROOT / "Models" / fn, pos, -90)
        return scene, cam, cam_data

    # Player intact mounted views: Top, Front, Side, Hero
    scene, cam, cam_data = build_mounted(player=True)
    views = {
        "player_top": ((0, -0.001, 25), (0, 0, 0), 12.4),
        "player_front": ((0, -25, 0), (0, 0, 2.5), 14.3),
        "player_side": ((25, 0, 0), (0, 0, 2.5), 14.3),
        "player_hero": ((16, -22, 17), (0, 0, 2.5), 14.3),
    }
    for name, (offset, target, span) in views.items():
        pr.render_view(
            scene,
            cam,
            cam_data,
            Vector(target) + Vector(offset),
            Vector(target),
            span,
            str(OUT / f"{name}.png"),
            800,
            16,
            fit=False,
        )

    # Base intact mounted Hero view for side-by-side tone check
    b_scene, b_cam, b_cam_data = build_mounted(player=False)
    pr.render_view(
        b_scene,
        b_cam,
        b_cam_data,
        Vector((0, 0, 2.5)) + Vector((16, -22, 17)),
        Vector((0, 0, 2.5)),
        14.3,
        str(OUT / "base_hero.png"),
        800,
        16,
        fit=False,
    )


def compose_sheet() -> None:
    from PIL import Image, ImageDraw, ImageFont

    src_2d = Path(
        "/mnt/h/Steam/steamapps/workshop/content/294100/3550578949/Cont/Textures/QCWF_Exostrider.png"
    )

    def load_font(size: int):
        for fp in (
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        ):
            if Path(fp).exists():
                return ImageFont.truetype(fp, size)
        return ImageFont.load_default()

    def paste_fit(canvas: Image.Image, img_path: Path, box: tuple[int, int, int, int], pad: int = 16) -> None:
        x0, y0, x1, y1 = box
        im = Image.open(img_path).convert("RGBA")
        w, h = x1 - x0 - pad * 2, y1 - y0 - pad * 2
        im.thumbnail((w, h), Image.Resampling.LANCZOS)
        px = x0 + (x1 - x0 - im.width) // 2
        py = y0 + (y1 - y0 - im.height) // 2
        canvas.alpha_composite(im, (px, py))

    W, H = 1920, 1280
    bg = (38, 43, 50, 255)
    card_bg = (49, 55, 64, 255)
    border = (86, 95, 108, 255)
    fg = (238, 241, 245, 255)
    muted = (176, 184, 196, 255)

    canvas = Image.new("RGBA", (W, H), bg)
    draw = ImageDraw.Draw(canvas)
    f_title = load_font(30)
    f_sub = load_font(18)
    f_lbl = load_font(20)

    draw.text((32, 22), "BATCH 11 / QCWF_ExostriderPlayer (Ivory-White Player Variant)", font=f_title, fill=fg)
    draw.text(
        (32, 62),
        "Reuses Batch 9 geometry + MK3expand ExostriderPlayerBase runtime hooks | 2D Sprite vs Player 3D & Base Comparison",
        font=f_sub,
        fill=muted,
    )

    cards = [
        ("2D SOURCE / QCWF_Exostrider.png", src_2d, (32, 108, 640, 672)),
        ("PLAYER 3D / TOP", OUT / "player_top.png", (656, 108, 1264, 672)),
        ("PLAYER 3D / FRONT", OUT / "player_front.png", (1280, 108, 1888, 672)),
        ("PLAYER 3D / SIDE", OUT / "player_side.png", (32, 692, 640, 1248)),
        ("PLAYER 3D / HERO (IVORY)", OUT / "player_hero.png", (656, 692, 1264, 1248)),
        ("BASE 3D / HERO (OLIVE MATTE)", OUT / "base_hero.png", (1280, 692, 1888, 1248)),
    ]

    for label, path, box in cards:
        x0, y0, x1, y1 = box
        draw.rounded_rectangle(box, radius=12, fill=card_bg, outline=border, width=2)
        draw.text((x0 + 18, y0 + 14), label, font=f_lbl, fill=fg)
        paste_fit(canvas, path, (x0, y0 + 44, x1, y1))

    out_path = OUT / "exostrider_player_comparison.png"
    canvas.convert("RGB").save(out_path)
    print(f"COMPOSED {out_path}")


if __name__ == "__main__":
    if "--compose" in sys.argv:
        compose_sheet()
    else:
        render_all()
