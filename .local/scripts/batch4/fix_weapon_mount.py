"""Tuck Cataphract Centipede mounted FY/SR weapons inward and add a fused inner mount collar."""
import copy
import hashlib
import itertools
import json
import math
import shutil
import sys
from pathlib import Path

sys.dont_write_bytecode = True

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
import build_cataphract_centipede as B


def read_obj_raw(path: Path):
    vv, ff, mm = [], [], []
    mat = None
    for line in path.read_text(encoding="utf-8").splitlines():
        t = line.split()
        if not t:
            continue
        if t[0] == "v":
            x, z, ny = map(float, t[1:4])
            vv.append(Vector((x, -ny, z)))
        elif t[0] == "usemtl":
            mat = t[1]
        elif t[0] == "f":
            ff.append(tuple(int(q.split("/")[0]) - 1 for q in t[1:]))
            mm.append(mat)
    return vv, ff, mm


def check_bvh(mf: dict, equip: str) -> tuple[int, int]:
    parts = [dict(model=mf["body"], motion="root")] + [
        p for p in mf["parts"] if not p.get("weapon") or p["weapon"] == equip
    ]
    loaded = {p["model"]: read_obj_raw(ROOT / p["model"]) for p in parts}
    checks = 0
    overlaps = 0
    for yaw, recoil, slide in itertools.product(
        range(0, 360, 15), (0.0, 0.10, 0.25, 0.40, 0.50), (-0.04, 0.0, 0.04)
    ):
        transforms = {}
        meshes = []
        for p in parts:
            vv, ff, _ = loaded[p["model"]]
            stem = Path(p["model"]).stem
            own = Matrix.Identity(4)
            if p["motion"] == "upper":
                own = Matrix.Rotation(math.radians(yaw), 4, "Z")
            elif p["motion"] == "weapon":
                own = Matrix.Translation(Vector((slide, -recoil, 0.0)))
            mat = transforms.get(p.get("parent"), Matrix.Identity(4)) @ own
            transforms[stem] = mat
            meshes.append((stem, BVHTree.FromPolygons([mat @ v for v in vv], ff, all_triangles=True, epsilon=0.0)))
        checks += len(meshes) * (len(meshes) - 1) // 2
        for (_, aa), (_, bb) in itertools.combinations(meshes, 2):
            if aa.overlap(bb):
                overlaps += 1
    return checks, overlaps


def rebuild_mounted_weapon(kind: str, shift_x: float, mats: dict) -> dict:
    """Import mounted weapon OBJ, shift inward along -X, and boolean-fuse a dark mount collar."""
    obj_name = f"cataphract_centipede_weapon_{kind}"
    src_obj = ROOT / "Models" / f"{obj_name}.obj"

    bpy.ops.object.select_all(action="DESELECT")
    bpy.ops.wm.obj_import(filepath=str(src_obj))
    gun = bpy.context.selected_objects[0]
    gun.name = obj_name
    gun.data.transform(gun.matrix_world)
    gun.matrix_world = Matrix.Identity(4)
    for slot in gun.material_slots:
        if slot.material:
            mname = slot.material.name.split(".")[0]
            slot.material = mats[mname]

    # Shift inward along -X so the flank weapon sits close to the white shoulder armor
    for v in gun.data.vertices:
        v.co.x += shift_x

    # Add a beveled dark-steel inner mounting hub spanning X=[0.774, 0.855] at Y=0.22, Z=0.87
    # Body wall at Z=[0.74, 1.00] is X<=0.733 (Seg2<=0.708, Seg3<=0.648), so X>=0.774 leaves
    # >0.041m clearance even under -0.04 lateral stress slide while visually seating into the shoulder rim (0.752).
    collar_mat = f"cataphract_{kind}"
    s = B.Surface(collar_mat)
    B.cylinder(
        s,
        (0.815, 0.21, 0.87),
        (1.0, 0.0, 0.0),
        0.082,
        0.105,
        [
            (-0.50, 0.84, "dark"),
            (-0.36, 0.96, "dark"),
            (0.20, 1.04, "steel"),
            (0.50, 1.04, "dark"),
        ],
        n=10,
    )
    hub = s.object(f"{obj_name}_hub", mats)

    # Boolean union hub into gun so zero self-intersections remain
    union_shape = B.solid(gun) + B.solid(hub)
    bpy.data.objects.remove(hub, do_unlink=True)
    B.assign(gun, union_shape)

    stat = B.finalize_and_validate(gun, clamp_ground=False)
    gun.data.calc_loop_triangles()
    stat["zero_area_faces"] = sum(t.area < 1e-10 for t in gun.data.loop_triangles)
    assert stat["non_manifold_edges"] == 0 and stat["zero_area_faces"] == 0 and stat["volume"] > 0, stat

    # Check exported self-intersections via BVHTree
    stage = HERE / "exports/mount_fix"
    stage.mkdir(parents=True, exist_ok=True)
    out_obj = stage / f"{obj_name}.obj"
    B.export_obj_clean(gun, str(out_obj), B.MTL)
    shutil.copyfile(out_obj, src_obj)

    vv, ff, _ = read_obj_raw(src_obj)
    bvh = BVHTree.FromPolygons(vv, ff, all_triangles=True, epsilon=0.0)
    self_x = {tuple(sorted((a, b))) for a, b in bvh.overlap(bvh) if a != b and not (set(ff[a]) & set(ff[b]))}
    assert not self_x, (obj_name, "self_intersections", list(self_x)[:5])

    print(
        f"REBUILT {obj_name}: tris={stat['triangles']}, "
        f"X=[{min(v.x for v in vv):.3f}, {max(v.x for v in vv):.3f}], self_x={len(self_x)}",
        flush=True,
    )
    return stat


def main() -> None:
    B.clear_scene()
    mats = B.make_materials(B.PALETTE)

    # Original min_x: fy=0.89505 -> shift -0.105 (main receiver ~0.790, hub inner=0.774)
    # Original min_x: sr=0.90655 -> shift -0.117 (main receiver ~0.790, hub inner=0.774)
    st_fy = rebuild_mounted_weapon("fy", -0.105, mats)
    st_sr = rebuild_mounted_weapon("sr", -0.117, mats)

    mf = json.loads((HERE / "manifest_cataphract_centipede.json").read_text())
    stats_by_name = {s["name"]: s for s in mf["stats"]}
    stats_by_name[st_fy["name"]] = st_fy
    stats_by_name[st_sr["name"]] = st_sr
    mf["stats"] = [stats_by_name[s["name"]] for s in mf["stats"]]

    for p in mf["parts"]:
        if p.get("motion") == "weapon":
            p["pivot"] = [0.92, 0.87, 0.2]

    base_tris = sum(s["triangles"] for s in mf["stats"] if "_weapon_" not in s["name"])
    mf["equipped_triangles"] = {
        "FY": base_tris + st_fy["triangles"],
        "SR": base_tris + st_sr["triangles"],
    }
    mf["total_triangles"] = max(mf["equipped_triangles"].values())
    assert mf["total_triangles"] <= 5500, mf["equipped_triangles"]
    B.save_manifest(str(HERE / "manifest_cataphract_centipede.json"), mf)

    for eq in ("CataphractCentipede_FY", "CataphractCentipede_SR"):
        checks, overlaps = check_bvh(mf, eq)
        print(f"BVH {eq}: pair_checks={checks}, overlap_poses={overlaps}", flush=True)
        assert overlaps == 0, (eq, overlaps)

    print("MOUNT_FIX_PASS", mf["equipped_triangles"], flush=True)


if __name__ == "__main__":
    main()
