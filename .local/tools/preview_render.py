"""IsoRim-accurate multi-view preview renderer (Blender 4.5+ Cycles CPU headless).

Simulates:
- Api 69 smooth shading with 70 deg crease angle (SmoothFigures.cs)
- Inverted-hull dark outline (Model.hull, camera-ray only so zero fake self-shadow)
- 0-99 yr clean young look, 100+ yr IsoRim ObjLoader.Weathered look, and player faction tinting
- Standard orthographic & isometric views + head close-up + underbelly check + in-game zoom check

Usage:
  blender -b --python tools/preview_render.py -- --manifest <manifest.json> --out <out_dir>
"""
import os
import sys
import json
import math
import argparse
import shutil
from itertools import combinations
import bpy
import bmesh
from mathutils import Matrix, Vector


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--samples", type=int, default=16)
    ap.add_argument("--res", type=int, default=512)
    ap.add_argument("--only", default="", help="Comma-separated output stems; empty renders every standard view")
    return ap.parse_args(argv)


def srgb_to_lin(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def parse_mtl(mtl_path: str) -> dict:
    colors = {}
    if not os.path.exists(mtl_path):
        return colors
    cur = None
    with open(mtl_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line.startswith("newmtl "):
                cur = line.split()[1]
            elif line.startswith("Kd ") and cur:
                r, g, b = map(float, line.split()[1:4])
                colors[cur] = (r, g, b)
    return colors


# Exact replica of IsoRim ObjLoader.Weathered noise for 100+ yr preview
def _hash01(x: int, y: int, z: int) -> float:
    h = ((x * 374761393) + (y * 668265263) + (z * 1274126177)) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    h = (h ^ (h >> 16)) & 0xFFFFFFFF
    return (h & 0xFFFFFF) / 16777215.0


def _blotch(px: float, py: float, pz: float) -> float:
    fx, fy, fz = math.floor(px), math.floor(py), math.floor(pz)
    tx, ty, tz = px - fx, py - fy, pz - fz
    tx = tx * tx * (3.0 - 2.0 * tx)
    ty = ty * ty * (3.0 - 2.0 * ty)
    tz = tz * tz * (3.0 - 2.0 * tz)
    v = 0.0
    for dz in (0, 1):
        for dy in (0, 1):
            for dx in (0, 1):
                w = (tx if dx else 1.0 - tx) * (ty if dy else 1.0 - ty) * (tz if dz else 1.0 - tz)
                v += w * _hash01(fx + dx, fy + dy, fz + dz)
    return v


def weathered_color(rgb, center_isorim):
    r, g, b = rgb
    cx, cy, cz = center_isorim
    rust = max(0.0, min(1.0, (_blotch(cx * 5.5, cy * 5.5, cz * 5.5) - 0.72) * 4.0))
    grime = _blotch(cx * 13.0 + 7.1, cy * 13.0 + 3.3, cz * 13.0 + 1.9)
    lum = r * 0.3 + g * 0.59 + b * 0.11
    dull = 0.16
    shade = 0.86 + 0.07 * grime
    wr = (r * (1 - dull) + lum * dull) * shade
    wg = (g * (1 - dull) + lum * 0.95 * dull) * shade
    wb = (b * (1 - dull) + lum * 0.86 * dull) * shade
    rust_r = (0.42 * (1 - grime) + 0.27 * grime) * (0.7 + 0.4 * lum)
    rust_g = (0.24 * (1 - grime) + 0.16 * grime) * (0.7 + 0.4 * lum)
    rust_b = (0.13 * (1 - grime) + 0.10 * grime) * (0.7 + 0.4 * lum)
    rr = wr * 0.62 * 0.4 + rust_r * 0.6
    rg = wg * 0.62 * 0.4 + rust_g * 0.6
    rb = wb * 0.62 * 0.4 + rust_b * 0.6
    t = rust * 0.45
    return (wr * (1 - t) + rr * t, wg * (1 - t) + rg * t, wb * (1 - t) + rb * t)


def make_outline_material(thickness_color=(0.018, 0.018, 0.018)):
    mat = bpy.data.materials.new(name="_isorim_outline")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()
    out_n = nodes.new("ShaderNodeOutputMaterial")
    mix_cam = nodes.new("ShaderNodeMixShader")
    mix_bf = nodes.new("ShaderNodeMixShader")
    trans_n = nodes.new("ShaderNodeBsdfTransparent")
    em_n = nodes.new("ShaderNodeEmission")
    em_n.inputs["Color"].default_value = (*thickness_color, 1.0)
    geom_n = nodes.new("ShaderNodeNewGeometry")
    lp_n = nodes.new("ShaderNodeLightPath")
    links.new(geom_n.outputs["Backfacing"], mix_bf.inputs["Fac"])
    links.new(em_n.outputs[0], mix_bf.inputs[1])
    links.new(trans_n.outputs[0], mix_bf.inputs[2])
    links.new(lp_n.outputs["Is Camera Ray"], mix_cam.inputs["Fac"])
    links.new(trans_n.outputs[0], mix_cam.inputs[1])
    links.new(mix_bf.outputs[0], mix_cam.inputs[2])
    links.new(mix_cam.outputs[0], out_n.inputs[0])
    return mat


def isorim_outline(obj, material, width=0.03):
    """Closed outward inverted hull, matching ObjLoader.BuildHull / ShortestMitre.

    A negative Solidify offsets a concave wheel socket into its armor and can
    show black flecks through the front. Keep the real surface untouched and
    expand a separate, reversed shell into the exterior instead.
    """
    mesh = obj.data
    mesh.calc_loop_triangles()
    normal_to_world=obj.matrix_world.to_3x3().inverted().transposed()
    normal_to_local=normal_to_world.inverted()
    normals = [[] for _ in mesh.vertices]
    for tri in mesh.loop_triangles:
        for vi in tri.vertices:
            n = tri.normal.copy()
            if (obj.matrix_world @ mesh.vertices[vi].co).z < 0.001:
                world_normal=normal_to_world @ n
                world_normal.z = 0.0
                if world_normal.length_squared < 0.01:
                    continue
                n=normal_to_local @ world_normal.normalized()
                n.normalize()
            if not any(n.dot(other) > 0.999 for other in normals[vi]):
                normals[vi].append(n)

    verts = []
    for v, nn in zip(mesh.vertices, normals):
        candidates = list(nn)
        for a, b in combinations(nn, 2):
            ab = a.dot(b)
            if -0.9999 < ab < 0.9999:
                candidates.append((a+b)/(1.0+ab))
        for a, b, c in combinations(nn, 3):
            matrix = Matrix((a, b, c))
            if matrix.determinant()**2 > 1e-5:
                candidates.append(matrix.inverted() @ Vector((1, 1, 1)))
        feasible = [d for d in candidates if all(d.dot(n) >= 0.999 for n in nn)]
        if feasible:
            offset = min(feasible, key=lambda d: d.length_squared)
        else:
            offset = sum(nn, Vector())
            offset = offset.normalized() if offset.length_squared >= 1e-6 else Vector()
        if offset.length > 1.5:
            offset = offset.normalized()*1.5
        verts.append(v.co + offset*width)

    hull_mesh = bpy.data.meshes.new(obj.name + "_outline")
    hull_mesh.from_pydata(verts, [], [tuple(reversed(p.vertices)) for p in mesh.polygons])
    hull_mesh.materials.append(material)
    hull = bpy.data.objects.new(hull_mesh.name, hull_mesh)
    bpy.context.collection.objects.link(hull)
    hull.matrix_world = obj.matrix_world.copy()


def make_flat_bsdf(name: str, rgb: tuple[float, float, float]):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    if name.lower().startswith(('glow','flame','ember')):
        mat.node_tree.nodes.clear()
        out=mat.node_tree.nodes.new('ShaderNodeOutputMaterial')
        em=mat.node_tree.nodes.new('ShaderNodeEmission')
        em.inputs['Color'].default_value=(*(srgb_to_lin(c) for c in rgb),1)
        mat.node_tree.links.new(em.outputs[0],out.inputs[0])
        return mat
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (
        srgb_to_lin(rgb[0]),
        srgb_to_lin(rgb[1]),
        srgb_to_lin(rgb[2]),
        1.0,
    )
    bsdf.inputs["Roughness"].default_value = 0.88
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.08
    return mat


def make_vcol_bsdf(name: str):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.88
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.08
    vc = nt.nodes.new("ShaderNodeVertexColor")
    vc.layer_name = "WeatheredCol"
    nt.links.new(vc.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


def build_scene(manifest: dict, mode: str, faction_rgb=None):
    """mode: 'young' | 'faction' | 'old'"""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    model_dir = manifest["model_dir"]
    mtl_path = os.path.join(model_dir, manifest["mtl"])
    palette = parse_mtl(mtl_path)
    faction_mats = set(m.lower() for m in manifest.get("factionMaterials", []))
    smooth = manifest.get("smoothShading", True)

    # Effective palette for young/faction modes
    eff_palette = dict(palette)
    if mode == "faction" and faction_rgb and faction_mats:
        base_col = (0.86, 0.86, 0.84)
        for fn in manifest.get("factionMaterials", []):
            if fn in palette:
                base_col = palette[fn]
                break
        mixed = tuple(base_col[i] * 0.5 + faction_rgb[i] * 0.5 for i in range(3))
        for k in list(eff_palette.keys()):
            if k.lower() in faction_mats:
                eff_palette[k] = mixed

    bl_mats = {k: make_flat_bsdf(k, v) for k, v in eff_palette.items()}
    # Optional authoring preview properties, e.g. a curved glossy black sensor.
    # Absent for existing packs, whose rendering stays unchanged.
    for name, properties in manifest.get('preview', {}).get('material_properties', {}).items():
        if name in bl_mats:
            bsdf = bl_mats[name].node_tree.nodes.get('Principled BSDF')
            for key, value in properties.items():
                bsdf.inputs[key].default_value = value
    vcol_mat = make_vcol_bsdf("_weathered_vcol") if mode == "old" else None
    outline_mat = make_outline_material()

    part_files = [manifest["body"]] + [p["model"] for p in manifest.get("parts", [])]
    objs = []
    weapon_objs = []
    weapon_names = set(
        os.path.basename(p["model"])
        for p in manifest.get("parts", [])
        if p.get("motion") in ("weapon", "turret")
    )

    for rel in part_files:
        fp = os.path.join(model_dir, os.path.basename(rel))
        if not os.path.exists(fp):
            fp = rel
        bpy.ops.wm.obj_import(filepath=fp)
        for o in bpy.context.selected_objects:
            o.name = os.path.splitext(os.path.basename(fp))[0]
            bm = bmesh.new()
            bm.from_mesh(o.data)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            bm.to_mesh(o.data)
            bm.free()

            # Map original material slot names
            slot_names = [
                (slot.material.name.split(".")[0] if slot.material else "")
                for slot in o.material_slots
            ]

            if mode == "old":
                # Bake exact IsoRim Weathered vertex colors per triangle
                if not o.data.color_attributes:
                    o.data.color_attributes.new("WeatheredCol", 'BYTE_COLOR', 'CORNER')
                col_attr = o.data.color_attributes["WeatheredCol"]
                for poly in o.data.polygons:
                    mname = slot_names[poly.material_index] if poly.material_index < len(slot_names) else ""
                    base_rgb = palette.get(mname, (0.8, 0.8, 0.8))
                    if mname.lower() in faction_mats or mname.lower().startswith(("glow", "flame", "ember")):
                        final_rgb = base_rgb
                    else:
                        c = poly.center
                        # Blender (x, y_north, z_up) -> IsoRim (x, z_up, y_north)
                        final_rgb = weathered_color(base_rgb, (c.x, c.z, c.y))
                    lin = (srgb_to_lin(final_rgb[0]), srgb_to_lin(final_rgb[1]), srgb_to_lin(final_rgb[2]), 1.0)
                    for li in poly.loop_indices:
                        col_attr.data[li].color = lin
                original_indices=[p.material_index for p in o.data.polygons]
                o.data.materials.clear()
                o.data.materials.append(vcol_mat)
                glow_slots={}
                for name in slot_names:
                    if name.lower().startswith(('glow','flame','ember')) and name in bl_mats and name not in glow_slots:
                        glow_slots[name]=len(o.data.materials); o.data.materials.append(bl_mats[name])
                for poly,old_index in zip(o.data.polygons,original_indices):
                    poly.material_index = glow_slots.get(slot_names[old_index],0)
            else:
                for slot in o.material_slots:
                    if slot.material:
                        base = slot.material.name.split(".")[0]
                        if base in bl_mats:
                            slot.material = bl_mats[base]

            for poly in o.data.polygons:
                poly.use_smooth = smooth

            # Match IsoRim SmoothFigures 70 deg crease angle via Edge Split modifier BEFORE Solidify?
            # Wait: Solidify needs welded mesh for clean outline, so apply EdgeSplit ONLY on surface?
            # In Blender 4.5, EDGE_SPLIT after SOLIDIFY splits sharp edges visually while keeping outline clean!
            if manifest.get("preview", {}).get("outline_mode") == "isorim":
                isorim_outline(o, outline_mat)
            else:
                o.data.materials.append(outline_mat)
                smod = o.modifiers.new(name="Outline", type='SOLIDIFY')
                smod.thickness = -0.022
                smod.offset = 1.0
                smod.use_flip_normals = True
                smod.material_offset = len(o.data.materials) - 1

            if smooth:
                emod = o.modifiers.new(name="Crease70", type='EDGE_SPLIT')
                emod.split_angle = math.radians(70.0)
                emod.use_edge_angle = True

            objs.append(o)
            if os.path.basename(fp) in weapon_names:
                weapon_objs.append(o)

    # Lighting & camera
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 2
    scene.cycles.diffuse_bounces = 1
    scene.cycles.glossy_bounces = 0
    scene.cycles.transmission_bounces = 0
    scene.cycles.transparent_max_bounces = 32
    scene.view_settings.view_transform = 'Standard'

    world = bpy.data.worlds.new("World")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.20, 0.23, 0.24, 1.0)
    bg.inputs["Strength"].default_value = 0.9

    def add_sun(name, rot_deg, energy):
        ldata = bpy.data.lights.new(name, type='SUN')
        ldata.energy = energy
        lobj = bpy.data.objects.new(name, ldata)
        scene.collection.objects.link(lobj)
        lobj.rotation_euler = tuple(math.radians(a) for a in rot_deg)

    add_sun("Key", (42, 18, -38), 2.7)
    add_sun("Fill", (65, -20, 145), 1.35)
    add_sun("Under", (145, 0, 20), 0.75)

    cam_data = bpy.data.cameras.new("Cam")
    cam_data.type = 'ORTHO'
    cam = bpy.data.objects.new("Cam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam

    mins = Vector((1e9, 1e9, 1e9))
    maxs = Vector((-1e9, -1e9, -1e9))
    for o in objs:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            mins.x = min(mins.x, w.x); mins.y = min(mins.y, w.y); mins.z = min(mins.z, w.z)
            maxs.x = max(maxs.x, w.x); maxs.y = max(maxs.y, w.y); maxs.z = max(maxs.z, w.z)
    center = (mins + maxs) * 0.5
    return scene, cam, cam_data, center, mins, maxs, weapon_objs


def look_at(obj, target):
    obj.rotation_euler = (target - obj.location).to_track_quat('-Z', 'Y').to_euler()


def render_view(scene, cam, cam_data, loc, target, ortho_scale, out_path, res, samples, fit=True):
    cam.location = loc
    cam_data.ortho_scale = ortho_scale
    look_at(cam, target)
    if fit:
        bpy.context.view_layer.update()
        inverse=cam.matrix_world.inverted()
        projected=[inverse@(o.matrix_world@Vector(c)) for o in scene.objects if o.type=='MESH' for c in o.bound_box]
        if projected:
            # Keep every silhouette and antenna inside the same 5% safe margin.
            cam_data.ortho_scale=max(ortho_scale,2.10*max(max(abs(p.x),abs(p.y)) for p in projected))
    scene.render.resolution_x = res
    scene.render.resolution_y = res
    scene.cycles.samples = samples
    scene.render.filepath = out_path
    bpy.ops.render.render(write_still=True)


def main():
    args = parse_args()
    os.makedirs(args.out, exist_ok=True)
    with open(args.manifest, "r", encoding="utf-8") as f:
        manifest = json.load(f)
    only=set(args.only.split(',')) if args.only else set()

    # 1. Young (0-99 yr) comprehensive views
    scene, cam, cam_data, center, mins, maxs, weapon_objs = build_scene(manifest, "young")
    span = max(maxs.x - mins.x, maxs.y - mins.y, maxs.z - mins.z)
    iso_s = span * 1.18
    framing = manifest.get("preview", {})
    front_s = framing.get("front_ortho_scale", span * 0.88)
    head_target = Vector(framing.get("head_target", (0.0, maxs.y * 0.65, maxs.z * 0.52)))
    head_s = framing.get("head_ortho_scale", span * 0.56)

    views = [
        ("01_iso_front_right", Vector((3.2, 2.9, 2.35)), center, iso_s),
        ("02_iso_front_left",  Vector((-3.2, 2.9, 2.35)), center, iso_s),
        ("02b_iso_back_left",   Vector((-3.2, -2.9, 2.35)), center, iso_s),
        ("03_front",           Vector((0.0, 4.5, center.z)), center, front_s),
        ("04_side_right",      Vector((4.5, center.y, center.z)), center, span * 1.15),
        ("05_side_left",       Vector((-4.5, center.y, center.z)), center, span * 1.15),
        ("06_back",            Vector((0.0, -4.5, center.z)), center, front_s),
        ("07_top",             Vector((0.0, center.y - 0.01, 5.0)), center, span * 1.15),
        ("08_bottom_34",       Vector((2.6, 2.1, -1.55)), center, iso_s),
        ("09_head_closeup",    head_target+Vector((1.15, 2.65, .45)), head_target, head_s),
    ]
    for vname, loc, tgt, sc in views:
        if only and vname not in only: continue
        render_view(scene, cam, cam_data, loc, tgt, sc, os.path.join(args.out, f"{vname}.png"), args.res, args.samples,fit=vname!='09_head_closeup')

    # In-game play-zoom check (160x160 small frame like RimWorld zoom!)
    if not only or '10_ingame_zoom' in only: render_view(
        scene, cam, cam_data,
        Vector((3.2, 2.9, 2.35)), center, iso_s * 1.35,
        os.path.join(args.out, "10_ingame_zoom.png"), 180, args.samples,
    )

    # 2. Player controlled faction tint (vanilla Mechanitor sky-cyan mech colour, multi-angle!)
    scene, cam, cam_data, center, mins, maxs, _ = build_scene(manifest, "faction", faction_rgb=(0.08, 0.80, 0.98))
    faction_views = [
        ("11_player_faction_blue",       Vector((3.2, 2.9, 2.35)), center, iso_s),
        ("11b_player_faction_side_left", Vector((-4.5, center.y, center.z)), center, span * 1.15),
        ("11c_player_faction_top",       Vector((0.0, center.y - 0.01, 5.0)), center, span * 1.15),
        ("11d_player_faction_side_right", Vector((4.5, center.y, center.z)), center, span * 1.15),
        ("11e_player_faction_iso_left",  Vector((-3.2, 2.9, 2.35)), center, iso_s),
        ("11f_player_faction_front",     Vector((0.0, 4.5, center.z)), center, front_s),
        ("11g_player_faction_back",      Vector((0.0, -4.5, center.z)), center, front_s),
    ]
    for vname, loc, tgt, sc in faction_views:
        if only and vname not in only: continue
        render_view(scene, cam, cam_data, loc, tgt, sc, os.path.join(args.out, f"{vname}.png"), args.res, args.samples)

    # 3. Ancient 100+ yr weathered look
    scene, cam, cam_data, center, mins, maxs, _ = build_scene(manifest, "old")
    old_views=[('12_ancient_100plus',Vector((3.2,2.9,2.35)),iso_s),
               ('12b_ancient_south',Vector((0,4.5,center.z)),front_s),
               ('12c_ancient_east',Vector((4.5,center.y,center.z)),span*1.15),
               ('12d_ancient_north',Vector((0,-4.5,center.z)),front_s)]
    for name,loc,scale in old_views:
        if only and name not in only: continue
        render_view(scene,cam,cam_data,loc,center,scale,os.path.join(args.out,name+'.png'),args.res,args.samples)

    if manifest.get('centered_weapon') and (not only or '13_standalone_ground' in only):
        scene,cam,cam_data,center,mins,maxs,_=build_scene(manifest,'young')
        meshes=[o for o in scene.objects if o.type=='MESH']
        for o in meshes:
            o.rotation_euler.x=math.pi/2
            o.rotation_euler.z=math.radians(-18)
        bpy.context.view_layer.update()
        pts=[o.matrix_world@Vector(c) for o in meshes for c in o.bound_box]
        ground=min(p.z for p in pts)
        for o in meshes: o.location.z-=ground
        bpy.context.view_layer.update()
        pts=[o.matrix_world@Vector(c) for o in meshes for c in o.bound_box]
        mins=Vector(tuple(min(p[i] for p in pts) for i in range(3)))
        maxs=Vector(tuple(max(p[i] for p in pts) for i in range(3)))
        center=(mins+maxs)/2
        render_view(scene,cam,cam_data,center+Vector((2.8,-3.1,3.9)),center,
                    max(maxs-mins)*1.12,os.path.join(args.out,'13_standalone_ground.png'),args.res,args.samples)

    aliases={'south':'03_front','east':'04_side_right','north':'06_back',
             'iso_front_right':'01_iso_front_right','iso_back_left':'02b_iso_back_left',
             'head_closeup':'09_head_closeup','player_faction':'11_player_faction_blue',
             'ancient_100plus':'12_ancient_100plus'}
    for dst,src in aliases.items():
        p=os.path.join(args.out,src+'.png')
        if os.path.exists(p): shutil.copyfile(p,os.path.join(args.out,dst+'.png'))
    print("PREVIEW_RENDER_DONE")


if __name__ == "__main__":
    main()
