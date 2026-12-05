import json
import bpy, bmesh, math, os
from mathutils import Vector

REPO = "/home/txc_king/dev/GWD5-IsoRim-Compatability"
GWD5 = "/mnt/h/Steam/steamapps/workshop/content/294100/3550544871"
ISORIM = "/mnt/h/Steam/steamapps/workshop/content/294100/3819577715"
OUT_DIR = "/home/txc_king/.gemini/antigravity/brain/28460f45-bf5b-4d07-8400-158934647fe8/gwd5_batch9_preview"
os.makedirs(OUT_DIR, exist_ok=True)

meta = json.load(open(os.path.join(OUT_DIR, "meta.json")))
avg = tuple(meta["avg"])
pp_path = os.path.join(GWD5, "Cont/Textures/Buildings/Puzzle/PuzzlePillar.png")
W, H = meta["W"], meta["H"]
y_top, y_bot, base_y = meta["y_top"], meta["y_bot"], meta["base_y"]
x_top_l, x_top_r = meta["x_top_l"], meta["x_top_r"]
x_mid_l, x_mid_r = meta["x_mid_l"], meta["x_mid_r"]
x_bot_l, x_bot_r = meta["x_bot_l"], meta["x_bot_r"]

def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 16
    scene.cycles.use_denoising = False
    scene.render.resolution_x = 900
    scene.render.resolution_y = 760
    scene.render.film_transparent = False
    world = bpy.data.worlds.new("W")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.14, 0.16, 0.19, 1.0)
    bg.inputs[1].default_value = 1.0
    # Sun + fill
    for name, rot, energy in [("Sun", (math.radians(52), math.radians(15), math.radians(-38)), 2.8),
                              ("Fill", (math.radians(65), 0, math.radians(135)), 0.9)]:
        ld = bpy.data.lights.new(name, 'SUN')
        ld.energy = energy
        lo = bpy.data.objects.new(name, ld)
        lo.rotation_euler = rot
        scene.collection.objects.link(lo)
    return scene

def make_grid(scene, x0, x1, y0, y1, highlight_cells=None):
    # Ground plane
    bpy.ops.mesh.primitive_plane_add(size=1, location=((x0+x1)/2, (y0+y1)/2, -0.004))
    gp = bpy.context.active_object
    gp.scale = (x1 - x0, y1 - y0, 1)
    mat_g = bpy.data.materials.new("Ground")
    mat_g.use_nodes = True
    mat_g.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.20, 0.22, 0.25, 1)
    mat_g.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.95
    gp.data.materials.append(mat_g)
    # Grid lines
    bm = bmesh.new()
    for x in range(x0, x1+1):
        bmesh.ops.create_cube(bm, size=1.0, matrix=
            __import__('mathutils').Matrix.Translation((x, (y0+y1)/2, 0.0)) @
            __import__('mathutils').Matrix.Diagonal((0.02, y1-y0, 0.004, 1)))
    for y in range(y0, y1+1):
        bmesh.ops.create_cube(bm, size=1.0, matrix=
            __import__('mathutils').Matrix.Translation(((x0+x1)/2, y, 0.0)) @
            __import__('mathutils').Matrix.Diagonal((x1-x0, 0.02, 0.004, 1)))
    me = bpy.data.meshes.new("Grid")
    bm.to_mesh(me); bm.free()
    go = bpy.data.objects.new("Grid", me)
    scene.collection.objects.link(go)
    mg = bpy.data.materials.new("GridLine")
    mg.use_nodes = True
    mg.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.34, 0.37, 0.42, 1)
    go.data.materials.append(mg)
    if highlight_cells:
        mh = bpy.data.materials.new("Highlight")
        mh.use_nodes = True
        mh.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.85, 0.25, 0.20, 1)
        for cx, cy in highlight_cells:
            for dx, dy, sx, sy in [(0, -0.48, 0.98, 0.04), (0, 0.48, 0.98, 0.04),
                                   (-0.48, 0, 0.04, 0.98), (0.48, 0, 0.04, 0.98)]:
                bpy.ops.mesh.primitive_cube_add(size=1, location=(cx+0.5+dx, cy+0.5+dy, 0.008))
                o = bpy.context.active_object
                o.scale = (sx, sy, 0.012)
                o.data.materials.append(mh)

def make_tex_mat(name, img_path, tint=(1,1,1), mult_shade=1.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 0.85
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(img_path, check_existing=True)
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    mix.inputs["Factor"].default_value = 1.0
    mix.inputs["B"].default_value = (tint[0]*mult_shade, tint[1]*mult_shade, tint[2]*mult_shade, 1.0)
    nt.links.new(tex.outputs["Color"], mix.inputs["A"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    return mat

def set_iso_camera(scene, target, dist, ortho_scale):
    cam_d = bpy.data.cameras.new("Cam")
    cam_d.type = 'ORTHO'
    cam_d.ortho_scale = ortho_scale
    cam = bpy.data.objects.new("Cam", cam_d)
    scene.collection.objects.link(cam)
    # Classic IsoRim 3/4 isometric camera looking from South-East-Above
    eye = Vector(target) + Vector((dist*0.48, -dist*0.72, dist*0.72))
    cam.location = eye
    direction = Vector(target) - eye
    cam.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    scene.camera = cam

# --- RENDER 1: GD_PrecisionWall under IsoRim default WallBoxes.PrintBlock ---
scene = reset_scene()
make_grid(scene, -1, 4, -1, 4, highlight_cells=[(0,1),(1,1),(2,1),(2,2)])
mat_top = make_tex_mat("MetalTop", os.path.join(ISORIM, "Textures/IsoRim/Walls/MetalTop.png"), avg, 0.92)
mat_side = make_tex_mat("MetalSide", os.path.join(ISORIM, "Textures/IsoRim/Walls/MetalSide.png"), avg, 0.85)
mat_edge = bpy.data.materials.new("Edge")
mat_edge.use_nodes = True
mat_edge.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.08, 0.09, 0.10, 1)

# Build L-shaped PrecisionWall: cells (0,1), (1,1), (2,1), (2,2), height=1.65 (View3D.WallHeight)
wall_cells = [(0,1),(1,1),(2,1),(2,2)]
H_WALL = 1.65
bm = bmesh.new()
uv = bm.loops.layers.uv.new("UVMap")
for cx, cy in wall_cells:
    # Top cap
    v0 = bm.verts.new((cx, cy, H_WALL))
    v1 = bm.verts.new((cx+1, cy, H_WALL))
    v2 = bm.verts.new((cx+1, cy+1, H_WALL))
    v3 = bm.verts.new((cx, cy+1, H_WALL))
    f = bm.faces.new((v0, v1, v2, v3))
    f.material_index = 0
    for l, (u, v) in zip(f.loops, [(cx*0.5, cy*0.5), ((cx+1)*0.5, cy*0.5), ((cx+1)*0.5, (cy+1)*0.5), (cx*0.5, (cy+1)*0.5)]):
        l[uv].uv = (u, v)
    # Exposed sides only
    sides = [
        ((0,-1), (cx, cy), (cx+1, cy)),
        ((0, 1), (cx+1, cy+1), (cx, cy+1)),
        ((-1,0), (cx, cy+1), (cx, cy)),
        ((1, 0), (cx+1, cy), (cx+1, cy+1)),
    ]
    for (dx, dy), (ax, ay), (bx, by) in sides:
        if (cx+dx, cy+dy) in wall_cells:
            continue
        s0 = bm.verts.new((ax, ay, 0))
        s1 = bm.verts.new((bx, by, 0))
        s2 = bm.verts.new((bx, by, H_WALL))
        s3 = bm.verts.new((ax, ay, H_WALL))
        fs = bm.faces.new((s0, s1, s2, s3))
        fs.material_index = 1
        for l, (u, v) in zip(fs.loops, [(0, 0), (0.5, 0), (0.5, 1.0), (0, 1.0)]):
            l[uv].uv = (u, v)
me = bpy.data.meshes.new("WallBlock")
bm.to_mesh(me); bm.free()
wo = bpy.data.objects.new("WallBlock", me)
wo.data.materials.append(mat_top)
wo.data.materials.append(mat_side)
scene.collection.objects.link(wo)

set_iso_camera(scene, (1.4, 1.5, 0.7), 10.0, 4.8)
scene.render.filepath = os.path.join(OUT_DIR, "raw_precision_wall.png")
bpy.ops.render.render(write_still=True)

# --- RENDER 2: PuzzlePillar under IsoRim default Form3D.Extruded ---
scene = reset_scene()
make_grid(scene, -1, 3, -1, 4, highlight_cells=[(0, 0)])
mat_pp_top = make_tex_mat("PPTop", pp_path, (1,1,1), 1.0)
mat_pp_side = bpy.data.materials.new("PPSide")
mat_pp_side.use_nodes = True
mat_pp_side.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.12, 0.13, 0.12, 1)
mat_pp_side.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.9

# Exact polygon of PuzzlePillar alpha silhouette mapped to drawSize=(2.75, 2.75), drawOffset=(0, 0, +0.80) over cell (0,0) center=(0.5, 0.5)
cx, cy = 0.5, 0.5 + 0.80
DS = 2.75
def px_to_world(px, py):
    u = px / W
    v = 1.0 - py / H
    return (cx + (u - 0.5)*DS, cy + (v - 0.5)*DS), (u, v)

# Sample outer contour polygon cleanly (top rect + flared bottom base)
flare_start = base_y - 12
poly_px = [
    (x_top_l, y_top),
    (x_top_r, y_top),
    (x_mid_r, flare_start),
    (x_bot_r, base_y + 18),
    (x_bot_r, y_bot),
    (x_bot_l, y_bot),
    (x_bot_l, base_y + 18),
    (x_mid_l, flare_start),
]
# Counter-clockwise in Blender XY (note y_top is high world Y, y_bot is low world Y)
poly_px = list(reversed(poly_px))

bm = bmesh.new()
uv = bm.loops.layers.uv.new("UVMap")
top_vs = []
bot_vs = []
uvs = []
for px, py in poly_px:
    (wx, wy), (u, v) = px_to_world(px, py)
    top_vs.append(bm.verts.new((wx, wy, H_WALL)))
    bot_vs.append(bm.verts.new((wx, wy, 0.0)))
    uvs.append((u, v))
f_top = bm.faces.new(top_vs)
f_top.material_index = 0
for l, (u, v) in zip(f_top.loops, uvs):
    l[uv].uv = (u, v)
n = len(top_vs)
for i in range(n):
    j = (i + 1) % n
    fs = bm.faces.new((bot_vs[i], bot_vs[j], top_vs[j], top_vs[i]))
    fs.material_index = 1
me2 = bpy.data.meshes.new("PuzzleExtruded")
bm.to_mesh(me2); bm.free()
po = bpy.data.objects.new("PuzzleExtruded", me2)
po.data.materials.append(mat_pp_top)
po.data.materials.append(mat_pp_side)
scene.collection.objects.link(po)

# Also drop a small neutral 1x1 colonist silhouette next to it at cell (2, 0) for scale!
mc = bpy.data.materials.new("RefPawn")
mc.use_nodes = True
mc.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.72, 0.60, 0.48, 1)
bpy.ops.mesh.primitive_cylinder_add(radius=0.22, depth=0.72, location=(2.2, 0.5, 0.36))
bpy.context.active_object.data.materials.append(mc)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.20, location=(2.2, 0.5, 0.90))
bpy.context.active_object.data.materials.append(mc)

set_iso_camera(scene, (0.9, 1.35, 0.75), 10.0, 5.2)
scene.render.filepath = os.path.join(OUT_DIR, "raw_puzzle_pillar.png")
bpy.ops.render.render(write_still=True)
print("BLENDER_PREVIEW_DONE")
