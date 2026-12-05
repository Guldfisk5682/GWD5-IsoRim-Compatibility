"""Read-only reference derivative, vendored locally for reproducible Batch 1 builds.
Source: /home/txc_king/dev/MechModel/.local/scripts/mantis/build_scyther.py
SHA256: 15a8ce3a756ccb267f3b108ff51dd6752e167e9e816c066afc421473487a4592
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
    """Static plump dark charcoal semi-circular drive base with smooth curved rocker bottom (Z >= 0)."""
    # Smooth half-ellipsoid/semi-circular drive tucking neatly under the white trapezoidal bell!
    stations = (
        (0.008, 0.135, 0.165, 0.010),
        (0.042, 0.195, 0.240, 0.010),
        (0.105, 0.228, 0.285, 0.006),
        (0.185, 0.236, 0.295, 0.000),
        (0.265, 0.220, 0.275, -0.005),
        (0.335, 0.165, 0.210, -0.010),
    )
    around = angles(16)
    rings = [
        [(rx * math.cos(a), y_off + ry * math.sin(a), z) for a in around]
        for z, rx, ry, y_off in stations
    ]
    surface.loft(
        rings,
        (0.0, 0.010, 0.000),
        (0.0, -0.010, 0.360),
        ["under", "under", "dark", "dark", "dark", "dark", "dark"],
    )

def build_lower_trapezoid(surface):
    """Plump rounded domed-trapezoid lower skirt with a RAZOR-SMOOTH diagonal Mechanitor faction split.

    Instead of uniform vertical columns (which cause stair-stepping), the 16 radial stations at each
    vertical ring smoothly track the exact diagonal seam angle `seam_deg` from upper-rear waist down to
    the lower-front keel tip — producing a single clean diagonal boundary in side view AND symmetric
    tapered apron in front view, with zero extra triangles!
    """
    # Vertical stations from TOP (waist dome) to BOTTOM (recessed skirt hem):
    # (z_base, rx, ry_front, ry_back, prow_drop_z, prow_push_y, seam_deg)
    # seam_deg = angle from front (+Y, 0 deg) where `faction` ends and `shell` begins!
    stations = (
        (0.640, 0.120, 0.125, 0.125, 0.000, 0.000, 126.0),  # 0: top inner waist seal
        (0.625, 0.172, 0.188, 0.175, 0.012, 0.020, 120.0),  # 1: smooth rounded dome collar
        (0.560, 0.232, 0.265, 0.232, 0.036, 0.048, 102.0),  # 2: upper trapezoid curve
        (0.450, 0.296, 0.340, 0.292, 0.082, 0.082,  78.0),  # 3: mid plump trapezoid flare
        (0.325, 0.338, 0.375, 0.326, 0.140, 0.098,  52.0),  # 4: widest skirt belly
        (0.240, 0.332, 0.358, 0.314, 0.165, 0.082,  32.0),  # 5: rounded lower hem roll
        (0.215, 0.240, 0.260, 0.230, 0.085, 0.025,  32.0),  # 6: recessed bottom rim (closes inside)
    )

    # For each ring, distribute 16 symmetric angles relative to front (+Y, 0 deg):
    #   Front `faction` zone: 6 intervals from -seam_deg .. 0 .. +seam_deg (indices 0..3 left, 13..15 right)
    #   Rear `shell` zone:    10 intervals from +seam_deg .. 180 .. -seam_deg
    # Ordered CCW viewed from +Z: front (0 deg) -> left (-deg) -> back (180 deg) -> right (+deg)
    def ring_angles_deg(seam_deg):
        # 3 steps from 0 -> -seam_deg (indices 0,1,2,3)
        # 5 steps from -seam_deg -> -180 (indices 3,4,5,6,7,8)
        # 5 steps from +180 -> +seam_deg (indices 8,9,10,11,12,13)
        # 3 steps from +seam_deg -> 0 (indices 13,14,15,0)
        f_step = seam_deg / 3.0
        b_step = (180.0 - seam_deg) / 5.0
        return [
            0.0,
            -1.0 * f_step,
            -2.0 * f_step,
            -seam_deg,
            -seam_deg - 1.0 * b_step,
            -seam_deg - 2.0 * b_step,
            -seam_deg - 3.0 * b_step,
            -seam_deg - 4.0 * b_step,
            180.0,
            seam_deg + 4.0 * b_step,
            seam_deg + 3.0 * b_step,
            seam_deg + 2.0 * b_step,
            seam_deg + 1.0 * b_step,
            seam_deg,
            2.0 * f_step,
            1.0 * f_step,
        ]

    # Front faction strip intervals in the 16-station loop: i in {0, 1, 2, 13, 14, 15}!
    faction_intervals = {0, 1, 2, 13, 14, 15}

    def ring_pts(st):
        z_base, rx, ry_f, ry_b, drop_z, push_y, seam_deg = st
        pts = []
        for deg in ring_angles_deg(seam_deg):
            # deg=0 is front (+Y), deg=-90 is left (-X), deg=+90 is right (+X), deg=180 is back (-Y)
            rad = math.radians(deg)
            sx = math.sin(rad)   # -1 left, +1 right
            cy = math.cos(rad)   # +1 front, -1 back
            front_w = max(0.0, cy) ** 1.65
            ry = ry_f if cy >= 0 else ry_b
            x_taper = 1.0 - 0.16 * front_w * (drop_z / 0.17 if drop_z else 0.0)
            x = rx * sx * x_taper
            y = ry * cy + push_y * front_w
            z = z_base - drop_z * (front_w ** 1.25)
            pts.append((x, y, z))
        return pts

    # Build rings bottom-to-top so CCW x (+Z) = OUTWARD normals!
    bot_to_top = list(reversed(stations))
    rings = [surface.ring(ring_pts(st)) for st in bot_to_top]

    surface.close_at_pole(rings[0], (0.0, 0.02, 0.240), "shell_shade", reverse=True)
    for bi, (a, b) in enumerate(zip(rings[:-1], rings[1:])):
        for i in range(16):
            j = (i + 1) % 16
            if bi == 0:
                mat = "shell_shade"
            elif i in faction_intervals:
                mat = "faction"
            else:
                mat = "shell"
            surface.face((a[i], a[j], b[j], b[i]), mat)
    surface.close_at_pole(rings[-1], (0.0, 0.0, 0.655), "shell", reverse=False)

def build_waist_and_back_hub(surface):
    """Slim dark charcoal waist cylinder + small circular rear spine socket."""
    around = angles(12)
    waist_stations = (
        (0.590, 0.122, 0.128, 0.004),
        (0.660, 0.098, 0.104, 0.000),
        (0.725, 0.094, 0.098, -0.003),
        (0.790, 0.112, 0.116, -0.002),
    )
    rings = [
        [(rx * math.cos(a), yc + ry * math.sin(a), z) for a in around]
        for z, rx, ry, yc in waist_stations
    ]
    surface.loft(rings, (0.0, 0.004, 0.570), (0.0, -0.002, 0.805), ["dark"] * 5)

    # Small dark round dorsal hub on back of lower skirt (vanilla_scyther_back.png detail!)
    hub_r = 0.064
    cx, cy, cz = 0.0, -0.292, 0.440
    hub_around = angles(10)
    h_rings = [
        [(cx + hub_r * s * math.cos(a), cy + dy, cz + hub_r * s * math.sin(a)) for a in hub_around]
        for s, dy in ((1.0, 0.035), (1.0, -0.015), (0.72, -0.030))
    ]
    h_rings_rev = [list(reversed(r)) for r in h_rings]
    surface.loft(h_rings_rev, (cx, cy + 0.045, cz), (cx, cy - 0.038, cz), ["under", "dark", "dark", "under"])

def build_pillowed_chest(surface):
    """Compact plump rounded pillowed-cube chest (`mantis_shell`) + slim dark neck column."""
    cz = 0.840
    rx, ry, rz = 0.172, 0.175, 0.135
    lat_degs = (-74, -48, -18, 18, 48, 74)
    sides = 16
    around = angles(sides, math.pi / sides)

    def sq(v, p=0.84):
        return math.copysign(abs(v) ** p, v)

    rings = []
    for ld in lat_degs:
        lat = math.radians(ld)
        cl, sl = math.cos(lat), math.sin(lat)
        ring = []
        for a in around:
            x = rx * sq(cl * math.cos(a), 0.84)
            y = ry * sq(cl * math.sin(a), 0.84) + 0.016 * (cl ** 2)
            z = cz + rz * sq(sl, 0.84)
            ring.append((x, y, z))
        rings.append(ring)

    surface.loft(
        rings,
        (0.0, 0.005, cz - rz),
        (0.0, 0.005, cz + rz),
        ["shell_shade", "shell", "shell", "shell", "shell", "shell", "shell"],
    )

    # Slim dark charcoal neck rising cleanly from chest top (Z=0.95) into head base (Z=1.10)
    neck_around = angles(10)
    neck_stations = (
        (0.945, 0.068, 0.072, 0.004),
        (1.015, 0.056, 0.062, 0.010),
        (1.095, 0.060, 0.066, 0.016),
    )
    n_rings = [
        [(nx * math.cos(a), nyc + ny * math.sin(a), nz) for a in neck_around]
        for nz, nx, ny, nyc in neck_stations
    ]
    surface.loft(n_rings, (0.0, 0.004, 0.930), (0.0, 0.016, 1.115), ["dark"] * 4)

def sweep_crescent_blade(surface, stations, *, outer_mat="blade", edge_mat="blade_edge"):
    """Sweep a closed, softly beveled 6-point airfoil crescent blade along a smooth 3D spine curve."""
    profile = (
        (-1.00,  0.00),
        (-0.28,  0.90),
        ( 0.56,  0.78),
        ( 1.00,  0.00),
        ( 0.56, -0.78),
        (-0.28, -0.90),
    )
    strip_mats = (outer_mat, outer_mat, edge_mat, edge_mat, outer_mat, outer_mat)

    start_pt = stations[0][0]
    end_pt = stations[-1][0]
    mid_stations = stations[1:-1]

    rings = []
    for c, w_vec, t_vec in mid_stations:
        pts = [c + w_vec * u + t_vec * v for u, v in profile]
        rings.append(surface.ring(pts))

    v0 = Vector(surface.vertices[rings[0][0]])
    v1 = Vector(surface.vertices[rings[0][1]])
    v2 = Vector(surface.vertices[rings[1][0]])
    center0 = mid_stations[0][0]
    test_n = (v1 - v0).cross(v2 - v0)
    flip = test_n.dot(v0 - center0) < 0

    if flip:
        rings = [list(reversed(r)) for r in rings]
        strip_mats = tuple(reversed(strip_mats))

    surface.close_at_pole(rings[0], start_pt, edge_mat, reverse=True)
    for a, b in zip(rings[:-1], rings[1:]):
        for i in range(6):
            j = (i + 1) % 6
            surface.face((a[i], a[j], b[j], b[i]), strip_mats[i])
    surface.close_at_pole(rings[-1], end_pt, outer_mat, reverse=False)

def build_scythe_blades_and_back_fin(surface):
    """Build smooth 9-station staggered high/low crescent scythes + snug curved rear counterweight fin."""

    # 1. Twin forward crescent scythe blades (left higher arc, right lower arc),
    #    embedded cleanly into the chest flanks (no ugly floating pin!) with smooth organic curve!
    for side, z_lift, tip_z_lift in ((-1.0, 0.032, 0.165), (1.0, -0.024, -0.025)):
        # Smooth 9-station crescent spine from inside shoulder -> organic belly -> sweeping tapered sickle tip
        raw_pts = (
            (side * 0.135, -0.010, 0.855 + z_lift * 0.35, 0.018, 0.016),  # 0: embedded inside chest flank
            (side * 0.175,  0.045, 0.840 + z_lift * 0.50, 0.056, 0.030),  # 1: seamless shoulder emergence
            (side * 0.212,  0.145, 0.812 + z_lift * 0.72, 0.068, 0.030),  # 2: curved forearm dip
            (side * 0.228,  0.275, 0.798 + z_lift * 0.90 + tip_z_lift * 0.08, 0.074, 0.029),  # 3: widest belly
            (side * 0.232,  0.410, 0.822 + z_lift * 1.00 + tip_z_lift * 0.28, 0.068, 0.026),  # 4: upsweep start
            (side * 0.225,  0.530, 0.880 + z_lift * 1.05 + tip_z_lift * 0.52, 0.054, 0.023),  # 5: rising crescent
            (side * 0.212,  0.630, 0.960 + z_lift * 1.00 + tip_z_lift * 0.76, 0.036, 0.018),  # 6: tapering curve
            (side * 0.194,  0.702, 1.045 + z_lift * 0.92 + tip_z_lift * 0.92, 0.018, 0.013),  # 7: sleek pre-tip
            (side * 0.174,  0.745, 1.115 + z_lift * 0.85 + tip_z_lift * 1.00, 0.004, 0.004),  # 8: crescent tip
        )
        centers = [Vector(p[:3]) for p in raw_pts]
        stations = []
        for i, p in enumerate(raw_pts):
            c = centers[i]
            if i == 0 or i == len(raw_pts) - 1:
                stations.append((c, Vector(), Vector()))
                continue
            tang = (centers[i + 1] - centers[i - 1]).normalized()
            t_dir = Vector((side * 0.95, -0.08, -0.28)).normalized()
            w_dir = tang.cross(t_dir).normalized()
            if w_dir.z > 0:
                w_dir = -w_dir
            t_dir = w_dir.cross(tang).normalized()
            stations.append((c, w_dir * p[3], t_dir * p[4]))
        sweep_crescent_blade(surface, stations)

    # 2. Central Vertical Curved Rear Counterweight Fin (snug against rear chest — no exposed stick!)
    fin_raw = (
        (0.0, -0.145, 1.090, 0.004, 0.004),  # 0: upper tip curving behind neck
        (0.0, -0.220, 1.035, 0.038, 0.020),  # 1: upper crescent arch
        (0.0, -0.285, 0.950, 0.076, 0.028),  # 2: upper-mid wing
        (0.0, -0.312, 0.840, 0.104, 0.032),  # 3: widest belly kissing chest back!
        (0.0, -0.308, 0.725, 0.092, 0.030),  # 4: lower-mid crescent sweep
        (0.0, -0.285, 0.615, 0.064, 0.024),  # 5: curving gracefully inward
        (0.0, -0.248, 0.525, 0.036, 0.018),  # 6: lower taper
        (0.0, -0.205, 0.458, 0.016, 0.012),  # 7: pre-tip
        (0.0, -0.170, 0.415, 0.004, 0.004),  # 8: lower hook tip
    )
    f_centers = [Vector(p[:3]) for p in fin_raw]
    f_stations = []
    for i, p in enumerate(fin_raw):
        c = f_centers[i]
        if i == 0 or i == len(fin_raw) - 1:
            f_stations.append((c, Vector(), Vector()))
            continue
        tang = (f_centers[i + 1] - f_centers[i - 1]).normalized()
        t_dir = Vector((1.0, 0.0, 0.0))
        w_dir = tang.cross(t_dir).normalized()
        if w_dir.y > 0:
            w_dir = -w_dir
        f_stations.append((c, w_dir * p[3], t_dir * p[4]))
    sweep_crescent_blade(surface, f_stations, outer_mat="blade", edge_mat="blade_edge")

def build_scyther_head(surface):
    """Bold, taller forward-jutting triangular/kite dark helmet + tucked rounded cheek-jaw (`mantis_faction`).

    Fixes v1's flat saucer look: gives the dark triangular helmet real sculptural height & sharp kite crown
    matching @NickliesCat AND vanilla_scyther_front.png / side.png, while keeping the cheek-jaw neatly tucked!
    """
    # 1. Dark triangular / kite helmet lofted from rear crest (-Y) to pointed forward snout (+Y)
    # (y, z_top, z_bot, half_w_top, half_w_mid, half_w_bot, z_mid_frac)
    crest_stations = (
        (-0.230, 1.355, 1.255, 0.030, 0.068, 0.042, 0.48),  # 0: tall rear crest blade
        (-0.145, 1.348, 1.175, 0.048, 0.132, 0.095, 0.45),  # 1: rear temple flare
        (-0.020, 1.318, 1.115, 0.054, 0.155, 0.108, 0.46),  # 2: tallest kite crown & cheek brow
        ( 0.125, 1.265, 1.095, 0.042, 0.124, 0.082, 0.46),  # 3: forward sloping triangle snout
        ( 0.255, 1.205, 1.098, 0.024, 0.068, 0.044, 0.46),  # 4: pointed visor nose
        ( 0.325, 1.168, 1.112, 0.010, 0.026, 0.016, 0.48),  # 5: rounded beveled beak tip
    )

    def crest_ring(st):
        y, zt, zb, wt, wm, wb, mf = st
        zm = zb + (zt - zb) * mf
        return [
            ( 0.0, y, zt + 0.016),   # 0: proud top ridge
            ( wt,  y, zt),           # 1: upper-right slope
            ( wm,  y, zm),           # 2: right kite temple
            ( wb,  y, zb),           # 3: lower-right visor bevel
            ( 0.0, y, zb - 0.018),   # 4: lower chin keel
            (-wb,  y, zb),           # 5: lower-left visor bevel
            (-wm,  y, zm),           # 6: left kite temple
            (-wt,  y, zt),           # 7: upper-left slope
        ]

    c_rings = [surface.ring(crest_ring(st)) for st in crest_stations]
    surface.close_at_pole(c_rings[0], (0.0, -0.260, 1.315), "dark", reverse=True)
    for si, (a, b) in enumerate(zip(c_rings[:-1], c_rings[1:])):
        for i in range(8):
            j = (i + 1) % 8
            mat = "under" if (si >= 2 and i in (3, 4)) else "dark"
            surface.face((a[i], a[j], b[j], b[i]), mat)
    surface.close_at_pole(c_rings[-1], (0.0, 0.352, 1.142), "dark", reverse=False)

    # 2. Tucked, taller rounded cheek-jaw collar (`mantis_faction` -> white when wild, sky-cyan when controlled!)
    #    Tighter width (wm <= 0.158) and taller vertical curve so front/back views show cute compact ear-cheeks
    #    instead of flat horizontal saucer wings!
    jaw_stations = (
        (-0.150, 1.245, 1.135, 0.125, 0.088),  # 0: rear cheek sweep rising behind dark crest
        (-0.075, 1.210, 1.072, 0.160, 0.122),  # 1: rounded cheek pads (peeking neatly out left & right!)
        ( 0.025, 1.170, 1.058, 0.145, 0.108),  # 2: lower jaw body
        ( 0.110, 1.140, 1.065, 0.095, 0.072),  # 3: front chin taper under visor
    )

    def jaw_ring(st):
        y, zt, zb, wm, wb = st
        zm = 0.52 * zt + 0.48 * zb
        return [
            ( 0.0, y, zt),
            ( wm * 0.78, y, zt - 0.010),
            ( wm,  y, zm),
            ( wb,  y, zb + 0.012),
            ( 0.0, y, zb),
            (-wb,  y, zb + 0.012),
            (-wm,  y, zm),
            (-wm * 0.78, y, zt - 0.010),
        ]

    j_rings = [surface.ring(jaw_ring(st)) for st in jaw_stations]
    surface.close_at_pole(j_rings[0], (0.0, -0.178, 1.195), "faction", reverse=True)
    for a, b in zip(j_rings[:-1], j_rings[1:]):
        for i in range(8):
            j = (i + 1) % 8
            surface.face((a[i], a[j], b[j], b[i]), "faction")
    surface.close_at_pole(j_rings[-1], (0.0, 0.148, 1.098), "faction", reverse=False)

def part_entry(obj, motion, pivot, beat=0.0, swing=0.0, weapon=None, parent=None, max_turn=None):
    entry = {
        "model": f"Models/{obj.name}.obj",
        "motion": motion,
        "pivot": blender_to_isorim_pivot(pivot),
        "beat": beat,
        "swing": swing,
        "weapon": weapon,
        "parent": parent,
    }
    if max_turn is not None:
        entry["maxTurn"] = max_turn
    return entry

def combined_bounds(stats):
    return {
        axis: [min(s["bounds_blender"][axis][0] for s in stats),
               max(s["bounds_blender"][axis][1] for s in stats)]
        for axis in ("x", "y_north", "z_up")
    }
