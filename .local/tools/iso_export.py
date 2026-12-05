"""Shared Blender 4.5+ mesh validation, OBJ/MTL export, and manifest helpers for IsoRim MechModel."""
import os
import json
import math
import bpy
import bmesh
from mathutils import Vector


def srgb_to_linear(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_materials(palette: dict) -> dict:
    """Create Blender Principled BSDF materials from an sRGB palette dict {name: (r,g,b)}."""
    mats = {}
    for name, rgb in palette.items():
        mat = bpy.data.materials.new(name=name)
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        r, g, b = rgb
        bsdf.inputs["Base Color"].default_value = (
            srgb_to_linear(r),
            srgb_to_linear(g),
            srgb_to_linear(b),
            1.0,
        )
        bsdf.inputs["Roughness"].default_value = 0.85
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = 0.1
        mats[name] = mat
    return mats


def write_mtl(path: str, palette: dict, textures: dict | None = None, comment: str = ""):
    """Write a clean IsoRim-compatible hand-formatted MTL file (sRGB Kd values)."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    textures = textures or {}
    lines = []
    if comment:
        for cl in comment.strip().splitlines():
            lines.append(f"# {cl}")
    for name, (r, g, b) in palette.items():
        lines.append(f"newmtl {name}")
        lines.append(f"Kd {r:.3f} {g:.3f} {b:.3f}")
        if name in textures:
            lines.append(f"map_Kd {textures[name]}")
        lines.append("")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines).rstrip() + "\n")


def finalize_and_validate(obj: bpy.types.Object, clamp_ground: bool = True) -> dict:
    """Ensure outward normals, clean manifold check, smooth shading flags, and compute stats."""
    mesh = obj.data
    bm = bmesh.new()
    bm.from_mesh(mesh)

    # Remove exact duplicate vertices & degenerate faces
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    deg = [f for f in bm.faces if f.calc_area() < 1e-9]
    if deg:
        bmesh.ops.delete(bm, geom=deg, context='FACES')

    if clamp_ground:
        for v in bm.verts:
            if v.co.z < 0.0:
                v.co.z = 0.0

    # Ensure outward normals
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    # Check manifold / signed volume
    non_manifold_edges = sum(1 for e in bm.edges if not e.is_manifold)
    bm_tri = bm.copy()
    bmesh.ops.triangulate(bm_tri, faces=bm_tri.faces)
    vol = bm_tri.calc_volume(signed=True)
    tri_count = len(bm_tri.faces)
    bm_tri.free()

    if vol < 0.0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
        vol = -vol

    bm.to_mesh(mesh)
    bm.free()
    mesh.update()

    for poly in mesh.polygons:
        poly.use_smooth = True

    xs = [v.co.x for v in mesh.vertices]
    ys = [v.co.y for v in mesh.vertices]
    zs = [v.co.z for v in mesh.vertices]
    bounds = {
        "x": [round(min(xs), 4), round(max(xs), 4)],
        "y_north": [round(min(ys), 4), round(max(ys), 4)],
        "z_up": [round(min(zs), 4), round(max(zs), 4)],
    } if xs else {}

    return {
        "name": obj.name,
        "triangles": tri_count,
        "non_manifold_edges": non_manifold_edges,
        "volume": round(vol, 5),
        "bounds_blender": bounds,
    }


def export_obj_clean(obj: bpy.types.Object, filepath: str, mtl_filename: str):
    """Export a single Blender object to triangulated OBJ referencing our hand-written MTL."""
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj

    # Export using Blender 4.5 built-in wm.obj_export (default Forward -Z, Up Y, scale 1 -> exact IsoRim axes!)
    bpy.ops.wm.obj_export(
        filepath=filepath,
        export_selected_objects=True,
        export_triangulated_mesh=True,
        export_normals=False,
        export_uv=True,
        export_materials=True,
        export_object_groups=False,
        export_material_groups=False,
        forward_axis='NEGATIVE_Z',
        up_axis='Y',
        global_scale=1.0,
    )

    # Remove Blender's auto-generated .mtl next to filepath and rewrite mtllib line cleanly
    auto_mtl = os.path.splitext(filepath)[0] + ".mtl"
    if os.path.exists(auto_mtl) and os.path.basename(auto_mtl) != mtl_filename:
        os.remove(auto_mtl)

    with open(filepath, "r", encoding="utf-8") as f:
        raw_lines = f.readlines()

    out_lines = [
        f"# IsoRim MechModel: {obj.name}\n",
        f"mtllib {mtl_filename}\n",
    ]
    for line in raw_lines:
        if line.startswith("#") or line.startswith("mtllib "):
            continue
        # Strip Blender's numeric suffixes (.001) on material names if any
        if line.startswith("usemtl "):
            mname = line.split()[1].split(".")[0]
            out_lines.append(f"usemtl {mname}\n")
        else:
            out_lines.append(line)

    with open(filepath, "w", encoding="utf-8") as f:
        f.writelines(out_lines)


def blender_to_isorim_pivot(pt: tuple[float, float, float]) -> list[float]:
    """Convert Blender (x_east, y_north, z_up) to IsoRim XML pivot (x_east, y_up, z_north)."""
    x, y, z = pt
    return [round(x, 4), round(z, 4), round(y, 4)]


def save_manifest(path: str, data: dict):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
