"""Read-only reference derivative, vendored locally for reproducible Batch 1 builds.
Source: /home/txc_king/dev/MechModel/.local/scripts/centipede/build_centipede_burner.py
SHA256: 8a8da5ce5195ee87a649fd2778bf8a9a589517e913238a553e269894a4973b8c
"""
import math
import bpy
import bmesh
from mathutils import Vector
from batch1_common import *
PREFIX="unused_"
PALETTE = {
    "centipede_shell": (0.905, 0.895, 0.850),
    "centipede_shell_shade": (0.775, 0.770, 0.730),
    "centipede_faction": (0.905, 0.895, 0.850),
    "centipede_dark": (0.215, 0.225, 0.235),
    "centipede_under": (0.165, 0.175, 0.185),
    "centipede_fang": (0.285, 0.295, 0.305),
    "centipede_lens": (0.085, 0.095, 0.105),
    "centipede_lens_rim": (0.155, 0.165, 0.175),
    "centipede_lens_hi": (0.480, 0.500, 0.520),
    "centipede_gun_body": (0.590, 0.545, 0.485),
    "centipede_gun_dark": (0.245, 0.250, 0.260),
    "centipede_gun_core": (0.720, 0.880, 0.960),
    # Burner-specific materials
    "centipede_burner_vent": (0.815, 0.355, 0.135),
    "centipede_gun_steel": (0.460, 0.470, 0.480),
}

HOOD_PARAMS = (0.740, 0.560, 0.765, 0.545, 0.145)

TILES = (
    (0.692, 0.520, 0.692, 0.115, 0.165),   # seg2
    (0.646, 0.482, 0.642, -0.190, 0.150),  # seg3
    (0.590, 0.444, 0.584, -0.470, 0.132),  # seg4
    (0.528, 0.405, 0.520, -0.715, 0.112),  # seg5
)

HOOD_SECTION = (
    (0.455, 0.725),
    (0.270, 0.932),
    (0.080, 1.000),
    (-0.060, 1.000),
    (-0.230, 0.920),
    (-0.310, 0.835),
)

TILE_SECTION = (
    (0.260, 0.855),
    (0.198, 0.928),
    (0.078, 0.990),
    (-0.052, 1.000),
    (-0.188, 0.936),
    (-0.285, 0.882),
)

SEG2_WIDTH_OFFSETS = (0.012, 0.018, 0.0, -0.004, 0.0, 0.0)

HOOD_ARC = (0, 16, 30, 54, 57, 81, 84, 106, 134)

HEAD_CENTER = (0.0, 0.700, 0.615)

HEAD_RADII = (0.555, 0.440, 0.530)

class Surface:
    """A mesh assembled from quad strips with closed ends."""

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
        self.face_materials.append("centipede_" + material)

    def bridge(self, a, b, material):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            self.face((a[i], a[j], b[j], b[i]), material)

    def close_at_pole(self, ring, point, material):
        pole = self.vertex(point)
        for i in range(len(ring)):
            self.face((ring[i], ring[(i + 1) % len(ring)], pole), material)

    def loft(self, rings, start, end, bands):
        rings = [self.ring(points) for points in rings]
        self.close_at_pole(rings[0], start, bands[0])
        for a, b, material in zip(rings[:-1], rings[1:], bands[1:-1], strict=True):
            self.bridge(a, b, material)
        self.close_at_pole(rings[-1], end, bands[-1])

    def object(self, suffix, materials):
        name = PREFIX + suffix
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.vertices, [], self.faces)
        slots = {name: i for i, name in enumerate(dict.fromkeys(self.face_materials))}
        for name in slots:
            mesh.materials.append(materials[name])
        for poly, name in zip(mesh.polygons, self.face_materials, strict=True):
            poly.material_index = slots[name]
        obj = bpy.data.objects.new(mesh.name, mesh)
        bpy.context.collection.objects.link(obj)
        return obj

def angles(count, phase=0.0):
    return [phase + math.tau * i / count for i in range(count)]

def belly(surface):
    """Smooth ground-hugging dark rounded underbelly."""
    stations = (
        (-1.120, 0.250, 0.220, 0.125),
        (-0.960, 0.375, 0.235, 0.215),
        (-0.720, 0.455, 0.270, 0.255),
        (-0.420, 0.515, 0.305, 0.290),
        (-0.080, 0.570, 0.340, 0.325),
        (0.260,  0.618, 0.365, 0.350),
        (0.580,  0.600, 0.360, 0.345),
        (0.850,  0.425, 0.320, 0.265),
    )
    around = angles(16, -math.pi / 2)
    rings = [
        surface.ring((rx * math.cos(a), y, cz + rz * math.sin(a)) for a in around)
        for y, rx, cz, rz in stations
    ]
    surface.close_at_pole(rings[0], (0.0, -1.210, 0.225), "under")
    for a, b in zip(rings, rings[1:]):
        for i, angle in enumerate(around):
            j = (i + 1) % len(around)
            material = "under" if math.sin(angle + math.pi / len(around)) < -0.58 else "dark"
            surface.face((a[i], a[j], b[j], b[i]), material)
    surface.close_at_pole(rings[-1], (0.0, 1.020, 0.305), "dark")

def add_flush_patch(surface, rings, i0, a_span, j0, c_span, point,
                    c_ang, c_col, r_ang, r_col, material):
    """Embed a smooth circular/oval colored patch flush into the carapace quad grid."""
    border = []
    border_params = []
    for step in range(c_span):
        border.append(rings[i0][j0 + step])
        border_params.append((-1.0, -1.0 + 2.0 * step / c_span))
    for step in range(a_span):
        border.append(rings[i0 + step][j0 + c_span])
        border_params.append((-1.0 + 2.0 * step / a_span, 1.0))
    for step in range(c_span):
        border.append(rings[i0 + a_span][j0 + c_span - step])
        border_params.append((1.0, 1.0 - 2.0 * step / c_span))
    for step in range(a_span):
        border.append(rings[i0 + a_span - step][j0])
        border_params.append((1.0 - 2.0 * step / a_span, -1.0))

    n_b = len(border_params)
    start_theta = math.atan2(border_params[0][1], border_params[0][0])
    inlay_pts = []
    for k in range(n_b):
        theta = start_theta - math.tau * k / n_b
        ang = c_ang + r_ang * math.cos(theta)
        col = c_col + r_col * math.sin(theta)
        inlay_pts.append(point(ang, col))

    inlay = surface.ring(inlay_pts)
    surface.bridge(border, inlay, "shell")
    hub = surface.vertex(point(c_ang, c_col))
    for k in range(n_b):
        surface.face((inlay[k], inlay[(k + 1) % n_b], hub), material)

def build_burner_hood(surface):
    """Build Seg 1 white hood with 6 flush orange-red thermal vent spots (3 symmetric pairs along front rim)."""
    width, spring, rise, center, lean = HOOD_PARAMS
    section = HOOD_SECTION
    half_arc = HOOD_ARC
    arc = [-a for a in reversed(half_arc[1:])] + list(half_arc)

    def point(degrees, column):
        i = min(int(column), len(section) - 2)
        fraction = column - i
        y, radial = (
            a + (b - a) * fraction for a, b in zip(section[i], section[i + 1])
        )
        angle = math.radians(degrees)
        c = math.cos(angle)
        hem = max(0.0, (abs(degrees) - 96.0) / (half_arc[-1] - 96.0)) ** 2
        radial *= 1.0 - 0.14 * hem
        x = width * radial * math.sin(angle)
        z = spring + rise * radial * c
        inner_lip = max(0.0, 1.0 - column)
        cheek = max(0.0, 1.0 - ((abs(degrees) - 102.0) / 34.0) ** 2)
        x -= math.copysign(0.055 * cheek * inner_lip, x)
        return x, center + y * (1.0 - 0.36 * hem) - lean * (1.0 - c), z

    rings = [surface.ring(point(a, j) for j in range(len(section))) for a in arc]

    # 6 front-rim orange-red thermal vents: 3 per side along cols [0..2] (hugging the front rim!)
    # Positioned forward (c_col ~0.86..0.90) & slightly higher (42 / 69 / 95 deg) so all 3 right-side vents
    # match vanilla_burner_front.png and stay 100% clear of the Inferno Cannon barrel.
    vent_specs = (
        (30, 54, 42.0, 0.86, 7.0, 0.38),
        (57, 81, 69.0, 0.88, 7.0, 0.38),
        (84, 106, 95.0, 0.90, 6.6, 0.37),
    )
    inlay_windows = []
    for side in (-1, 1):
        for a_lo, a_hi, c_ang, c_col, r_ang, r_col in vent_specs:
            start_ang = a_lo if side > 0 else -a_hi
            i0 = arc.index(start_ang)
            inlay_windows.append((i0, 1, 0, 2, (side * c_ang, c_col, r_ang, r_col)))

    skip_cells = set()
    for i0, a_span, j0, c_span, _ in inlay_windows:
        for ii in range(i0, i0 + a_span):
            for jj in range(j0, j0 + c_span):
                skip_cells.add((ii, jj))

    for i, (a, b) in enumerate(zip(rings, rings[1:])):
        for j in range(len(section)):
            if (i, j) in skip_cells:
                continue
            k = (j + 1) % len(section)
            material = "shell_shade" if j == 5 else "shell"
            surface.face((a[j], a[k], b[k], b[j]), material)

    for i0, a_span, j0, c_span, (c_ang, c_col, r_ang, r_col) in inlay_windows:
        add_flush_patch(surface, rings, i0, a_span, j0, c_span, point,
                        c_ang, c_col, r_ang, r_col, "burner_vent")

    for cap in (rings[0], rings[-1]):
        surface.face((cap[0], cap[1], cap[4], cap[5]), "shell_shade")
        surface.face((cap[1], cap[2], cap[3], cap[4]), "shell_shade")

def build_burner_tile(surface, seg_index, width, spring, rise, center, lean, *,
                      width_offsets=None, inner_crown_drop=0.0):
    """Build Seg 2..5 with crisp converging vanilla twin-U faction stripes (pure flush geometry, zero outline clutter!).

    Seg 2-3 carry both converging stripes; Seg 4 closes the inner U with a smooth 12-segment flush parabolic
    U-ribbon inlay across the dorsal crown; Seg 5 carries the outer U smoothly into Seg 6.
    """
    section = TILE_SECTION

    # Per-segment half-arc station pairs: (front_deg_at_col1, rear_deg_at_col4)
    # and which half-arc intervals (between index k and k+1, 0-based from crown 0) are painted 'faction'.
    if seg_index == 2:
        # Inner stripe ~23..35 deg, Outer stripe ~52..65 deg
        half_specs = (
            (0.0, 0.0),
            (23.0, 20.0),   # [1..2]: inner U stripe
            (35.0, 32.0),
            (52.0, 49.0),   # [3..4]: outer U stripe
            (65.0, 62.0),
            (90.0, 90.0),
            (111.0, 111.0),
            (130.0, 130.0),
        )
        stripe_bands = {1, 3}
        inner_u_inlay = False
    elif seg_index == 3:
        # Both stripes converge smoothly inward toward the spine
        half_specs = (
            (0.0, 0.0),
            (20.0, 12.5),   # [1..2]: inner U stripe converging into Seg 4 U-turn
            (32.0, 25.0),
            (49.0, 42.0),   # [3..4]: outer U stripe converging
            (62.0, 55.0),
            (86.0, 86.0),
            (109.0, 109.0),
            (130.0, 130.0),
        )
        stripe_bands = {1, 3}
        inner_u_inlay = False
    elif seg_index == 4:
        # Crown window [-27..+27 deg] (cols 0..4) hosts a smooth curved parabolic inner U-ribbon inlay!
        # Outer U stripe continues converging along [3..4].
        half_specs = (
            (0.0, 0.0),
            (14.0, 14.0),
            (27.0, 27.0),
            (42.0, 34.0),   # [3..4]: outer U stripe converging into Seg 5
            (55.0, 47.0),
            (82.0, 82.0),
            (107.0, 107.0),
            (130.0, 130.0),
        )
        stripe_bands = {3}
        inner_u_inlay = True
    else:  # seg_index == 5
        # Only outer U stripe continues converging cleanly into Seg 6 egg tail
        half_specs = (
            (0.0, 0.0),
            (18.0, 16.0),
            (34.0, 24.0),   # [2..3]: outer U stripe entering Seg 6
            (47.0, 38.0),
            (72.0, 72.0),
            (94.0, 94.0),
            (113.0, 113.0),
            (130.0, 130.0),
        )
        stripe_bands = {2}
        inner_u_inlay = False

    # Mirror to full symmetric arc [-130 .. 0 .. +130]
    full_specs = [(-f, -r) for f, r in reversed(half_specs[1:])] + list(half_specs)
    mid_idx = len(half_specs) - 1  # index of 0 deg

    def degree_at(spec, col):
        f_deg, r_deg = spec
        t = max(0.0, min(1.0, (col - 1.0) / 3.0))
        return f_deg + (r_deg - f_deg) * t

    def point(degrees, column):
        i = min(int(column), len(section) - 2)
        fraction = column - i
        y, radial = (
            a + (b - a) * fraction for a, b in zip(section[i], section[i + 1])
        )
        angle = math.radians(degrees)
        c = math.cos(angle)
        hem = max(0.0, (abs(degrees) - 96.0) / (130.0 - 96.0)) ** 2
        radial *= 1.0 - 0.14 * hem
        local_width = width
        if width_offsets is not None:
            local_width += (1.0 - fraction) * width_offsets[i] + fraction * width_offsets[i + 1]
        x = local_width * radial * math.sin(angle)
        z = spring + rise * radial * c
        inner_lip = max(0.0, 1.0 - column)
        z -= inner_crown_drop * max(0.0, c) ** 2 * inner_lip
        return x, center + y * (1.0 - 0.36 * hem) - lean * (1.0 - c), z

    rings = [
        surface.ring(point(degree_at(spec, j), j) for j in range(len(section)))
        for spec in full_specs
    ]

    skip_cells = set()
    if inner_u_inlay:
        # Skip the crown quad window spanning rings [mid_idx-2 .. mid_idx+2] (-27..+27 deg) and cols 0..3
        for ii in range(mid_idx - 2, mid_idx + 2):
            for jj in range(4):
                skip_cells.add((ii, jj))

    for i, (a, b) in enumerate(zip(rings, rings[1:])):
        # Map segment interval i to symmetric half-index h (0 = closest to crown 0 deg)
        h = (i - mid_idx) if i >= mid_idx else (mid_idx - 1 - i)
        for j in range(len(section)):
            if (i, j) in skip_cells:
                continue
            k = (j + 1) % len(section)
            if j == 5:
                material = "shell_shade"
            elif j in (0, 1, 2, 3, 4) and h in stripe_bands:
                # Full continuous stripe across the visible outer carapace (cols 0..4)
                material = "faction"
            else:
                material = "shell"
            surface.face((a[j], a[k], b[k], b[j]), material)

    if inner_u_inlay:
        # Smooth 12-segment flush parabolic U-ribbon across Seg 4 dorsal crown!
        # Outer window perimeter B[0..12] (CCW when viewed from +Z):
        # left edge (-27, j=0..4), rear edge (j=4, -27..+27), right edge (+27, j=4..0)
        b_path = [
            rings[mid_idx - 2][0], rings[mid_idx - 2][1], rings[mid_idx - 2][2],
            rings[mid_idx - 2][3], rings[mid_idx - 2][4],
            rings[mid_idx - 1][4], rings[mid_idx][4], rings[mid_idx + 1][4],
            rings[mid_idx + 2][4], rings[mid_idx + 2][3], rings[mid_idx + 2][2],
            rings[mid_idx + 2][1], rings[mid_idx + 2][0],
        ]
        # Symmetric smooth outer U edge O[0..12] (O[0]=B[0] at -27,0; O[12]=B[12] at +27,0)
        half_o = (
            (-25.2, 0.85), (-23.2, 1.75), (-19.8, 2.60),
            (-14.8, 3.28), (-7.8, 3.66), (0.0, 3.78),
        )
        o_coords = list(half_o) + [(-d, c) for d, c in reversed(half_o[:-1])]
        o_path = [b_path[0]] + [surface.vertex(point(d, c)) for d, c in o_coords] + [b_path[-1]]

        # Symmetric smooth inner U edge I[0..12] (I[0]=(-14,0); I[12]=(+14,0))
        half_i = (
            (-12.8, 0.60), (-11.0, 1.25), (-8.6, 1.82),
            (-5.8, 2.22), (-2.9, 2.44), (0.0, 2.52),
        )
        i_coords = list(half_i) + [(-d, c) for d, c in reversed(half_i[:-1])]
        i_path = (
            [rings[mid_idx - 1][0]]
            + [surface.vertex(point(d, c)) for d, c in i_coords]
            + [rings[mid_idx + 1][0]]
        )

        # 1. Outer white shell margin between B and O
        surface.face((b_path[0], b_path[1], o_path[1]), "shell")
        for k in range(1, 11):
            surface.face((b_path[k], b_path[k + 1], o_path[k + 1], o_path[k]), "shell")
        surface.face((b_path[11], b_path[12], o_path[11]), "shell")

        # 2. Smooth curved cyan/faction U-ribbon between O and I
        for k in range(12):
            surface.face((o_path[k], o_path[k + 1], i_path[k + 1], i_path[k]), "faction")

        # 3. Inner white shell pocket inside the U connected to crown front vertex (0, col=0)
        front_mid = rings[mid_idx][0]
        for k in range(12):
            surface.face((i_path[k], i_path[k + 1], front_mid), "shell")

    for cap in (rings[0], rings[-1]):
        surface.face((cap[0], cap[1], cap[4], cap[5]), "shell_shade")
        surface.face((cap[1], cap[2], cap[3], cap[4]), "shell_shade")

def build_burner_tail(surface):
    """Build Seg 6 plump egg tail with a smooth 14-segment flush curved outer U-stripe sweeping its rear dome."""
    cx, cy, cz = (0.0, -0.920, 0.450)
    rx, ry, rz = (0.470, 0.380, 0.430)

    # Latitudes from rear (-76 deg, near rear pole) to front (+48 deg, tucked under Seg 5)
    latitudes = (-76.0, -54.0, -30.0, -4.0, 22.0, 48.0)
    # 16 symmetric radial stations (0 deg = top crown +Z, + = right +X, - = left -X)
    # Ordered CCW around +Y (looking from +Y toward -Y: 0 -> -24 -> -48 -> ... -> 180 -> ... -> +48 -> +24)
    # Wait: match original egg() winding where a = pi/2 + tau*i/sides -> cos(a) goes 0 -> -1 -> 0 -> +1
    # That means i increases toward -X (left) first! Let's keep crown_deg going 0 -> -24 -> ... -> -180 -> +165 -> ... -> +24!
    crown_angles = (
        0.0, -24.0, -48.0, -72.0, -96.0, -120.0, -144.0, -165.0,
        180.0, 165.0, 144.0, 120.0, 96.0, 72.0, 48.0, 24.0,
    )
    sides = len(crown_angles)

    def tail_pt(crown_deg, lat_deg):
        lat = math.radians(lat_deg)
        c, s = math.cos(lat), math.sin(lat)
        ang = math.radians(crown_deg)
        return (
            cx + rx * c * math.sin(ang),
            cy + ry * s,
            cz + rz * c * math.cos(ang),
        )

    rings = [
        surface.ring(tail_pt(cd, lat_deg) for cd in crown_angles)
        for lat_deg in latitudes
    ]

    # Top U-window covers crown_deg in [-48..+48] across all 5 latitude bands (li = 0..4):
    # Indices in crown_angles: +48 is 14, +24 is 15, 0 is 0, -24 is 1, -48 is 2.
    # So window radial edges (i -> (i+1)%sides) are i in {14, 15, 0, 1}.
    window_i = {14, 15, 0, 1}

    surface.close_at_pole(rings[0], (cx, cy - ry, cz), "shell")
    for li, (a_ring, b_ring) in enumerate(zip(rings[:-1], rings[1:])):
        for i in range(sides):
            if i in window_i:
                continue
            j = (i + 1) % sides
            surface.face((a_ring[i], a_ring[j], b_ring[j], b_ring[i]), "shell")
    surface.close_at_pole(rings[-1], (cx, cy + ry, cz), "shell")

    # Smooth 14-segment flush curved outer U-ribbon sweeping cleanly down around the rear dome!
    # Outer window border B[0..14] going CCW viewed from outside (+Z/-Y):
    # Left (-48, index 2) from front (li=5) down to rear (li=0),
    # Rear (li=0) from -48 (2) -> -24 (1) -> 0 (0) -> +24 (15) -> +48 (14),
    # Right (+48, index 14) from rear (li=0) up to front (li=5).
    b_path = [
        rings[5][2], rings[4][2], rings[3][2], rings[2][2], rings[1][2], rings[0][2],
        rings[0][1], rings[0][0], rings[0][15],
        rings[0][14], rings[1][14], rings[2][14], rings[3][14], rings[4][14], rings[5][14],
    ]

    # Smooth outer U edge O[0..14] on exact ellipsoid surface (reaches lat=-70 deg near rear pole!)
    half_o = (
        (-42.5, 22.0), (-37.5, -2.0), (-31.5, -24.0),
        (-24.0, -44.0), (-15.5, -59.0), (-7.5, -67.5), (0.0, -70.5),
    )
    o_coords = list(half_o) + [(-cd, lt) for cd, lt in reversed(half_o[:-1])]
    o_path = [b_path[0]] + [surface.vertex(tail_pt(cd, lt)) for cd, lt in o_coords] + [b_path[-1]]

    # Smooth inner U edge I[0..14] on exact ellipsoid surface (trough at lat=-44 deg!)
    half_i = (
        (-23.0, 22.0), (-20.0, 1.0), (-16.2, -16.0),
        (-12.2, -29.0), (-8.0, -37.5), (-3.8, -42.2), (0.0, -44.0),
    )
    i_coords = list(half_i) + [(-cd, lt) for cd, lt in reversed(half_i[:-1])]
    i_path = [rings[5][1]] + [surface.vertex(tail_pt(cd, lt)) for cd, lt in i_coords] + [rings[5][15]]

    # 1. Outer white shell margin between B and O
    surface.face((b_path[0], b_path[1], o_path[1]), "shell")
    for k in range(1, 13):
        surface.face((b_path[k], b_path[k + 1], o_path[k + 1], o_path[k]), "shell")
    surface.face((b_path[13], b_path[14], o_path[13]), "shell")

    # 2. Smooth sweeping outer U-ribbon (`faction`) between O and I
    for k in range(14):
        surface.face((o_path[k], o_path[k + 1], i_path[k + 1], i_path[k]), "faction")

    # 3. Inner white shell pocket inside U: fan around a dome crest vertex so the surface stays plump (no chord dip!)
    front_mid = rings[5][0]
    inner_hub = surface.vertex(tail_pt(0.0, 2.0))
    pocket_loop = [*i_path, front_mid]
    for k in range(len(pocket_loop)):
        surface.face((pocket_loop[k], pocket_loop[(k + 1) % len(pocket_loop)], inner_hub), "shell")

def egg(surface, center, radii, latitudes, sides, material):
    x, y, z = center
    rx, ry, rz = radii
    around = angles(sides)
    rings = []
    for degrees in latitudes:
        latitude = math.radians(degrees)
        c, s = math.cos(latitude), math.sin(latitude)
        rings.append([
            (x + rx * c * math.cos(a), y + ry * s, z + rz * c * math.sin(a))
            for a in around
        ])
    surface.loft(rings, (x, y - ry, z), (x, y + ry, z), [material] * (len(rings) + 1))

def tube(surface, start, stations, end, sides, across, bands):
    centers = [Vector(start), *(Vector(s[0]) for s in stations), Vector(end)]
    across = Vector(across)
    rings = []
    for i, (_, ra, rb) in enumerate(stations, 1):
        tangent = (centers[i + 1] - centers[i - 1]).normalized()
        axis_b = tangent.cross(across).normalized()
        axis_a = axis_b.cross(tangent).normalized()
        rings.append([
            centers[i] + axis_a * (ra * math.cos(a)) + axis_b * (rb * math.sin(a))
            for a in angles(sides)
        ])
    surface.loft(rings, start, end, bands)

def head_y(x, z):
    _, y, cz = HEAD_CENTER
    rx, ry, rz = HEAD_RADII
    inside = max(1e-4, 1.0 - (x / rx) ** 2 - ((z - cz) / rz) ** 2)
    return y + ry * math.sqrt(inside)

def optic(surface, x, z, rx, rz, sides, profile, peak, bands, *, glint=False):
    rings = []
    for scale, depth in profile:
        ring = []
        for a in angles(sides):
            px = x + rx * scale * math.cos(a)
            pz = z + rz * scale * math.sin(a)
            ring.append((px, head_y(px, pz) + depth, pz))
        rings.append(surface.ring(ring))
    y = head_y(x, z)
    surface.close_at_pole(rings[0], (x, y - 0.068, z), bands[0])
    for k, (a, b) in enumerate(zip(rings, rings[1:]), 1):
        if glint and k == len(rings) - 1:
            add_optic_glint(surface, a, b)
        else:
            surface.bridge(a, b, bands[k])
    surface.close_at_pole(rings[-1], (x, y + peak, z), bands[-1])

def add_optic_glint(surface, outer, inner):
    start = 1
    for i in range(len(outer)):
        if i == start or i == start + 1:
            continue
        j = (i + 1) % len(outer)
        surface.face((outer[i], outer[j], inner[j], inner[i]), "lens")
    a = outer[start:start + 3]
    b = inner[start:start + 3]
    rim = [*a, *reversed(b)]
    ahead = [Vector(surface.vertices[i]) for i in a]
    center = [Vector(surface.vertices[i]) for i in b]

    def point(u, v, lift):
        i = int(u)
        first = ahead[i].lerp(ahead[i + 1], u - i)
        second = center[i].lerp(center[i + 1], u - i)
        p = first.lerp(second, v)
        p.y += lift
        return p

    profile = (
        (0.12, 0.24), (0.96, 0.08), (1.84, 0.22),
        (1.90, 0.70), (1.04, 0.93), (0.10, 0.72),
    )
    inlay = surface.ring(point(u, v, 0.006) for u, v in profile)
    surface.bridge(rim, inlay, "lens")
    hub = surface.vertex(point(1.0, 0.49, 0.010))
    for i in (0, 2, 4):
        surface.face((inlay[i], inlay[i + 1], inlay[(i + 2) % 6], hub), "lens_hi")

def build_burner_head(surface):
    """Plump round dark dome head with ONE bold, large circular 3D main optic (no sub-optics!) + cute curved tusks."""
    egg(surface, HEAD_CENTER, HEAD_RADII, (-62, -32, 0, 32, 62), 16, "dark")

    # Single large round cyclops optic dome (matches vanilla_burner_front.png & vanilla_burner_side.png!)
    optic(
        surface, 0.0, 0.715, 0.222, 0.236, 14,
        ((0.88, -0.044), (1.00, 0.005), (0.80, 0.036), (0.54, 0.066)),
        0.084, ("lens_rim", "lens_rim", "lens_rim", "lens", "lens"), glint=True,
    )

    for side in (-1, 1):
        tube(
            surface,
            (side * 0.232, 0.960, 0.455),
            (
                ((side * 0.214, 1.032, 0.370), 0.078, 0.068),
                ((side * 0.188, 1.064, 0.255), 0.068, 0.059),
                ((side * 0.136, 1.084, 0.165), 0.038, 0.037),
            ),
            (side * 0.095, 1.072, 0.125),
            6, (0, 1, 0), ["fang"] * 4,
        )
        egg(surface, (side * 0.348, 0.852, 0.348), (0.072, 0.118, 0.105), (-37, 26), 6, "lens_rim")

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
