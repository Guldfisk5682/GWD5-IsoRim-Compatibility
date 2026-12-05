#!/usr/bin/env python3
"""Extract reference cards (Young 3-view, Ancient 3-view, R-Mask 3-view, Simulated Cyan Tint 3-view)
from GWD5 Base loose PNGs for modeling & Codex visual input."""
import argparse
import os
from PIL import Image, ImageDraw

GWD5_TEX = "/mnt/h/Steam/steamapps/workshop/content/294100/3550544871/Cont/Textures"


def load_rgba(rel_path):
    p = os.path.join(GWD5_TEX, rel_path + ".png")
    if os.path.isfile(p):
        return Image.open(p).convert("RGBA")
    return None


def simulate_tint(body, mask, tint_rgb=(64, 210, 235), strength=0.5):
    if body is None or mask is None:
        return body
    if mask.size != body.size:
        mask = mask.resize(body.size, Image.BILINEAR)
    out = body.copy()
    bp = body.load()
    mp = mask.load()
    op = out.load()
    w, h = body.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = bp[x, y]
            mr, _, _, ma = mp[x, y]
            if a > 0 and ma > 0 and mr > 0:
                t = strength * (mr / 255.0)
                op[x, y] = (
                    int(round(r * (1.0 - t) + tint_rgb[0] * t)),
                    int(round(g * (1.0 - t) + tint_rgb[1] * t)),
                    int(round(b * (1.0 - t) + tint_rgb[2] * t)),
                    a,
                )
    return out


def make_mech_card(title, young_tex, ancient_tex, mask_tex, out_path, cell=256):
    dirs = ["south", "east", "north", "west"]
    # Check if west differs from flipped east; include south, east, north (+ west if exists)
    present_dirs = []
    for d in ["south", "east", "north"]:
        if load_rgba(f"{young_tex}_{d}") is not None:
            present_dirs.append(d)
    if not present_dirs:
        raise FileNotFoundError(f"No directional textures found for {young_tex}")

    rows = []
    # Row 1: Young wild
    rows.append(("Young (0-99) Wild", [load_rgba(f"{young_tex}_{d}") for d in present_dirs], (66, 70, 78, 255)))
    # Row 2: Young + Simulated Cyan Faction Tint
    if mask_tex:
        masks = [load_rgba(f"{mask_tex}_{d}") for d in present_dirs]
        if any(m is not None for m in masks):
            tinted = [simulate_tint(b, m) for b, m in zip(rows[0][1], masks)]
            rows.append(("Controlled Cyan Tint (0.5x)", tinted, (66, 70, 78, 255)))
            rows.append(("Faction Paint Mask (R-Channel)", masks, (18, 20, 24, 255)))
    # Row 3: Ancient
    if ancient_tex:
        anc = [load_rgba(f"{ancient_tex}_{d}") for d in present_dirs]
        if any(a is not None for a in anc):
            rows.append(("Ancient (100+)", anc, (66, 70, 78, 255)))

    pad = 14
    header = 34
    row_lbl = 22
    W = pad + len(present_dirs) * (cell + pad)
    H = header + len(rows) * (cell + row_lbl + pad) + pad
    canvas = Image.new("RGBA", (W, H), (28, 32, 38, 255))
    draw = ImageDraw.Draw(canvas)
    draw.text((pad, 10), f"{title}  |  Columns: {', '.join(d.upper() for d in present_dirs)}", fill=(235, 240, 248, 255))

    for ri, (rname, imgs, bg) in enumerate(rows):
        y0 = header + ri * (cell + row_lbl + pad)
        draw.text((pad, y0 + 2), rname, fill=(165, 210, 255, 255))
        yb = y0 + row_lbl
        for ci, img in enumerate(imgs):
            x = pad + ci * (cell + pad)
            tile = Image.new("RGBA", (cell, cell), bg)
            if img is not None:
                im = img.resize((cell, cell), Image.LANCZOS)
                tile.alpha_composite(im)
            canvas.alpha_composite(tile, (x, yb))
            draw.text((x + 6, yb + 4), present_dirs[ci].upper(), fill=(210, 215, 225, 255))

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    canvas.convert("RGB").save(out_path)
    print("Saved mech card:", out_path, canvas.size)


def make_weapon_card(title, tex_rel, out_path, size=384):
    img = load_rgba(tex_rel)
    if img is None:
        raise FileNotFoundError(f"Weapon texture not found: {tex_rel}")
    pad = 16
    header = 34
    W = size + pad * 2
    H = size + header + pad * 2
    canvas = Image.new("RGBA", (W, H), (28, 32, 38, 255))
    draw = ImageDraw.Draw(canvas)
    draw.text((pad, 10), f"{title} ({img.size[0]}x{img.size[1]})", fill=(235, 240, 248, 255))
    tile = Image.new("RGBA", (size, size), (66, 70, 78, 255))
    # Fit preserving aspect
    scale = min(size / img.size[0], size / img.size[1])
    nw, nh = int(round(img.size[0] * scale)), int(round(img.size[1] * scale))
    im = img.resize((nw, nh), Image.LANCZOS)
    tile.alpha_composite(im, ((size - nw) // 2, (size - nh) // 2))
    canvas.alpha_composite(tile, (pad, header))
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    canvas.convert("RGB").save(out_path)
    print("Saved weapon card:", out_path, canvas.size)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--kind", choices=["mech", "weapon"], required=True)
    ap.add_argument("--title", required=True)
    ap.add_argument("--tex", required=True)
    ap.add_argument("--ancient", default="")
    ap.add_argument("--mask", default="")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    if args.kind == "mech":
        make_mech_card(args.title, args.tex, args.ancient or None, args.mask or None, args.out)
    else:
        make_weapon_card(args.title, args.tex, args.out)
