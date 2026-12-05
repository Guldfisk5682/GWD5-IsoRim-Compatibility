"""Read-only reference derivative, vendored locally for reproducible Batch 1 builds.
Source: /home/txc_king/dev/MechModel/.local/scripts/mantis/build_lancer.py
SHA256: a84f9c123f7f389c98e36564070e7475a7091eac9c1173e2f37407f4bdfc6c93
"""
import math
import bpy
import bmesh
from mathutils import Vector
from batch1_common import *
PREFIX="unused_"
PALETTE = {
    "mantis_shell": (0.905, 0.895, 0.850),
    "mantis_shell_shade": (0.775, 0.770, 0.730),
    "mantis_faction": (0.905, 0.895, 0.850),
    "mantis_dark": (0.215, 0.225, 0.235),
    "mantis_under": (0.145, 0.155, 0.165),
    "mantis_blade": (0.795, 0.805, 0.820),
    "mantis_blade_edge": (0.305, 0.320, 0.340),
    # Lancer-specific materials
    "mantis_pack": (0.530, 0.540, 0.550),
    "mantis_pack_dark": (0.355, 0.365, 0.375),
    "mantis_sensor_teal": (0.415, 0.575, 0.590),
    "mantis_gun_body": (0.590, 0.545, 0.485),
    "mantis_gun_dark": (0.235, 0.225, 0.215),
}

class Surface:
    """Closed manifold mesh builder using quad strips & capped ends."""

    def __init__(self):
        self.vertices = []
        self.faces = []
        self.face_materials = []

    def vertex(self, point):
        self.vertices.append(tuple(point))
        return len(self.vertices) - 1

    def ring(self, points):
        return [self.vertex(point) for point in points]

    def face(self, indices, material):
        self.faces.append(tuple(indices))
        self.face_materials.append("mantis_" + material)

    def bridge(self, a, b, material):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            self.face((a[i], a[j], b[j], b[i]), material)

    def close_at_pole(self, ring, point, material, *, reverse=False):
        pole = self.vertex(point)
        n = len(ring)
        for i in range(n):
            j = (i + 1) % n
            if reverse:
                self.face((ring[j], ring[i], pole), material)
            else:
                self.face((ring[i], ring[j], pole), material)

    def loft(self, rings, start, end, bands):
        rings = [self.ring(points) for points in rings]
        self.close_at_pole(rings[0], start, bands[0], reverse=True)
        for a, b, material in zip(rings[:-1], rings[1:], bands[1:-1], strict=True):
            self.bridge(a, b, material)
        self.close_at_pole(rings[-1], end, bands[-1], reverse=False)

    def object(self, suffix, materials):
        name = PREFIX + suffix
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.vertices, [], self.faces)
        slots = {m: i for i, m in enumerate(dict.fromkeys(self.face_materials))}
        for m in slots:
            mesh.materials.append(materials[m])
        for poly, m in zip(mesh.polygons, self.face_materials, strict=True):
            poly.material_index = slots[m]
        obj = bpy.data.objects.new(mesh.name, mesh)
        bpy.context.collection.objects.link(obj)
        return obj

def angles(count, phase=0.0):
    return [phase + math.tau * i / count for i in range(count)]

def build_semicircle_drive(surface):
    """Static plump dark charcoal semi-circular drive base with smooth curved bottom (Z >= 0)."""
    stations = (
        (0.006, 0.135, 0.165, 0.005),
        (0.038, 0.195, 0.240, 0.005),
        (0.100, 0.228, 0.280, 0.002),
        (0.180, 0.236, 0.290, 0.000),
        (0.260, 0.220, 0.270, -0.004),
        (0.325, 0.165, 0.205, -0.008),
    )
    around = angles(16)
    rings = [
        [(rx * math.cos(a), y_off + ry * math.sin(a), z) for a in around]
        for z, rx, ry, y_off in stations
    ]
    surface.loft(
        rings,
        (0.0, 0.005, 0.000),
        (0.0, -0.008, 0.350),
        ["under", "under", "dark", "dark", "dark", "dark", "dark"],
    )

def build_lancer_lower_dome(surface):
    """Plump rounded bell-dome lower skirt with Lancer's clean lower Mechanitor faction band.

    Matches vanilla_lancer_side/front/back & ctrl_side/ctrl_front/ctrl_back + @NickliesCat:
    - Rounder, more dome-like bell silhouette than Scyther's trapezoid, with soft forward prow overhang.
    - Lower ~45% skirt band (gently higher in back, curving smoothly down toward front prow) uses
      `mantis_faction` so wild Lancers are pure ivory white and controlled Lancers display the exact
      vanilla lower sky-cyan band from every angle with ZERO stair-stepping!
    """
    sides = 16
    # Ordered CCW viewed from +Z: phi=pi/2 is front (+Y)
    phis = [math.pi / 2 + math.tau * i / sides for i in range(sides)]

    # Vertical stations from BOTTOM (recessed underside) to TOP (waist dome):
    # (z_base, rx, ry_front, ry_back, front_drop_z, front_push_y, back_lift_z)
    # Notice: ring index 3 is the exact smooth curve separating the lower `faction` band (bands 1, 2)
    # from the upper white dome cap (bands 3, 4, 5)!
    stations = (
        (0.210, 0.245, 0.255, 0.235, 0.055, 0.020, 0.000),  # 0: recessed underside rim
        (0.245, 0.340, 0.375, 0.315, 0.118, 0.072, 0.015),  # 1: rounded lower hem roll
        (0.325, 0.355, 0.398, 0.326, 0.105, 0.088, 0.025),  # 2: widest skirt belly
        (0.425, 0.330, 0.372, 0.305, 0.082, 0.076, 0.045),  # 3: FACTION / SHELL SEAM (slopes gently!)
        (0.530, 0.268, 0.298, 0.252, 0.042, 0.048, 0.025),  # 4: upper plump dome curve
        (0.605, 0.178, 0.195, 0.175, 0.014, 0.020, 0.005),  # 5: dome shoulder near waist
        (0.625, 0.115, 0.120, 0.120, 0.000, 0.000, 0.000),  # 6: top waist seal
    )

    def ring_pts(st):
        z_base, rx, ry_f, ry_b, drop_z, push_y, lift_b = st
        pts = []
        for phi in phis:
            cx, sy = math.cos(phi), math.sin(phi)
            front_w = max(0.0, sy) ** 1.45
            back_w = max(0.0, -sy) ** 1.35
            ry = ry_f if sy >= 0 else ry_b
            x = rx * cx
            y = ry * sy + push_y * front_w
            z = z_base - drop_z * front_w + lift_b * back_w
            pts.append((x, y, z))
        return pts

    rings = [surface.ring(ring_pts(st)) for st in stations]
    # Bands 0..5: wrap `faction` cleanly around the rounded lower hem roll (bands 0, 1, 2) -> upper `shell` dome (3, 4, 5)!
    band_mats = ("faction", "faction", "faction", "shell", "shell", "shell")

    surface.close_at_pole(rings[0], (0.0, 0.02, 0.235), "shell_shade", reverse=True)
    for a, b, mat in zip(rings[:-1], rings[1:], band_mats, strict=True):
        surface.bridge(a, b, mat)
    surface.close_at_pole(rings[-1], (0.0, 0.0, 0.640), "shell", reverse=False)

def build_waist_and_back_hub(surface):
    """Slim dark charcoal waist strut + small dark dorsal socket on lower back."""
    around = angles(12)
    waist_stations = (
        (0.585, 0.115, 0.120, 0.002),
        (0.645, 0.095, 0.100, -0.002),
        (0.705, 0.092, 0.098, -0.004),
        (0.765, 0.110, 0.114, -0.002),
    )
    rings = [
        [(rx * math.cos(a), yc + ry * math.sin(a), z) for a in around]
        for z, rx, ry, yc in waist_stations
    ]
    surface.loft(rings, (0.0, 0.002, 0.565), (0.0, -0.002, 0.780), ["dark"] * 5)

    # Small round dark hub on back of lower skirt just below the backpack (vanilla_lancer_back.png!)
    hub_r = 0.062
    cx, cy, cz = 0.0, -0.275, 0.560
    hub_around = angles(10)
    h_rings = [
        [(cx + hub_r * s * math.cos(a), cy + dy, cz + hub_r * s * math.sin(a)) for a in hub_around]
        for s, dy in ((1.0, 0.035), (1.0, -0.015), (0.72, -0.028))
    ]
    h_rings_rev = [list(reversed(r)) for r in h_rings]
    surface.loft(h_rings_rev, (cx, cy + 0.045, cz), (cx, cy - 0.035, cz), ["under", "dark", "dark", "under"])

def build_lancer_chest_and_neck(surface):
    """Plump rounded half-dome white chest (`@NickliesCat` + `vanilla_lancer_front.png`) + slim dark neck."""
    around = angles(16)
    # Soft half-dome bell chest: flat-rounded base at Z=0.725 arching smoothly up to Z=0.965
    chest_stations = (
        (0.725, 0.165, 0.155, 0.015),
        (0.750, 0.228, 0.212, 0.022),
        (0.815, 0.236, 0.218, 0.025),
        (0.885, 0.210, 0.194, 0.020),
        (0.940, 0.148, 0.140, 0.012),
        (0.968, 0.088, 0.086, 0.006),
    )
    rings = [
        [(rx * math.cos(a), yc + ry * math.sin(a), z) for a in around]
        for z, rx, ry, yc in chest_stations
    ]
    surface.loft(
        rings,
        (0.0, 0.015, 0.715),
        (0.0, 0.006, 0.980),
        ["shell_shade", "shell", "shell", "shell", "shell", "shell", "shell"],
    )

    # Slim dark charcoal neck column
    neck_around = angles(10)
    neck_stations = (
        (0.940, 0.064, 0.068, 0.008),
        (1.005, 0.054, 0.058, 0.012),
        (1.075, 0.058, 0.062, 0.018),
    )
    n_rings = [
        [(nx * math.cos(a), nyc + ny * math.sin(a), nz) for a in neck_around]
        for nz, nx, ny, nyc in neck_stations
    ]
    surface.loft(n_rings, (0.0, 0.008, 0.925), (0.0, 0.018, 1.090), ["dark"] * 4)

def add_box_to_surface(surface, x0, x1, y0, y1, z0, z1, mat):
    """Add a closed axis-aligned box (12 tris) to a Surface with outward normals."""
    v = [
        surface.vertex((x0, y0, z0)), surface.vertex((x1, y0, z0)),
        surface.vertex((x1, y1, z0)), surface.vertex((x0, y1, z0)),
        surface.vertex((x0, y0, z1)), surface.vertex((x1, y0, z1)),
        surface.vertex((x1, y1, z1)), surface.vertex((x0, y1, z1)),
    ]
    for f in (
        (0, 3, 2, 1), (4, 5, 6, 7),
        (0, 1, 5, 4), (2, 3, 7, 6),
        (0, 4, 7, 3), (1, 2, 6, 5),
    ):
        surface.face([v[i] for i in f], mat)

def build_lancer_backpack(surface):
    """Iconic cool-grey Lancer radio/sensor backpack behind the chest.

    Matches vanilla_lancer_side.png, vanilla_lancer_back.png, vanilla_lancer_front.png:
    - Broad lower battery housing (`W ≈ 0.44`) peeking slightly past the shoulders in front view
    - Tapered upper sensor pack with sloped front-to-back top profile
    - Recessed dark display bay on the rear face with 2 muted teal indicator screens
    - Round teal sensor pod on upper-right (+X) corner
    - Tall vertical antenna rod rising cleanly on Lancer's LEFT (-X) side!
    """
    # 1. Main tapered upper-to-lower backpack body (lofted Z = 0.70..1.08)
    #    Each station: (z, half_w, y_back, y_front)
    pack_stations = (
        (0.705, 0.210, -0.310, -0.095),
        (0.840, 0.215, -0.320, -0.090),
        (0.855, 0.192, -0.298, -0.095),
        (1.035, 0.168, -0.268, -0.105),
        (1.080, 0.135, -0.228, -0.120),
    )

    def rect_ring(st):
        z, hw, yb, yf = st
        b = 0.022  # soft corner chamfer
        # Ordered CCW viewed from +Z: front-right -> front-left -> back-left -> back-right
        return [
            ( hw - b, yf, z), ( hw, yf - b, z),
            ( hw, yb + b, z), ( hw - b, yb, z),
            (-hw + b, yb, z), (-hw, yb + b, z),
            (-hw, yf - b, z), (-hw + b, yf, z),
        ]

    # Wait: verify winding! Going (hw-b, yf) -> (hw, yf-b) -> (hw, yb+b) goes -Y on +X face -> CW viewed from +Z!
    # Reverse to get CCW viewed from +Z so CCW x (+Z) = OUTWARD!
    p_rings = [list(reversed(rect_ring(st))) for st in pack_stations]
    surface.loft(
        p_rings,
        (0.0, -0.200, 0.692),
        (0.0, -0.175, 1.092),
        ["pack_dark", "pack", "pack", "pack", "pack", "pack"],
    )

    # 2. Lower rear battery box slab protruding cleanly on the back (visible in side & back views!)
    add_box_to_surface(surface, -0.215, 0.215, -0.352, -0.250, 0.715, 0.855, "pack")

    # 3. Rear dark display recess + 2 muted teal status screens (vanilla_lancer_back.png!)
    add_box_to_surface(surface, -0.118, 0.118, -0.304, -0.255, 0.878, 1.015, "pack_dark")
    # Left taller teal screen (-X), right smaller horizontal teal screen (+X)
    add_box_to_surface(surface, -0.092, -0.022, -0.314, -0.292, 0.896, 0.992, "sensor_teal")
    add_box_to_surface(surface,  0.018,  0.088, -0.314, -0.292, 0.928, 0.978, "sensor_teal")

    # 4. Round teal sensor node on upper-right (+X) corner (visible in front, back, & side views!)
    s_around = angles(8)
    sx, sy, sz = 0.172, -0.235, 1.020
    s_rings = [
        [(sx + 0.036 * math.cos(lat) * math.cos(a),
          sy + 0.036 * math.cos(lat) * math.sin(a),
          sz + 0.036 * math.sin(lat)) for a in s_around]
        for lat in (-0.85, 0.0, 0.85)
    ]
    surface.loft(s_rings, (sx, sy, sz - 0.036), (sx, sy, sz + 0.036), ["sensor_teal"] * 4)

    # 5. Tall vertical grey antenna rod on Lancer's LEFT (-X) side (slightly canted outward like vanilla!)
    ant_around = angles(8)
    ant_stations = (
        (1.010, -0.155, -0.210, 0.028),
        (1.135, -0.168, -0.215, 0.024),
        (1.260, -0.180, -0.220, 0.021),
        (1.365, -0.190, -0.224, 0.018),
    )
    a_rings = [
        [(ax + ar * math.cos(a), ay + ar * math.sin(a), az) for a in ant_around]
        for az, ax, ay, ar in ant_stations
    ]
    surface.loft(a_rings, (-0.155, -0.210, 0.995), (-0.190, -0.224, 1.375), ["pack"] * 5)

def build_lancer_head(surface):
    """Plump rounded Lancer helmet dome: dark crown cap + large teardrop front dark visor +
    white cheek cowl + lower-front Mechanitor-tintable chin collar (`mantis_faction`).

    Matches vanilla_lancer_front/side/back, ctrl_front/ctrl_side, AND @NickliesCat!
    """
    cx, cy, cz = 0.0, 0.045, 1.185
    rx, ry, rz = 0.158, 0.205, 0.158

    # Loft along Y from rear dome (-Y) to front snout (+Y) so the front visor face and lower chin split
    # align cleanly with the helmet topology!
    # Latitudes along Y: -90 = rear back of head, +90 = front tip of snout/visor!
    # Ring index 3 (lat ~28..36 deg) is the generous medieval-helmet face-shield visor rim
    # matching @NickliesCat's broad dark visor framed by a sleek white/cyan helmet cowl!
    lat_degs = (-66, -34, -2, 31, 56, 76)
    sides = 16
    crown_degs = [i * (360.0 / sides) for i in range(sides)]

    def head_pt(lat_idx, c_deg):
        lat_d = lat_degs[lat_idx]
        ang = math.radians(c_deg)
        sx = math.sin(ang)   # +1 right, -1 left
        cz_dir = math.cos(ang)  # +1 top, -1 bottom
        # Gently contour the visor rim (lat_idx == 3): sweeps slightly higher/wider across the brow
        # and tucks slightly forward at the chin so the cute lower chin collar remains crisp!
        if lat_idx == 3:
            lat_d = 31.0 - 5.0 * cz_dir
        elif lat_idx == 4:
            lat_d = 56.0 - 3.0 * cz_dir
        lat = math.radians(lat_d)
        cl, sl = math.cos(lat), math.sin(lat)
        front_w = max(0.0, sl)
        # Gentle forward-down visor slope for that classic knight/trooper silhouette
        z_slope = -0.044 * (front_w ** 1.25)
        chin_w = max(0.0, -cz_dir) * (front_w ** 1.35)
        w_taper = 1.0 - 0.14 * (front_w ** 1.5) - 0.14 * chin_w
        x = cx + rx * cl * sx * w_taper
        y = cy + ry * sl
        z = cz + rz * cl * cz_dir + z_slope
        return (x, y, z)

    rings = [surface.ring(head_pt(li, cd) for cd in crown_degs) for li in range(len(lat_degs))]

    # Rear pole cap: clean ivory white back of helmet
    surface.close_at_pole(rings[0], (cx, cy - ry, cz), "shell", reverse=True)

    for li, (a, b) in enumerate(zip(rings[:-1], rings[1:])):
        for i in range(sides):
            j = (i + 1) % sides
            c_mid = (i + 0.5) * (360.0 / sides)
            top_dist = min(c_mid, 360.0 - c_mid)  # 0=top, 90=sides, 180=bottom chin

            # Clean, zero-notch medieval-visor helmet regions:
            # - li=0,1 (rear dome): dark top helmet cap (top_dist <= 46 deg), white rear dome
            # - li=2 (helmet rim & cheeks): sleek white helmet cowl framing the broad visor,
            #   with lower chin collar (`faction`, top_dist > 106 deg -> white when wild, cyan when controlled!)
            # - li=3,4 + front pole: broad, smooth medieval-helmet dark visor covering ~85% of the front face!
            if li >= 3:
                mat = "dark"
            elif li in (0, 1) and top_dist <= 46.0:
                mat = "dark"
            elif li == 2 and top_dist > 106.0:
                mat = "faction"
            else:
                mat = "shell"
            surface.face((a[i], a[j], b[j], b[i]), mat)

    # Front pole cap (center of broad dark visor)
    surface.close_at_pole(rings[-1], (cx, cy + ry, cz - 0.044), "dark", reverse=False)

def add_beveled_slab(bm: bmesh.types.BMesh, poly_yz: list[tuple[float, float]],
                     x_in: float, x_out: float, bevel_x: float, bevel_in: float,
                     mat_idx: int):
    """Extrude a 2D (Y, Z) polygon cleanly along +X with soft chamfered rims."""
    n = len(poly_yz)
    area2 = sum(
        poly_yz[i][0] * poly_yz[(i + 1) % n][1] - poly_yz[(i + 1) % n][0] * poly_yz[i][1]
        for i in range(n)
    )
    if area2 < 0:
        poly_yz = list(reversed(poly_yz))

    def inset_poly(amount):
        pts = []
        for i in range(n):
            p_prev = Vector(poly_yz[(i - 1) % n])
            p_curr = Vector(poly_yz[i])
            p_next = Vector(poly_yz[(i + 1) % n])
            e1 = (p_curr - p_prev).normalized()
            e2 = (p_next - p_curr).normalized()
            n1 = Vector((-e1.y, e1.x))
            n2 = Vector((-e2.y, e2.x))
            bis = n1 + n2
            bis = n1 if bis.length < 1e-6 else bis.normalized()
            denom = max(0.35, bis.dot(n1))
            q = p_curr + bis * (amount / denom)
            pts.append((q.x, q.y))
        return pts

    inner_yz = inset_poly(bevel_in)
    layers = [
        (x_in, inner_yz),
        (x_in + bevel_x, poly_yz),
        (x_out - bevel_x, poly_yz),
        (x_out, inner_yz),
    ]
    rings = [[bm.verts.new((xv, py, pz)) for py, pz in pts] for xv, pts in layers]
    bm.faces.new(list(reversed(rings[0]))).material_index = mat_idx
    for r0, r1 in zip(rings[:-1], rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((r0[i], r0[j], r1[j], r1[i])).material_index = mat_idx
    bm.faces.new(rings[-1]).material_index = mat_idx

def add_box_bm(bm, x0, x1, y0, y1, z0, z1, mat_idx):
    v = [
        bm.verts.new((x0, y0, z0)), bm.verts.new((x1, y0, z0)),
        bm.verts.new((x1, y1, z0)), bm.verts.new((x0, y1, z0)),
        bm.verts.new((x0, y0, z1)), bm.verts.new((x1, y0, z1)),
        bm.verts.new((x1, y1, z1)), bm.verts.new((x0, y1, z1)),
    ]
    for f in (
        (0, 3, 2, 1), (4, 5, 6, 7),
        (0, 1, 5, 4), (2, 3, 7, 6),
        (0, 4, 7, 3), (1, 2, 6, 5),
    ):
        bm.faces.new([v[i] for i in f]).material_index = mat_idx

def part_entry(obj, motion, pivot, beat=0.0, swing=0.0, weapon=None, parent=None):
    return {
        "model": f"Models/{obj.name}.obj",
        "motion": motion,
        "pivot": blender_to_isorim_pivot(pivot),
        "beat": beat,
        "swing": swing,
        "weapon": weapon,
        "parent": parent,
    }

def combined_bounds(stats):
    return {
        axis: [min(s["bounds_blender"][axis][0] for s in stats),
               max(s["bounds_blender"][axis][1] for s in stats)]
        for axis in ("x", "y_north", "z_up")
    }
