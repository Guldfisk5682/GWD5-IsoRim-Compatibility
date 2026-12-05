"""Emit ivory-white player Exostrider OBJ/MTL variants from locked Batch 9 geometry."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
MODELS = ROOT / "Models"

PLAYER_HULL_HEADER = "# Batch 11 / ivory-white player GWD5 Exostrider"

PLAYER_HULL_BASE_MATS = [
    ("exo_armor", "0.933 0.933 0.922"),
    ("exo_edge", "0.847 0.851 0.839"),
    ("exo_high", "0.976 0.976 0.969"),
    ("exo_dark", "0.184 0.196 0.212"),
    ("exo_steel", "0.345 0.361 0.384"),
    ("exo_recess", "0.106 0.118 0.133"),
    ("exo_lens", "0.067 0.075 0.086"),
    ("exo_glint", "0.482 0.506 0.522"),
]

PLAYER_HULL_WOUNDED_EXTRA = [
    ("exo_rust", "0.455 0.376 0.302"),
    ("exo_scorch", "0.318 0.278 0.243"),
]

PLAYER_THERMAL = [("glow_thermal", "0.880 0.220 0.140")]

PLAYER_CHARGE_MATS = [
    ("exo_armor", "0.933 0.933 0.922"),
    ("exo_high", "0.976 0.976 0.969"),
    ("exo_dark", "0.184 0.196 0.212"),
    ("exo_steel", "0.345 0.361 0.384"),
    ("exo_recess", "0.106 0.118 0.133"),
    ("exo_bronze", "0.557 0.498 0.431"),
    ("exo_bronze_dark", "0.447 0.392 0.337"),
]


def format_mtl(header: str, materials: list[tuple[str, str]]) -> str:
    lines = [header]
    for name, kd in materials:
        lines.append(f"newmtl {name}")
        lines.append(f"Kd {kd}")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def emit_variant(src_obj_name: str, dst_stem: str, materials: list[tuple[str, str]]) -> None:
    src_path = MODELS / src_obj_name
    dst_obj_path = MODELS / f"{dst_stem}.obj"
    dst_mtl_name = f"{dst_stem}.mtl"
    dst_mtl_path = MODELS / dst_mtl_name

    src_lines = src_path.read_text(encoding="utf-8").splitlines()
    out_lines = []
    replaced_mtllib = False
    used_mats = set()

    for line in src_lines:
        if line.startswith("mtllib "):
            out_lines.append(f"mtllib {dst_mtl_name}")
            replaced_mtllib = True
        else:
            if line.startswith("usemtl "):
                used_mats.add(line.split(None, 1)[1].strip())
            out_lines.append(line)

    assert replaced_mtllib, f"{src_obj_name}: missing mtllib header"

    defined_mats = {name for name, _ in materials}
    missing = sorted(used_mats - defined_mats)
    assert not missing, f"{dst_stem}.obj references undefined materials in {dst_mtl_name}: {missing}"

    dst_mtl_path.write_text(format_mtl(PLAYER_HULL_HEADER, materials), encoding="utf-8")
    dst_obj_path.write_text("\n".join(out_lines) + "\n", encoding="utf-8")
    print(f"EMITTED {dst_obj_path.name} + {dst_mtl_path.name} (materials={len(used_mats)}/{len(defined_mats)})")


def main() -> None:
    emit_variant(
        "exostrider_hull.obj",
        "exp_exostrider_player_hull",
        PLAYER_HULL_BASE_MATS + PLAYER_THERMAL,
    )
    emit_variant(
        "exostrider_hull_wounded.obj",
        "exp_exostrider_player_hull_wounded",
        PLAYER_HULL_BASE_MATS + PLAYER_HULL_WOUNDED_EXTRA + PLAYER_THERMAL,
    )
    emit_variant(
        "exostrider_cannon_charge.obj",
        "exp_exostrider_player_cannon_charge",
        PLAYER_CHARGE_MATS,
    )


if __name__ == "__main__":
    main()
