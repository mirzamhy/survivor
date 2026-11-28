"""Modular Zombie Apocalypse Environment Kit (14 pure-tri low-poly assets + assembled Battleground Diorama).

All modular builders ground cleanly at Z = 0.0 in Blender meters (1 BU = 1m):
  - Cracked Ground & Road : env_ground_cracked_earth, env_road_cracked_asphalt, env_rubble_crater
  - Ruined Buildings/Walls: env_building_ruined_corner, env_building_ruined_store, env_wall_ruined_brick
  - Overgrown Foliage     : env_grass_clump_tall, env_overgrown_bush, env_dead_tree
  - Street Props & Cover  : env_wrecked_car, env_jersey_barrier, env_sandbag_barricade,
                            env_street_lamp_broken, env_fire_barrel
"""
import math
import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

from mesh_utils import (
    add_box,
    add_cone,
    add_cylinder,
    apply_box_uvs,
    apply_sharp_smooth_bmesh,
    finalize_mesh,
    loft_rings,
    ring_ellipse,
)


def _add_grass_blade(bm, x, y, z, height=0.36, width=0.045, yaw=0.0, lean=0.14, mat_idx=0):
    """Build a crisp 2-segment tapered low-poly grass blade rising from (x, y, z)."""
    ca, sa = math.cos(yaw), math.sin(yaw)
    hw = width * 0.5
    mw = width * 0.30
    pts0 = (
        Vector((x - sa * hw, y + ca * hw, z)),
        Vector((x + sa * hw, y - ca * hw, z)),
    )
    mid_off = lean * 0.35
    pts1 = (
        Vector((x + ca * mid_off - sa * mw, y + sa * mid_off + ca * mw, z + height * 0.55)),
        Vector((x + ca * mid_off + sa * mw, y + sa * mid_off - ca * mw, z + height * 0.55)),
    )
    tip = Vector((x + ca * lean, y + sa * lean, z + height))

    v0a = bm.verts.new(pts0[0])
    v0b = bm.verts.new(pts0[1])
    v1a = bm.verts.new(pts1[0])
    v1b = bm.verts.new(pts1[1])
    vt = bm.verts.new(tip)
    for tri in ((v0a, v0b, v1b), (v0a, v1b, v1a), (v1a, v1b, vt)):
        try:
            f = bm.faces.new(tri)
            f.material_index = mat_idx
        except ValueError:
            pass


def _add_grass_patch(bm, cx, cy, cz, count=10, spread=0.28, h_min=0.16, h_max=0.42,
                     idx_dry=0, idx_lush=0, seed=1):
    """Scatter low-poly grass blades radially around (cx, cy, cz)."""
    for i in range(count):
        h1 = ((i * 73 + seed * 37) % 97) / 97.0
        h2 = ((i * 41 + seed * 19) % 89) / 89.0
        h3 = ((i * 29 + seed * 53) % 79) / 79.0
        ang = 2.0 * math.pi * ((i / max(1, count)) + 0.17 * h1)
        r = spread * (0.18 + 0.82 * h2)
        gx = cx + math.cos(ang) * r
        gy = cy + math.sin(ang) * r
        gh = h_min + (h_max - h_min) * h3
        gw = 0.032 + 0.025 * h1
        mat_i = idx_dry if (i % 3 == 0) else idx_lush
        _add_grass_blade(bm, gx, gy, cz, height=gh, width=gw, yaw=ang, lean=gh * 0.34, mat_idx=mat_i)


def _add_stone_chunk(bm, center, radius, sx=1.0, sy=0.82, sz=0.58, yaw=0.0, tilt=0.15, mat_idx=0):
    """Create a jagged faceted rubble/stone chunk around `center`."""
    add_box(
        bm,
        center=center,
        size=(radius * 2.0 * sx, radius * 2.0 * sy, radius * 1.4 * sz),
        rot=(tilt, tilt * 0.6, yaw),
        bevel=radius * 0.22,
        taper_top=(0.74, 0.70),
        mat_idx=mat_idx,
    )


def _add_broken_glass_window(bm, center, width, height, depth=0.08, along_x=True,
                             materials_map=None, frame_mat=0, glass_mat=0, board_mat=0,
                             boarded=True, seed=1):
    """Recessed ruined window opening with frame, jagged glass shards, and optional diagonal boards."""
    cx, cy, cz = center
    rot_z = 0.0 if along_x else math.pi * 0.5
    # Window sill & lintel
    add_box(bm, (cx, cy, cz - height * 0.5 - 0.04), (width + 0.16, depth + 0.10, 0.08),
            rot=(0.0, 0.0, rot_z), mat_idx=frame_mat)
    add_box(bm, (cx, cy, cz + height * 0.5 + 0.04), (width + 0.16, depth + 0.10, 0.08),
            rot=(0.0, 0.0, rot_z), mat_idx=frame_mat)
    # Dark interior backing recess
    add_box(bm, (cx, cy, cz), (width * 0.94, depth * 0.35, height * 0.94),
            rot=(0.0, 0.0, rot_z), mat_idx=frame_mat)

    # Jagged broken glass shards sticking out from bottom/top/sides
    shard_offsets = (-0.34, -0.10, 0.18, 0.36)
    for k, frac in enumerate(shard_offsets):
        sh = height * (0.22 + 0.14 * ((k + seed) % 3))
        dx = frac * width if along_x else 0.0
        dy = 0.0 if along_x else frac * width
        sz_off = -height * 0.5 + sh * 0.5 if k % 2 == 0 else height * 0.5 - sh * 0.45
        add_box(
            bm,
            (cx + dx, cy + dy, cz + sz_off),
            (width * 0.16, 0.018, sh),
            rot=(0.0, 0.12 * (1 if k % 2 == 0 else -1), rot_z),
            taper_top=(0.25, 0.8),
            mat_idx=glass_mat,
        )

    if boarded:
        n_boards = 2 if width < 1.2 else 3
        for b in range(n_boards):
            bz = cz + (-0.28 + 0.28 * b) * height
            tilt_y = 0.12 * (1 if (b + seed) % 2 == 0 else -1)
            px = width * 1.12
            if along_x:
                add_box(bm, (cx, cy - depth * 0.55, bz), (px, 0.045, 0.14),
                        rot=(0.0, tilt_y, 0.0), mat_idx=board_mat)
            else:
                add_box(bm, (cx - depth * 0.55, cy, bz), (px, 0.045, 0.14),
                        rot=(0.0, tilt_y, math.pi * 0.5), mat_idx=board_mat)


# ---------------------------------------------------------------------------
# 1. CRACKED GROUND & RUINED ROAD (3 Tiles)
# ---------------------------------------------------------------------------
def build_env_ground_cracked_earth(materials, idx_map, collection=None, name="Env_Ground_CrackedEarth"):
    """4.0m x 4.0m parched cracked-earth tile with tilted 3D soil plates, fissure gaps, stones & weeds."""
    bm = bmesh.new()
    m_soil = idx_map["Mat_Env_SoilCracked"]
    m_dark = idx_map["Mat_Env_ConcreteDark"]
    m_dry = idx_map["Mat_Env_GrassDry"]
    m_lush = idx_map["Mat_Env_GrassLush"]

    # Subsurface dark trench floor so gaps between cracked plates show deep 3D fissures
    add_box(bm, (0.0, 0.0, -0.055), (4.0, 4.0, 0.09), mat_idx=m_dark)

    # 4x4 grid of irregular cracked earth plates with physical crack gaps & slight tilt
    step = 0.98
    for ix in range(4):
        for iy in range(4):
            cx = -1.47 + ix * step
            cy = -1.47 + iy * step
            h_seed = ((ix * 13 + iy * 29) % 17) / 17.0
            rx = 0.90 - 0.06 * ((ix + iy) % 2)
            ry = 0.90 - 0.06 * ((ix * 2 + iy) % 2)
            pz = -0.004 + 0.008 * h_seed
            tx = (h_seed - 0.5) * 0.055
            ty = (((ix * 7 + iy * 11) % 13) / 13.0 - 0.5) * 0.055
            add_box(
                bm,
                (cx, cy, pz),
                (rx, ry, 0.042),
                rot=(tx, ty, 0.03 * (h_seed - 0.5)),
                bevel=0.014,
                taper_top=(0.94, 0.94),
                mat_idx=m_soil,
            )

    # Scattered cracked rocks + dry weeds emerging out of fissures
    stones = [(-1.05, 0.52, 0.11), (0.48, -1.02, 0.13), (1.12, 0.98, 0.09), (-0.48, -0.50, 0.08)]
    for k, (sx, sy, sr) in enumerate(stones):
        _add_stone_chunk(bm, (sx, sy, sr * 0.42), sr, yaw=k * 0.8, mat_idx=m_dark)

    crack_weeds = [(-0.98, -0.02), (0.02, 0.98), (0.98, -0.96), (-0.02, -0.98), (0.96, 0.02)]
    for k, (wx, wy) in enumerate(crack_weeds):
        _add_grass_patch(bm, wx, wy, -0.01, count=6, spread=0.18, h_min=0.14, h_max=0.34,
                         idx_dry=m_dry, idx_lush=m_lush, seed=k + 3)

    obj, tris = finalize_mesh(name, bm, materials, collection=collection)
    apply_box_uvs(obj, tex_scale=0.45)
    return obj, tris


def build_env_road_cracked_asphalt(materials, idx_map, collection=None, name="Env_Road_CrackedAsphalt"):
    """6.0m x 6.0m ruined city avenue: cracked asphalt slabs, potholes, broken yellow line, curbs & drain."""
    bm = bmesh.new()
    m_asph = idx_map["Mat_Env_AsphaltCracked"]
    m_soil = idx_map["Mat_Env_SoilCracked"]
    m_conc = idx_map["Mat_Env_ConcreteCracked"]
    m_dark = idx_map["Mat_Env_ConcreteDark"]
    m_line = idx_map["Mat_Env_RoadStripe"]
    m_metal = idx_map["Mat_Env_MetalScrap"]
    m_dry = idx_map["Mat_Env_GrassDry"]
    m_lush = idx_map["Mat_Env_GrassLush"]

    # Sub-road cracked earth bed (shows inside potholes & slab seams)
    add_box(bm, (0.0, 0.0, -0.045), (6.0, 6.0, 0.07), mat_idx=m_soil)

    # Central walkable asphalt avenue (X in [-3, 3], Y in [-2.35, 2.35]), flush at Z=0.0 with pothole depressions
    add_box(bm, (0.0, 0.0, -0.016), (6.0, 4.72, 0.032), mat_idx=m_asph)

    # Recessed 3D pothole earth patches & broken asphalt rim lips (kept away from central combat lane Y=0)
    for px, py, sx, sy in ((-0.85, -1.55, 0.95, 0.62), (1.05, 1.52, 1.05, 0.68)):
        add_box(bm, (px, py, 0.002), (sx, sy, 0.010), bevel=0.02, mat_idx=m_soil)
        _add_stone_chunk(bm, (px - sx * 0.35, py + 0.12, 0.024), 0.10, yaw=px, mat_idx=m_dark)
        _add_stone_chunk(bm, (px + sx * 0.28, py - 0.10, 0.022), 0.08, yaw=py, mat_idx=m_conc)

    # Faded yellow dashed center road stripes
    for sx in (-2.05, 0.05, 2.10):
        add_box(bm, (sx, 0.02, 0.004), (1.15, 0.12, 0.008),
                rot=(0.0, 0.0, 0.015 * sx), mat_idx=m_line)

    # Raised cracked concrete curbs & segmented sidewalks along +Y and -Y edges
    for side in (-1.0, 1.0):
        for kx in (-2.25, -0.75, 0.75, 2.25):
            drop = 0.012 if (kx == 0.75 and side > 0) else 0.0
            add_box(
                bm,
                (kx, side * 2.66, 0.040 - drop),
                (1.45, 0.64, 0.10),
                rot=(side * 0.015, 0.01 * kx, 0.0),
                bevel=0.012,
                mat_idx=m_conc,
            )
        # Weeds sprouting from the asphalt-curb expansion seam
        _add_grass_patch(bm, -1.50, side * 2.32, 0.005, count=7, spread=0.22,
                         h_min=0.14, h_max=0.36, idx_dry=m_dry, idx_lush=m_lush, seed=int(side + 5))
        _add_grass_patch(bm, 1.48, side * 2.34, 0.005, count=6, spread=0.20,
                         h_min=0.14, h_max=0.32, idx_dry=m_dry, idx_lush=m_lush, seed=int(side + 11))

    # Storm drain grate recessed at front-right curb
    add_box(bm, (-0.75, -2.26, 0.012), (0.68, 0.36, 0.025), mat_idx=m_dark)
    for gx in (-0.98, -0.84, -0.70, -0.56):
        add_box(bm, (gx, -2.26, 0.024), (0.045, 0.28, 0.012), mat_idx=m_metal)

    obj, tris = finalize_mesh(name, bm, materials, collection=collection)
    apply_box_uvs(obj, tex_scale=0.36)
    return obj, tris


def build_env_rubble_crater(materials, idx_map, collection=None, name="Env_Rubble_Crater"):
    """3.2m x 3.2m impact rubble mound: cracked earth rim, shattered concrete slabs, bricks, bent rebar & weeds."""
    bm = bmesh.new()
    m_soil = idx_map["Mat_Env_SoilCracked"]
    m_conc = idx_map["Mat_Env_ConcreteCracked"]
    m_dark = idx_map["Mat_Env_ConcreteDark"]
    m_brick = idx_map["Mat_Env_BrickRuined"]
    m_rust = idx_map["Mat_Env_RustHeavy"]
    m_dry = idx_map["Mat_Env_GrassDry"]
    m_lush = idx_map["Mat_Env_GrassLush"]

    # Base dirt berm & crater ring chunks
    add_box(bm, (0.0, 0.0, 0.03), (2.9, 2.7, 0.08), bevel=0.12, taper_top=(0.82, 0.82), mat_idx=m_soil)
    for k in range(8):
        ang = (2.0 * math.pi * k) / 8.0
        r = 0.85 + 0.18 * (k % 2)
        _add_stone_chunk(
            bm,
            (math.cos(ang) * r, math.sin(ang) * r, 0.14 + 0.04 * (k % 3)),
            radius=0.34 + 0.06 * (k % 2),
            sx=1.35, sy=0.95, sz=0.48,
            yaw=ang + 0.5, tilt=0.22 * (1 if k % 2 == 0 else -1),
            mat_idx=m_conc if k % 2 == 0 else m_dark,
        )

    # Stacked central concrete slab shards & scattered red bricks
    add_box(bm, (-0.18, 0.12, 0.28), (1.10, 0.72, 0.18), rot=(0.24, -0.32, 0.45), bevel=0.02, mat_idx=m_conc)
    add_box(bm, (0.28, -0.18, 0.24), (0.88, 0.60, 0.15), rot=(-0.20, 0.36, -0.30), bevel=0.02, mat_idx=m_dark)
    for bi, (bx, by, bz, byaw) in enumerate((
        (-0.55, -0.38, 0.14, 0.3), (0.58, 0.42, 0.12, -0.6), (-0.10, -0.62, 0.10, 1.1),
        (0.15, 0.55, 0.16, 0.7), (-0.72, 0.22, 0.10, -0.9),
    )):
        add_box(bm, (bx, by, bz), (0.24, 0.12, 0.08), rot=(0.1, 0.2 * (bi % 2), byaw), mat_idx=m_brick)

    # Protruding bent iron rebar rods from broken slabs
    for p0, p1 in (
        ((-0.25, 0.15, 0.28), (-0.52, 0.36, 0.72)),
        ((0.20, -0.10, 0.24), (0.48, -0.35, 0.64)),
        ((0.05, 0.25, 0.28), (0.24, 0.58, 0.58)),
    ):
        add_cylinder(bm, p0, p1, 0.015, 0.013, segments=5, mat_idx=m_rust)

    _add_grass_patch(bm, -0.92, -0.82, 0.06, count=8, spread=0.28, idx_dry=m_dry, idx_lush=m_lush, seed=21)
    _add_grass_patch(bm, 0.88, 0.75, 0.06, count=7, spread=0.25, idx_dry=m_dry, idx_lush=m_lush, seed=25)

    obj, tris = finalize_mesh(name, bm, materials, collection=collection)
    apply_box_uvs(obj, tex_scale=0.65)
    return obj, tris


# ---------------------------------------------------------------------------
# 2. RUINED BUILDINGS & BROKEN WALLS (3 Structures)
# ---------------------------------------------------------------------------
def build_env_building_ruined_corner(materials, idx_map, collection=None, name="Env_Building_RuinedCorner"):
    """5.2m x 4.8m x 6.4m 2-story ruined brick/concrete building with blown upper corner, rebar, boarded windows & vines."""
    bm = bmesh.new()
    m_brick = idx_map["Mat_Env_BrickRuined"]
    m_conc = idx_map["Mat_Env_ConcreteCracked"]
    m_dark = idx_map["Mat_Env_ConcreteDark"]
    m_wood = idx_map["Mat_Env_WoodPlank"]
    m_glass = idx_map["Mat_Env_GlassBroken"]
    m_rust = idx_map["Mat_Env_RustHeavy"]
    m_lush = idx_map["Mat_Env_GrassLush"]
    m_dry = idx_map["Mat_Env_GrassDry"]

    # Ground plinth foundation (Z=0..0.24) + interior dark floor slab
    add_box(bm, (0.0, 0.0, 0.12), (5.20, 4.80, 0.24), bevel=0.015, mat_idx=m_dark)

    # Corner structural concrete pillars
    for px, py, ph in (
        (-2.35, -2.15, 6.15), (2.35, -2.15, 3.85),
        (-2.35,  2.15, 6.15), (2.35,  2.15, 5.20),
    ):
        add_box(bm, (px, py, ph * 0.5), (0.42, 0.42, ph), bevel=0.012, mat_idx=m_conc)

    # First-floor ruined brick walls (Z=0.24..3.15)
    # Front wall (-Y): left solid pier, central doorway gap (Z=0.24..2.35), right window wall
    add_box(bm, (-1.40, -2.15, 1.70), (1.72, 0.28, 2.92), mat_idx=m_brick)
    add_box(bm, ( 0.00, -2.15, 2.75), (1.20, 0.28, 0.82), mat_idx=m_brick)  # header above doorway
    add_box(bm, ( 1.40, -2.15, 0.72), (1.72, 0.28, 0.96), mat_idx=m_brick)  # below right window
    add_box(bm, ( 1.40, -2.15, 2.78), (1.72, 0.28, 0.74), mat_idx=m_brick)  # above right window
    add_box(bm, ( 0.72, -2.15, 1.78), (0.36, 0.28, 1.26), mat_idx=m_brick)
    add_box(bm, ( 2.08, -2.15, 1.78), (0.36, 0.28, 1.26), mat_idx=m_brick)

    # Left (-X) & Back (+Y) lower & second floor masonry walls
    add_box(bm, (-2.35, 0.0, 3.15), (0.28, 4.10, 5.82), mat_idx=m_brick)
    add_box(bm, ( 0.00, 2.15, 2.85), (4.45, 0.28, 5.22), mat_idx=m_brick)
    # Right (+X) lower wall + partial jagged collapsed upper wall
    add_box(bm, ( 2.35, 0.0, 1.70), (0.28, 4.10, 2.92), mat_idx=m_brick)
    add_box(bm, ( 2.35, 1.10, 4.05), (0.28, 1.95, 1.85), mat_idx=m_brick)

    # Second floor concrete belt course & broken floor slab at Z=3.15 (with collapsed front-right bay)
    add_box(bm, (0.0, 0.0, 3.16), (4.96, 4.56, 0.20), mat_idx=m_dark)
    add_box(bm, (-1.10, 0.40, 3.22), (2.75, 3.70, 0.16), mat_idx=m_conc)

    # Upper story (-Y front wall left half standing up to Z=6.15, jagged collapse on right half)
    add_box(bm, (-1.20, -2.15, 3.62), (2.10, 0.28, 0.76), mat_idx=m_brick)
    add_box(bm, (-1.20, -2.15, 5.65), (2.10, 0.28, 0.92), mat_idx=m_brick)
    add_box(bm, (-2.00, -2.15, 4.62), (0.50, 0.28, 1.24), mat_idx=m_brick)
    add_box(bm, (-0.42, -2.15, 4.62), (0.52, 0.28, 1.24), mat_idx=m_brick)
    # Stepped ruined brick teeth at collapsed corner edge
    for kx, ky, kh in ((-0.05, -2.15, 4.15), (0.45, -2.15, 3.75), (2.35, -0.25, 3.60), (0.95, 2.15, 5.50)):
        add_box(bm, (kx, ky, kh * 0.5 + 1.55), (0.44, 0.30, kh - 3.0), rot=(0.0, 0.05, 0.0), mat_idx=m_brick)

    # Partial collapsed concrete roof overhang + bent rebar embedded cleanly in broken slab edges
    add_box(bm, (-1.25, 0.25, 6.18), (2.65, 4.35, 0.22), rot=(0.04, -0.06, 0.0), mat_idx=m_dark)
    for rx, ry in ((-0.08, -1.55), (-0.02, -0.45), (-0.02, 0.75)):
        add_cylinder(bm, (rx, ry, 6.20), (rx + 0.42, ry - 0.10, 6.32), 0.016, 0.012, segments=5, mat_idx=m_rust)
    for rx, ry in ((0.22, -1.35), (0.24, -0.55), (0.22, 0.45)):
        add_cylinder(bm, (rx, ry, 3.22), (rx + 0.44, ry - 0.16, 3.06), 0.015, 0.012, segments=5, mat_idx=m_rust)

    # Windows with shattered glass & barricade boards
    _add_broken_glass_window(bm, (1.40, -2.15, 1.78), 1.05, 1.18, depth=0.30, along_x=True,
                             frame_mat=m_dark, glass_mat=m_glass, board_mat=m_wood, boarded=True, seed=1)
    _add_broken_glass_window(bm, (-1.20, -2.15, 4.62), 1.05, 1.18, depth=0.30, along_x=True,
                             frame_mat=m_dark, glass_mat=m_glass, board_mat=m_wood, boarded=True, seed=2)
    _add_broken_glass_window(bm, (-2.35, -0.45, 1.78), 1.15, 1.18, depth=0.30, along_x=False,
                             frame_mat=m_dark, glass_mat=m_glass, board_mat=m_wood, boarded=True, seed=3)

    # Exterior rusted drainage pipe & AC box
    add_cylinder(bm, (-2.55, -1.45, 0.24), (-2.55, -1.45, 5.75), 0.065, 0.065, segments=6, mat_idx=m_rust)
    add_box(bm, (-2.68, 0.95, 2.35), (0.42, 0.68, 0.50), rot=(0.06, -0.05, 0.0), mat_idx=m_rust)

    # Base rubble pile, spilled wood boards & climbing ivy/weeds
    for rx, ry, rr in ((-1.75, -2.42, 0.22), (0.65, -2.38, 0.18), (2.48, -1.85, 0.26), (1.95, -2.42, 0.20)):
        _add_stone_chunk(bm, (rx, ry, rr * 0.42), rr, yaw=rx * 1.3, mat_idx=m_conc if rr > 0.21 else m_brick)
    add_box(bm, (-0.10, -2.55, 0.06), (0.95, 0.16, 0.045), rot=(0.05, 0.0, 0.35), mat_idx=m_wood)
    _add_grass_patch(bm, -2.25, -2.45, 0.02, count=10, spread=0.32, h_min=0.18, h_max=0.48,
                     idx_dry=m_dry, idx_lush=m_lush, seed=7)
    _add_grass_patch(bm, 2.45, -2.25, 0.02, count=8, spread=0.28, h_min=0.16, h_max=0.40,
                     idx_dry=m_dry, idx_lush=m_lush, seed=13)
    # Climbing wall moss/vine clusters
    for vx, vy, vz in ((-2.48, -1.95, 1.45), (-2.48, -1.80, 2.55), (-2.15, -2.30, 3.25)):
        add_box(bm, (vx, vy, vz), (0.28, 0.42, 0.68), rot=(0.1, 0.2, 0.3), bevel=0.05, mat_idx=m_lush)

    obj, tris = finalize_mesh(name, bm, materials, collection=collection)
    apply_box_uvs(obj, tex_scale=0.52)
    return obj, tris


def build_env_building_ruined_store(materials, idx_map, collection=None, name="Env_Building_RuinedStore"):
    """5.6m x 4.4m x 4.2m abandoned corner shop: plaster/brick facade, rusted corrugated awning, boarded windows & roof vent."""
    bm = bmesh.new()
    m_plast = idx_map["Mat_Env_PlasterDamaged"]
    m_brick = idx_map["Mat_Env_BrickRuined"]
    m_dark = idx_map["Mat_Env_ConcreteDark"]
    m_rust = idx_map["Mat_Env_RustHeavy"]
    m_wood = idx_map["Mat_Env_WoodPlank"]
    m_glass = idx_map["Mat_Env_GlassBroken"]
    m_dry = idx_map["Mat_Env_GrassDry"]
    m_lush = idx_map["Mat_Env_GrassLush"]

    # Foundation pad & brick lower wainscot (Z=0..0.95)
    add_box(bm, (0.0, 0.0, 0.10), (5.60, 4.40, 0.20), mat_idx=m_dark)
    add_box(bm, (0.0, 0.0, 0.56), (5.42, 4.22, 0.72), mat_idx=m_brick)

    # Main plaster storefront shell with open door bay at right-front
    add_box(bm, (-0.58, -1.96, 2.25), (4.10, 0.26, 2.68), mat_idx=m_plast)  # left-center front
    add_box(bm, ( 2.38, -1.96, 2.25), (0.58, 0.26, 2.68), mat_idx=m_plast)  # right corner pier
    add_box(bm, ( 1.72, -1.96, 3.12), (0.88, 0.26, 0.96), mat_idx=m_plast)  # header above shop door
    add_box(bm, (-2.58,  0.00, 2.25), (0.26, 4.18, 2.68), mat_idx=m_plast)
    add_box(bm, ( 2.58,  0.00, 2.25), (0.26, 4.18, 2.68), mat_idx=m_plast)
    add_box(bm, ( 0.00,  1.96, 2.25), (5.40, 0.26, 2.68), mat_idx=m_plast)

    # Damaged roof deck + broken parapet wall + rusted rooftop HVAC unit & crooked sign frame
    add_box(bm, (0.0, 0.0, 3.66), (5.48, 4.28, 0.18), mat_idx=m_dark)
    add_box(bm, (-1.15, -2.00, 3.94), (3.10, 0.22, 0.38), mat_idx=m_brick)
    add_box(bm, ( 1.80, -2.00, 3.84), (1.60, 0.22, 0.20), rot=(0.0, 0.06, 0.0), mat_idx=m_brick)
    add_box(bm, (-2.62,  0.30, 3.92), (0.22, 3.45, 0.36), mat_idx=m_brick)
    add_box(bm, (-1.20,  0.55, 4.02), (1.15, 0.92, 0.56), mat_idx=m_rust)

    # Slanted corrugated rusted shop awning (-Y front, Z=2.58)
    add_box(bm, (0.0, -2.52, 2.56), (5.25, 0.98, 0.07), rot=(0.24, -0.03, 0.0), mat_idx=m_rust)
    for ax in (-2.20, -0.60, 1.00, 2.35):
        add_cylinder(bm, (ax, -2.08, 2.75), (ax, -2.92, 2.46), 0.025, 0.022, segments=5, mat_idx=m_dark)

    # Wide storefront boarded windows & crooked overhead sign
    _add_broken_glass_window(bm, (-1.65, -1.96, 1.72), 1.45, 1.25, depth=0.30, along_x=True,
                             frame_mat=m_dark, glass_mat=m_glass, board_mat=m_wood, boarded=True, seed=4)
    _add_broken_glass_window(bm, ( 0.10, -1.96, 1.72), 1.35, 1.25, depth=0.30, along_x=True,
                             frame_mat=m_dark, glass_mat=m_glass, board_mat=m_wood, boarded=True, seed=5)
    add_box(bm, (-0.35, -2.14, 3.42), (2.70, 0.09, 0.52), rot=(0.0, 0.07, 0.0), mat_idx=m_wood)

    # Front curb rubble & weeds
    for sx, sy, sr in ((-2.45, -2.35, 0.20), (1.15, -2.28, 0.16), (2.55, -2.22, 0.18)):
        _add_stone_chunk(bm, (sx, sy, sr * 0.42), sr, mat_idx=m_brick)
    _add_grass_patch(bm, -2.10, -2.30, 0.02, count=9, spread=0.30, h_min=0.16, h_max=0.42,
                     idx_dry=m_dry, idx_lush=m_lush, seed=19)
    _add_grass_patch(bm, 2.40, -2.25, 0.02, count=7, spread=0.24, h_min=0.14, h_max=0.36,
                     idx_dry=m_dry, idx_lush=m_lush, seed=29)

    obj, tris = finalize_mesh(name, bm, materials, collection=collection)
    apply_box_uvs(obj, tex_scale=0.52)
    return obj, tris


def build_env_wall_ruined_brick(materials, idx_map, collection=None, name="Env_Wall_RuinedBrick"):
    """4.2m x 0.55m x 2.6m breached brick perimeter wall with concrete pilasters, stepped breach, rebar & weeds."""
    bm = bmesh.new()
    m_brick = idx_map["Mat_Env_BrickRuined"]
    m_conc = idx_map["Mat_Env_ConcreteCracked"]
    m_dark = idx_map["Mat_Env_ConcreteDark"]
    m_rust = idx_map["Mat_Env_RustHeavy"]
    m_dry = idx_map["Mat_Env_GrassDry"]
    m_lush = idx_map["Mat_Env_GrassLush"]

    # Ground strip & end pilasters
    add_box(bm, (0.0, 0.0, 0.08), (4.20, 0.54, 0.16), mat_idx=m_dark)
    add_box(bm, (-1.92, 0.0, 1.32), (0.38, 0.50, 2.48), mat_idx=m_conc)
    add_box(bm, ( 1.92, 0.0, 1.18), (0.38, 0.50, 2.20), mat_idx=m_conc)
    add_box(bm, (-1.92, 0.0, 2.58), (0.46, 0.56, 0.12), mat_idx=m_dark)

    # Breached brick segments leaving rugged V-gap around X=0.15
    add_box(bm, (-1.22, 0.0, 1.24), (1.06, 0.34, 2.18), mat_idx=m_brick)
    add_box(bm, (-0.52, 0.0, 0.90), (0.42, 0.34, 1.48), mat_idx=m_brick)
    add_box(bm, ( 0.15, 0.0, 0.42), (0.98, 0.34, 0.52), mat_idx=m_brick)  # low breach sill
    add_box(bm, ( 0.88, 0.0, 0.84), (0.52, 0.34, 1.36), mat_idx=m_brick)
    add_box(bm, ( 1.42, 0.0, 1.12), (0.64, 0.34, 1.92), mat_idx=m_brick)

    # Exposed horizontal rebar in breach & fallen brick pile around base
    add_cylinder(bm, (-0.50, 0.0, 1.15), (-0.18, 0.06, 1.10), 0.014, 0.012, segments=5, mat_idx=m_rust)
    add_cylinder(bm, (0.68, 0.0, 1.05), (0.32, -0.05, 0.98), 0.014, 0.012, segments=5, mat_idx=m_rust)
    for bx, by, br in ((-0.25, -0.40, 0.15), (0.28, 0.38, 0.16), (-0.78, 0.34, 0.12), (0.82, -0.36, 0.14)):
        _add_stone_chunk(bm, (bx, by, br * 0.40), br, yaw=bx * 1.4, mat_idx=m_brick)

    _add_grass_patch(bm, -0.90, -0.36, 0.02, count=8, spread=0.25, h_min=0.16, h_max=0.40,
                     idx_dry=m_dry, idx_lush=m_lush, seed=31)
    _add_grass_patch(bm, 0.15, 0.36, 0.02, count=7, spread=0.22, h_min=0.14, h_max=0.36,
                     idx_dry=m_dry, idx_lush=m_lush, seed=37)

    obj, tris = finalize_mesh(name, bm, materials, collection=collection)
    apply_box_uvs(obj, tex_scale=0.58)
    return obj, tris


# ---------------------------------------------------------------------------
# 3. OVERGROWN GRASS, SHRUBS & DEAD TREE (3 Foliage Assets)
# ---------------------------------------------------------------------------
def build_env_grass_clump_tall(materials, idx_map, collection=None, name="Env_Grass_ClumpTall"):
    """1.4m x 1.4m x 0.65m lush + dry overgrown apocalypse grass & weed tuft."""
    bm = bmesh.new()
    m_soil = idx_map["Mat_Env_SoilCracked"]
    m_dry = idx_map["Mat_Env_GrassDry"]
    m_lush = idx_map["Mat_Env_GrassLush"]

    add_box(bm, (0.0, 0.0, 0.018), (0.72, 0.68, 0.036), bevel=0.04, taper_top=(0.75, 0.75), mat_idx=m_soil)
    _add_grass_patch(bm, 0.0, 0.0, 0.015, count=26, spread=0.46, h_min=0.24, h_max=0.64,
                     idx_dry=m_dry, idx_lush=m_lush, seed=41)

    obj, tris = finalize_mesh(name, bm, materials, collection=collection)
    apply_box_uvs(obj, tex_scale=0.85)
    return obj, tris


def build_env_overgrown_bush(materials, idx_map, collection=None, name="Env_Overgrown_Bush"):
    """1.8m x 1.6m x 1.15m wild tangled apocalypse briar shrub with woody stems & faceted foliage canopy."""
    bm = bmesh.new()
    m_wood = idx_map["Mat_Env_WoodPlank"]
    m_lush = idx_map["Mat_Env_GrassLush"]
    m_dry = idx_map["Mat_Env_GrassDry"]
    m_soil = idx_map["Mat_Env_SoilCracked"]

    add_box(bm, (0.0, 0.0, 0.025), (0.85, 0.80, 0.05), bevel=0.04, taper_top=(0.78, 0.78), mat_idx=m_soil)
    # Crooked woody briar stems fanning from root core
    for p1 in ((-0.38, -0.22, 0.52), (0.42, -0.18, 0.56), (-0.12, 0.36, 0.48), (0.18, 0.30, 0.60)):
        add_cylinder(bm, (0.0, 0.0, 0.02), p1, 0.042, 0.018, segments=5, mat_idx=m_wood)

    # Faceted low-poly foliage clusters (lush + dry tips)
    blobs = (
        ((0.00,  0.00, 0.55), (0.95, 0.88, 0.74), 0.14, m_lush),
        ((-0.44, -0.16, 0.42), (0.64, 0.58, 0.52), 0.10, m_lush),
        (( 0.46,  0.14, 0.46), (0.66, 0.60, 0.54), 0.10, m_dry),
        ((-0.14,  0.40, 0.40), (0.58, 0.56, 0.48), 0.09, m_lush),
        (( 0.14, -0.38, 0.38), (0.56, 0.52, 0.46), 0.09, m_dry),
        (( 0.05,  0.04, 0.86), (0.58, 0.54, 0.44), 0.08, m_lush),
    )
    for k, (ctr, sz, bev, mat_i) in enumerate(blobs):
        add_box(bm, ctr, sz, rot=(0.18 * (k % 2), -0.15, k * 0.65),
                bevel=bev, taper_top=(0.82, 0.82), mat_idx=mat_i)

    _add_grass_patch(bm, 0.0, 0.0, 0.02, count=14, spread=0.68, h_min=0.18, h_max=0.45,
                     idx_dry=m_dry, idx_lush=m_lush, seed=55)

    obj, tris = finalize_mesh(name, bm, materials, collection=collection)
    apply_box_uvs(obj, tex_scale=0.80)
    return obj, tris


def build_env_dead_tree(materials, idx_map, collection=None, name="Env_Dead_Tree"):
    """3.2m x 3.0m x 5.4m gnarled leafless dead tree with root buttresses, twisted trunk & skeletal limbs."""
    bm = bmesh.new()
    m_bark = idx_map["Mat_Env_WoodPlank"]
    m_soil = idx_map["Mat_Env_SoilCracked"]
    m_dry = idx_map["Mat_Env_GrassDry"]
    m_lush = idx_map["Mat_Env_GrassLush"]

    add_box(bm, (0.0, 0.0, 0.04), (1.35, 1.25, 0.08), bevel=0.06, taper_top=(0.75, 0.75), mat_idx=m_soil)
    # 5 flaring root buttresses gripping ground
    for k in range(5):
        ang = (2.0 * math.pi * k) / 5.0 + 0.2
        add_cylinder(
            bm,
            (math.cos(ang) * 0.16, math.sin(ang) * 0.16, 0.52),
            (math.cos(ang) * 0.78, math.sin(ang) * 0.78, 0.01),
            0.13, 0.038, segments=5, mat_idx=m_bark,
        )

    # Segmented twisted main trunk up to fork at Z=2.65
    p0 = (0.00, 0.00, 0.02)
    p1 = (-0.08, 0.05, 1.35)
    p2 = (0.06, -0.04, 2.65)
    add_cylinder(bm, p0, p1, 0.28, 0.22, segments=6, mat_idx=m_bark)
    add_cylinder(bm, p1, p2, 0.22, 0.17, segments=6, mat_idx=m_bark)

    # Skeletal primary & secondary forked branches
    branches = [
        (p2, (-0.75, -0.35, 3.95), 0.14, 0.075),
        ((-0.75, -0.35, 3.95), (-1.42, -0.62, 5.15), 0.075, 0.022),
        ((-0.75, -0.35, 3.95), (-0.88,  0.32, 4.95), 0.065, 0.018),
        (p2, ( 0.85,  0.22, 4.05), 0.13, 0.068),
        (( 0.85,  0.22, 4.05), ( 1.48,  0.48, 5.35), 0.068, 0.020),
        (( 0.85,  0.22, 4.05), ( 1.05, -0.58, 4.82), 0.058, 0.018),
        (p2, (-0.12,  0.65, 3.85), 0.11, 0.055),
        ((-0.12,  0.65, 3.85), (-0.28,  1.22, 4.98), 0.055, 0.016),
        (p1, ( 0.55, -0.45, 2.35), 0.085, 0.028),
    ]
    for b0, b1, r0, r1 in branches:
        add_cylinder(bm, b0, b1, r0, r1, segments=5, mat_idx=m_bark)

    _add_grass_patch(bm, 0.0, 0.0, 0.03, count=12, spread=0.72, h_min=0.16, h_max=0.40,
                     idx_dry=m_dry, idx_lush=m_lush, seed=61)

    obj, tris = finalize_mesh(name, bm, materials, collection=collection)
    apply_box_uvs(obj, tex_scale=0.68)
    return obj, tris


# ---------------------------------------------------------------------------
# 4. STREET PROPS & TACTICAL COVER (5 Props)
# ---------------------------------------------------------------------------
def _add_car_wheel_profile(bm, wx, wy, wz, radius=0.33, width=0.22, camber=0.0,
                           side_out=1.0, m_tire=0, m_rim=0, m_hub=0):
    """Profiled 12-seg stylized car wheel: beveled tire tread, dished rim pocket, lug hub & 4 spokes."""
    segs = 12
    r_rim = radius * 0.58
    r_inner_rim = radius * 0.48
    hw = width * 0.5
    s_in = -side_out
    ca_c, sa_c = math.cos(camber), math.sin(camber)

    def _wpt(y_off, rad, ang):
        lx = math.cos(ang) * rad
        lz = math.sin(ang) * rad
        # Tilt around X axis for broken/deflated axle camber
        ry = y_off * ca_c - lz * sa_c
        rz = y_off * sa_c + lz * ca_c
        return (wx + lx, wy + ry, wz + rz)

    # Outer & inner tire tread rings (sidewall shoulder -> tread -> inside wall)
    tire_stations = (
        (side_out * (hw * 0.84), r_rim),
        (side_out * hw,          radius * 0.90),
        (side_out * (hw * 0.72), radius),
        (s_in     * (hw * 0.72), radius),
        (s_in     * hw,          radius * 0.90),
        (s_in     * (hw * 0.84), r_rim),
    )
    tire_rings = [[_wpt(yo, rr, 2.0 * math.pi * k / segs) for k in range(segs)] for yo, rr in tire_stations]
    loft_rings(bm, tire_rings, close_caps=(False, False), mat_idx=m_tire)

    # Recessed alloy wheel dish on outside face + solid dark back disk on inside
    dish_stations = (
        (side_out * (hw * 0.84), r_rim),
        (side_out * (hw * 0.36), r_inner_rim),
        (side_out * (hw * 0.56), radius * 0.22),
    )
    dish_rings = [[_wpt(yo, rr, 2.0 * math.pi * k / segs) for k in range(segs)] for yo, rr in dish_stations]
    loft_rings(bm, dish_rings, close_caps=(False, True), mat_idx=m_rim, cap_mat=m_hub)

    back_ring = [_wpt(s_in * (hw * 0.84), r_rim, 2.0 * math.pi * k / segs) for k in range(segs)]
    try:
        bf = bm.faces.new([bm.verts.new(p) for p in back_ring])
        bf.material_index = m_tire
        bmesh.ops.recalc_face_normals(bm, faces=[bf])
    except ValueError:
        pass

    # 4 recessed spoke bars across the rim dish for unmistakable silhouette read
    for sk in range(4):
        ang = sk * (math.pi * 0.5) + 0.39
        p0 = _wpt(side_out * (hw * 0.54), radius * 0.16, ang)
        p1 = _wpt(side_out * (hw * 0.62), r_rim * 0.92, ang)
        add_cylinder(bm, p0, p1, 0.022, 0.018, segments=4, mat_idx=m_rim)


def _build_sedan_topology(bm, m_body, m_door, m_roof, m_rust, m_metal, m_well, m_glass,
                          m_tire, m_rim, m_light_f, m_light_r, m_beacon_r=0, m_beacon_b=0,
                          is_police=False):
    """Build procedural sedan/interceptor topology with wheel-arch cutouts, tumblehome cabin & interior."""
    # Longitudinal lower stations: (x, z_bot, z_waist, z_top, half_w_top, is_arch_cutout)
    stations = [
        (-2.02, 0.38, 0.64, 0.84, 0.77, False),  # 0 rear tail
        (-1.67, 0.34, 0.65, 0.85, 0.82, True),   # 1 rear arch back start
        (-1.59, 0.55, 0.68, 0.85, 0.82, True),   # 2 rear arch shoulder back
        (-1.43, 0.68, 0.75, 0.86, 0.82, True),   # 3 rear arch upper back
        (-1.28, 0.72, 0.78, 0.86, 0.82, True),   # 4 rear arch crown
        (-1.13, 0.68, 0.75, 0.86, 0.82, True),   # 5 rear arch upper front
        (-0.97, 0.55, 0.68, 0.86, 0.82, True),   # 6 rear arch shoulder front
        (-0.89, 0.34, 0.63, 0.86, 0.82, True),   # 7 rocker sill rear
        (-0.08, 0.34, 0.63, 0.86, 0.82, False),  # 8 B-pillar door seam
        ( 0.58, 0.34, 0.63, 0.85, 0.82, False),  # 9 A-pillar cowl
        ( 0.89, 0.34, 0.63, 0.84, 0.82, True),   # 10 front arch back start
        ( 0.97, 0.55, 0.68, 0.83, 0.82, True),   # 11 front arch shoulder back
        ( 1.13, 0.68, 0.74, 0.82, 0.81, True),   # 12 front arch upper back
        ( 1.28, 0.71, 0.76, 0.81, 0.81, True),   # 13 front arch crown
        ( 1.43, 0.67, 0.73, 0.79, 0.80, True),   # 14 front arch upper front
        ( 1.59, 0.54, 0.66, 0.77, 0.79, True),   # 15 front arch shoulder front
        ( 1.67, 0.34, 0.61, 0.76, 0.78, True),   # 16 front valance corner
        ( 2.02, 0.38, 0.58, 0.72, 0.73, False),  # 17 sloped front nose
    ]

    # Inner floorpan & chassis backbone backing wheel wells
    add_box(bm, (0.0, 0.0, 0.36), (3.88, 1.06, 0.14), mat_idx=m_well)
    # Dark inner wheel-well backing shells behind all 4 wheel cutouts
    for ax in (-1.28, 1.28):
        add_box(bm, (ax, 0.0, 0.56), (0.86, 1.08, 0.42), mat_idx=m_well)

    def _side_y(st_idx, hw_top, z_val, is_bot=False):
        if 7 <= st_idx <= 9 and not is_bot:
            return hw_top + 0.035  # subtle muscular door barrel flare at waist
        return hw_top + (0.025 if not is_bot else -0.015)

    # Build sculpted left (+Y) and right (-Y) outer body flanks with arch openings
    side_top_verts = {1: [], -1: []}
    arch_indices = (list(range(1, 8)), list(range(10, 17)))

    for sy in (-1.0, 1.0):
        s_sign = 1 if sy > 0 else -1
        cols = []
        for idx, (sx, zb, zm, zt, hwt, _) in enumerate(stations):
            yb = sy * _side_y(idx, hwt, zb, is_bot=True)
            ym = sy * _side_y(idx, hwt, zm, is_bot=False)
            yt = sy * hwt
            vb = bm.verts.new((sx, yb, zb))
            vm = bm.verts.new((sx, ym, zm))
            vt = bm.verts.new((sx, yt, zt))
            cols.append((vb, vm, vt))
            side_top_verts[s_sign].append(vt)

        for idx in range(len(stations) - 1):
            is_door = 7 <= idx <= 8
            mat_seg = m_door if is_door else (m_rust if (not is_police and idx in (13, 14) and sy < 0) else m_body)
            a0, a1, a2 = cols[idx]
            b0, b1, b2 = cols[idx + 1]
            # Order winding so outward normal faces +/-Y
            quads = ((a0, b0, b1, a1), (a1, b1, b2, a2)) if sy < 0 else ((b0, a0, a1, b1), (b1, a1, a2, b2))
            for q in quads:
                try:
                    f = bm.faces.new(q)
                    f.material_index = mat_seg
                except ValueError:
                    pass

        # Extrude inner dark wheel-well pocket + flared eyebrow lip around each arch opening
        for arch_grp in arch_indices:
            inner_pts = []
            flare_outer = []
            flare_inner = []
            ax_ctr = stations[arch_grp[3]][0]
            az_ctr = 0.33
            for k in arch_grp:
                vb = cols[k][0]
                vx, vy, vz = vb.co.x, vb.co.y, vb.co.z
                inner_pts.append(bm.verts.new((vx, sy * 0.54, vz)))
                dx, dz = vx - ax_ctr, vz - az_ctr
                dl = max(0.05, math.hypot(dx, dz))
                flare_outer.append(bm.verts.new((vx + (dx / dl) * 0.032, vy + sy * 0.036, max(0.34, vz + (dz / dl) * 0.032))))
                flare_inner.append(vb)
            for j in range(len(arch_grp) - 1):
                i0, i1 = cols[arch_grp[j]][0], cols[arch_grp[j + 1]][0]
                w0, w1 = inner_pts[j], inner_pts[j + 1]
                f_q = (i0, w0, w1, i1) if sy < 0 else (w0, i0, i1, w1)
                try:
                    fw = bm.faces.new(f_q)
                    fw.material_index = m_well
                except ValueError:
                    pass
                o0, o1 = flare_outer[j], flare_outer[j + 1]
                l0, l1 = flare_inner[j], flare_inner[j + 1]
                fl_q = (o0, o1, l1, l0) if sy < 0 else (o1, o0, l0, l1)
                try:
                    ff = bm.faces.new(fl_q)
                    ff.material_index = m_rust if (not is_police and ax_ctr > 0 and sy < 0) else m_body
                except ValueError:
                    pass

        # Rocker sill bar & 2 side door handles per side
        add_box(bm, (0.0, sy * 0.81, 0.34), (1.76, 0.06, 0.07), mat_idx=m_metal)
        for hx in (-0.36, 0.24):
            add_box(bm, (hx, sy * 0.86, 0.72), (0.14, 0.035, 0.04), mat_idx=m_metal)

    # Bridge top deck from trunk to hood + rear & front end fascias
    l_tops = side_top_verts[1]
    r_tops = side_top_verts[-1]
    for idx in range(len(stations) - 1):
        # Leave central hood engine bay recessed under popped hood for non-police wrecked car
        q_top = (r_tops[idx], r_tops[idx + 1], l_tops[idx + 1], l_tops[idx])
        m_top = m_well if (not is_police and 10 <= idx <= 15) else (m_body if idx < 7 or idx >= 9 else m_well)
        try:
            ft = bm.faces.new(q_top)
            ft.material_index = m_top
        except ValueError:
            pass

    # Rear & front vertical tail/nose fascia plates
    try:
        # Rear plate
        r_v0 = bm.verts.new((-2.02, -0.76, 0.38))
        r_v1 = bm.verts.new((-2.02,  0.76, 0.38))
        fb = bm.faces.new((r_v0, r_tops[0], l_tops[0], r_v1))
        fb.material_index = m_body
        # Front nose fascia
        f_v0 = bm.verts.new((2.02, -0.72, 0.38))
        f_v1 = bm.verts.new((2.02,  0.72, 0.38))
        fn = bm.faces.new((f_v1, l_tops[-1], r_tops[-1], f_v0))
        fn.material_index = m_body
    except ValueError:
        pass

    # Recessed front radiator grille + 3 horizontal steel grille slats + recessed headlight/taillight buckets
    add_box(bm, (2.01, 0.0, 0.56), (0.05, 0.90, 0.22), mat_idx=m_well)
    for gz in (0.50, 0.56, 0.62):
        add_box(bm, (2.035, 0.0, gz), (0.025, 0.86, 0.024), mat_idx=m_metal)
    for hy_s in (-1.0, 1.0):
        # Front recessed headlight bezel & lens
        add_box(bm, (2.01, hy_s * 0.57, 0.59), (0.05, 0.26, 0.14), mat_idx=m_well)
        add_box(bm, (2.03, hy_s * 0.57, 0.59), (0.025, 0.21, 0.10), mat_idx=m_light_f)
        # Rear taillight bezel & lens
        add_box(bm, (-2.01, hy_s * 0.58, 0.66), (0.05, 0.28, 0.14), mat_idx=m_well)
        add_box(bm, (-2.03, hy_s * 0.58, 0.66), (0.025, 0.24, 0.10), mat_idx=m_light_r)

    # Engine block inside open bay + popped crooked hood (or buckled squad hood)
    if not is_police:
        add_box(bm, (1.36, 0.0, 0.72), (0.66, 0.68, 0.24), mat_idx=m_metal)
        add_box(bm, (1.34, 0.0, 0.86), (0.52, 0.38, 0.08), mat_idx=m_rust)
        add_box(bm, (1.34, 0.0, 0.93), (1.12, 1.46, 0.045), rot=(0.02, -0.17, 0.0), bevel=0.015, mat_idx=m_rust)
    else:
        add_box(bm, (1.34, 0.0, 0.84), (1.12, 1.46, 0.045), rot=(0.0, -0.06, 0.0), bevel=0.015, mat_idx=m_body)

    # Contoured front & rear bumpers + rusted tailpipe
    add_box(bm, ( 2.09, 0.0, 0.41), (0.15, 1.64, 0.15), rot=(0.04 if not is_police else 0.0, 0.0, -0.02), bevel=0.022, mat_idx=m_metal)
    add_box(bm, (-2.09, 0.0, 0.41), (0.15, 1.66, 0.15), rot=(-0.03 if not is_police else 0.0, 0.0, 0.02), bevel=0.022, mat_idx=m_metal)
    add_cylinder(bm, (-1.85, -0.52, 0.32), (-2.16, -0.54, 0.30), 0.042, 0.045, segments=6, mat_idx=m_rust)

    # 3D Interior silhouette inside open cabin (dashboard, steering wheel, front seats & rear bench)
    add_box(bm, (0.42, 0.0, 0.89), (0.34, 1.32, 0.18), mat_idx=m_well)
    add_cylinder(bm, (0.38, 0.34, 0.93), (0.24, 0.34, 1.02), 0.11, 0.11, segments=8, mat_idx=m_well)
    for sy_off in (-0.34, 0.34):
        add_box(bm, (-0.18, sy_off, 0.98), (0.14, 0.42, 0.46), rot=(0.0, -0.18, 0.0), bevel=0.02, mat_idx=m_well)
    add_box(bm, (-0.86, 0.0, 0.96), (0.22, 1.24, 0.42), rot=(0.0, -0.14, 0.0), mat_idx=m_well)

    # Tapered Cabin Roof & Sculpted A / B / C Pillars (~78% Tumblehome inward slope)
    add_box(bm, (-0.36, 0.0, 1.33), (1.36, 1.26, 0.08), bevel=0.025, taper_top=(0.94, 0.92), mat_idx=m_roof)
    # Contoured pillar beams connecting beltline (half_w=0.79, z=0.84) -> roof rail (half_w=0.61, z=1.32)
    pillar_specs = (
        # A-pillars (sloped rearward)
        (( 0.62, -0.77, 0.84), ( 0.24, -0.60, 1.31), 0.055, m_body),
        (( 0.62,  0.77, 0.84), ( 0.24,  0.60, 1.31), 0.055, m_body),
        # B-pillars
        ((-0.14, -0.78, 0.85), (-0.18, -0.61, 1.31), 0.050, m_door),
        ((-0.14,  0.78, 0.85), (-0.18,  0.61, 1.31), 0.050, m_door),
        # Thick C-pillar sail beams
        ((-1.26, -0.77, 0.84), (-0.98, -0.60, 1.31), 0.075, m_body),
        ((-1.26,  0.77, 0.84), (-0.98,  0.60, 1.31), 0.075, m_body),
    )
    for p0, p1, rad, mat_p in pillar_specs:
        add_cylinder(bm, p0, p1, rad, rad * 0.88, segments=4, mat_idx=mat_p)

    # Left & right side mirrors + windshield wipers + shattered corner windshield glass
    for sy in (-1.0, 1.0):
        add_box(bm, (0.52, sy * 0.83, 0.91), (0.08, 0.09, 0.04), mat_idx=m_metal)
        add_box(bm, (0.50, sy * 0.90, 0.93), (0.11, 0.13, 0.09), bevel=0.015, mat_idx=m_body)
    for wy_w in (-0.30, 0.26):
        add_cylinder(bm, (0.64, wy_w, 0.87), (0.48, wy_w + 0.22, 1.05), 0.012, 0.010, segments=4, mat_idx=m_metal)
    add_box(bm, (0.45, -0.44, 0.97), (0.025, 0.42, 0.24), rot=(0.0, -0.48, 0.0), taper_top=(0.5, 0.3), mat_idx=m_glass)
    add_box(bm, (0.45,  0.46, 1.15), (0.025, 0.34, 0.18), rot=(0.0, -0.48, 0.0), taper_top=(0.5, 0.4), mat_idx=m_glass)

    # 4 Profiled Wheels seated cleanly inside the wheel-arch cutouts
    wheel_specs = (
        ( 1.28, -0.75, 0.16 if not is_police else 0.0, -1.0),
        ( 1.28,  0.75, 0.0, 1.0),
        (-1.28, -0.75, 0.0, -1.0),
        (-1.28,  0.75, 0.0, 1.0),
    )
    for wx, wy, camber, s_out in wheel_specs:
        off_z = 0.06 * math.sin(abs(camber)) if camber else 0.0
        _add_car_wheel_profile(bm, wx, wy, 0.33 + off_z, radius=0.33, width=0.22, camber=camber,
                               side_out=s_out, m_tire=m_tire, m_rim=m_rim, m_hub=m_metal)

    # Police Patrol Hardware (open steel push-bumper ram bar, sculpted roof lightbar, spotlight & whip antenna)
    if is_police:
        for py in (-0.36, 0.36):
            add_box(bm, (2.18, py, 0.54), (0.09, 0.07, 0.46), bevel=0.012, mat_idx=m_metal)
            add_box(bm, (2.15, py * 1.52, 0.56), (0.06, 0.28, 0.06), mat_idx=m_metal)
        for pz in (0.46, 0.68):
            add_cylinder(bm, (2.18, -0.44, pz), (2.18, 0.44, pz), 0.032, 0.032, segments=6, mat_idx=m_metal)
        # Roof lightbar mounting bridge + beveled red / white / blue strobes
        add_box(bm, (-0.16,  0.00, 1.39), (0.20, 1.12, 0.05), mat_idx=m_metal)
        add_box(bm, (-0.16, -0.34, 1.44), (0.18, 0.40, 0.09), bevel=0.015, mat_idx=m_beacon_r)
        add_box(bm, (-0.16,  0.34, 1.44), (0.18, 0.40, 0.09), bevel=0.015, mat_idx=m_beacon_b)
        add_box(bm, (-0.16,  0.00, 1.44), (0.18, 0.22, 0.09), mat_idx=m_roof)
        # A-pillar spotlight & rear whip antenna
        add_cylinder(bm, (0.52, 0.78, 1.02), (0.64, 0.85, 1.05), 0.065, 0.075, segments=6, mat_idx=m_metal)
        add_cylinder(bm, (-1.62, 0.68, 0.85), (-1.78, 0.72, 1.72), 0.014, 0.006, segments=4, mat_idx=m_metal)


def build_env_wrecked_car(materials, idx_map, collection=None, name="Env_Wrecked_Car"):
    """4.3m x 1.85m x 1.42m stylized apocalypse sedan with wheel-arch cutouts, popped hood & dished wheels."""
    bm = bmesh.new()
    m_paint = idx_map["Mat_Env_CarPaintFaded"]
    m_rust = idx_map["Mat_Env_RustHeavy"]
    m_metal = idx_map["Mat_Env_MetalScrap"]
    m_glass = idx_map["Mat_Env_GlassBroken"]
    m_tire = idx_map["Mat_BootSole"]
    m_well = idx_map["Mat_Env_ConcreteDark"]
    m_amber = idx_map["Mat_Env_BarrelRed"]

    _build_sedan_topology(
        bm,
        m_body=m_paint, m_door=m_rust, m_roof=m_paint, m_rust=m_rust,
        m_metal=m_metal, m_well=m_well, m_glass=m_glass, m_tire=m_tire,
        m_rim=m_rust, m_light_f=m_glass, m_light_r=m_amber, is_police=False,
    )
    apply_sharp_smooth_bmesh(bm, angle_deg=38.0)
    obj, tris = finalize_mesh(name, bm, materials, collection=collection, preserve_smooth=True)
    apply_box_uvs(obj, tex_scale=0.85)
    return obj, tris


def build_env_jersey_barrier(materials, idx_map, collection=None, name="Env_Jersey_Barrier"):
    """2.2m x 0.65m x 0.92m cracked highway Jersey barrier with hazard stripes, chipped corner & rebar."""
    bm = bmesh.new()
    m_conc = idx_map["Mat_Env_ConcreteCracked"]
    m_dark = idx_map["Mat_Env_ConcreteDark"]
    m_haz = idx_map["Mat_Env_HazardYellow"]
    m_rust = idx_map["Mat_Env_RustHeavy"]
    m_dry = idx_map["Mat_Env_GrassDry"]
    m_lush = idx_map["Mat_Env_GrassLush"]

    # Stepped concrete Jersey profile extruded along X (length 2.15m)
    add_box(bm, (0.0, 0.0, 0.14), (2.15, 0.62, 0.28), bevel=0.015, taper_top=(0.98, 0.72), mat_idx=m_conc)
    add_box(bm, (0.0, 0.0, 0.56), (2.10, 0.38, 0.58), bevel=0.012, taper_top=(0.99, 0.60), mat_idx=m_conc)
    # Chipped upper end recess & faded yellow hazard stripe panels
    add_box(bm, (-0.72, 0.0, 0.76), (0.48, 0.28, 0.14), mat_idx=m_haz)
    add_box(bm, ( 0.68, 0.0, 0.76), (0.46, 0.28, 0.14), mat_idx=m_haz)
    add_cylinder(bm, (0.98, -0.05, 0.72), (1.18, -0.02, 0.78), 0.014, 0.011, segments=5, mat_idx=m_rust)
    add_cylinder(bm, (0.98,  0.05, 0.62), (1.14,  0.08, 0.64), 0.014, 0.011, segments=5, mat_idx=m_rust)
    _add_stone_chunk(bm, (0.92, -0.38, 0.08), 0.14, mat_idx=m_dark)
    _add_grass_patch(bm, -0.78, -0.38, 0.01, count=6, spread=0.18, h_min=0.12, h_max=0.30,
                     idx_dry=m_dry, idx_lush=m_lush, seed=71)

    obj, tris = finalize_mesh(name, bm, materials, collection=collection)
    apply_box_uvs(obj, tex_scale=0.95)
    return obj, tris


def build_env_sandbag_barricade(materials, idx_map, collection=None, name="Env_Sandbag_Barricade"):
    """2.6m x 0.95m x 1.05m curved 3-tier sandbag checkpoint with timber stakes & rusted scrap armor plate."""
    bm = bmesh.new()
    m_bag = idx_map["Mat_Env_Sandbag"]
    m_wood = idx_map["Mat_Env_WoodPlank"]
    m_rust = idx_map["Mat_Env_RustHeavy"]
    m_metal = idx_map["Mat_Env_MetalScrap"]

    # 3 staggered courses of plump faceted sandbags along a subtle defense arc
    rows = [
        (0.11, 5, 0.0),
        (0.32, 4, 0.08),
        (0.52, 4, -0.06),
        (0.72, 3, 0.05),
    ]
    for tier_idx, (bz, count, y_off) in enumerate(rows):
        span = 0.50
        x0 = -0.5 * (count - 1) * span
        for i in range(count):
            bx = x0 + i * span
            arc_y = 0.09 * (bx * bx) + y_off * 0.25
            add_box(
                bm,
                (bx, arc_y, bz),
                (0.49, 0.34, 0.21),
                rot=(0.04 * (i % 2), 0.03 * (tier_idx - 1), -0.18 * bx),
                bevel=0.05,
                taper_top=(0.90, 0.86),
                mat_idx=m_bag,
            )

    # Vertical wooden stabilization stakes & bolted rusted steel shield plate
    for sx in (-1.05, 0.0, 1.05):
        sy = 0.09 * (sx * sx) + 0.24
        add_cylinder(bm, (sx, sy, 0.0), (sx, sy, 0.98), 0.042, 0.036, segments=6, mat_idx=m_wood)

    add_box(bm, (0.62, -0.22, 0.54), (1.05, 0.04, 0.88), rot=(0.14, 0.02, -0.18), mat_idx=m_rust)
    add_box(bm, (0.62, -0.25, 0.88), (0.98, 0.05, 0.10), rot=(0.14, 0.02, -0.18), mat_idx=m_metal)

    obj, tris = finalize_mesh(name, bm, materials, collection=collection)
    apply_box_uvs(obj, tex_scale=1.10)
    return obj, tris


def build_env_street_lamp_broken(materials, idx_map, collection=None, name="Env_StreetLamp_Broken"):
    """1.4m x 0.5m x 5.6m bent iron street lamp on cracked concrete plinth with hanging luminaire & stop sign."""
    bm = bmesh.new()
    m_conc = idx_map["Mat_Env_ConcreteCracked"]
    m_metal = idx_map["Mat_Env_MetalScrap"]
    m_rust = idx_map["Mat_Env_RustHeavy"]
    m_glass = idx_map["Mat_Env_GlassBroken"]

    add_box(bm, (0.0, 0.0, 0.16), (0.52, 0.52, 0.32), bevel=0.02, taper_top=(0.86, 0.86), mat_idx=m_conc)
    # Lower pole straight to kink at Z=2.35, then bent ~16 deg sideways toward +X
    kink = (0.0, 0.0, 2.35)
    top = (0.48, 0.0, 5.10)
    arm_tip = (1.32, 0.0, 5.25)
    add_cylinder(bm, (0.0, 0.0, 0.30), kink, 0.085, 0.068, segments=8, mat_idx=m_metal)
    add_cylinder(bm, kink, top, 0.068, 0.050, segments=8, mat_idx=m_metal)
    add_cylinder(bm, (0.44, 0.0, 4.92), arm_tip, 0.042, 0.032, segments=6, mat_idx=m_rust)

    # Hanging broken lamp head dangling down from arm tip + snapped wire loop
    add_box(bm, (1.36, 0.0, 5.02), (0.34, 0.24, 0.14), rot=(0.0, 0.58, 0.0), bevel=0.02, mat_idx=m_rust)
    add_box(bm, (1.42, 0.0, 4.92), (0.24, 0.18, 0.08), rot=(0.0, 0.58, 0.0), mat_idx=m_glass)
    add_cylinder(bm, (0.88, 0.0, 5.08), (1.10, -0.05, 4.45), 0.008, 0.006, segments=4, mat_idx=m_metal)

    # Tilted octagonal warning/stop sign halfway up lower post
    add_cylinder(bm, (0.0, -0.09, 2.05), (0.0, -0.12, 2.05), 0.28, 0.28, segments=8, mat_idx=idx_map["Mat_Env_BarrelRed"])

    obj, tris = finalize_mesh(name, bm, materials, collection=collection)
    apply_box_uvs(obj, tex_scale=0.95)
    return obj, tris


def build_env_fire_barrel(materials, idx_map, collection=None, name="Env_FireBarrel"):
    """0.85m x 0.85m x 1.15m rusted red oil drum with cutout vents, glowing embers, flames & stacked wood."""
    bm = bmesh.new()
    m_barrel = idx_map["Mat_Env_BarrelRed"]
    m_rust = idx_map["Mat_Env_RustHeavy"]
    m_ember = idx_map["Mat_Env_EmberGlow"]
    m_fire = idx_map["Mat_Env_FireCore"]
    m_wood = idx_map["Mat_Env_WoodPlank"]
    m_brick = idx_map["Mat_Env_BrickRuined"]

    # Main 55-gal steel oil drum (radius 0.29m, height 0.90m)
    add_cylinder(bm, (0.0, 0.0, 0.0), (0.0, 0.0, 0.90), 0.29, 0.29, segments=12, mat_idx=m_barrel)
    # Rolled steel ribs along drum height
    for rz in (0.03, 0.32, 0.60, 0.88):
        add_cylinder(bm, (0.0, 0.0, rz - 0.02), (0.0, 0.0, rz + 0.02), 0.305, 0.305, segments=12, mat_idx=m_rust)

    # Charred ember bed inside drum top & low-poly flickering flame cones
    add_cylinder(bm, (0.0, 0.0, 0.72), (0.0, 0.0, 0.88), 0.24, 0.23, segments=8, mat_idx=m_ember)
    add_cone(bm, ( 0.00,  0.00, 0.86), ( 0.04, -0.02, 1.24), 0.14, segments=5, mat_idx=m_fire)
    add_cone(bm, (-0.09,  0.06, 0.86), (-0.12,  0.09, 1.14), 0.09, segments=5, mat_idx=m_ember)
    add_cone(bm, ( 0.10, -0.05, 0.86), ( 0.14, -0.08, 1.12), 0.08, segments=5, mat_idx=m_ember)

    # Stacked firewood logs & bricks beside drum
    add_cylinder(bm, (0.34, -0.18, 0.055), (0.52, 0.24, 0.055), 0.055, 0.050, segments=6, mat_idx=m_wood)
    add_cylinder(bm, (0.40, -0.22, 0.135), (0.58, 0.16, 0.085), 0.050, 0.046, segments=6, mat_idx=m_wood)
    add_box(bm, (-0.36, -0.12, 0.04), (0.22, 0.11, 0.08), rot=(0.0, 0.0, 0.5), mat_idx=m_brick)

    obj, tris = finalize_mesh(name, bm, materials, collection=collection)
    apply_box_uvs(obj, tex_scale=1.20)
    return obj, tris


def build_env_police_cruiser(materials, idx_map, collection=None, name="Env_Police_Cruiser"):
    """4.35m x 1.88m x 1.54m stylized wrecked black-and-white police interceptor with ram push-bumper & wheel arches."""
    bm = bmesh.new()
    m_white = idx_map["Mat_Env_PoliceWhite"]
    m_dark = idx_map["Mat_Env_MetalScrap"]
    m_rust = idx_map["Mat_Env_RustHeavy"]
    m_glass = idx_map["Mat_Env_GlassBroken"]
    m_tire = idx_map["Mat_BootSole"]
    m_well = idx_map["Mat_Env_ConcreteDark"]
    m_red = idx_map["Mat_Env_BeaconRed"]
    m_blue = idx_map["Mat_Env_BeaconBlue"]

    _build_sedan_topology(
        bm,
        m_body=m_dark, m_door=m_white, m_roof=m_white, m_rust=m_rust,
        m_metal=m_dark, m_well=m_well, m_glass=m_glass, m_tire=m_tire,
        m_rim=m_dark, m_light_f=m_glass, m_light_r=m_red,
        m_beacon_r=m_red, m_beacon_b=m_blue, is_police=True,
    )
    apply_sharp_smooth_bmesh(bm, angle_deg=38.0)
    obj, tris = finalize_mesh(name, bm, materials, collection=collection, preserve_smooth=True)
    apply_box_uvs(obj, tex_scale=0.85)
    return obj, tris


def build_env_medical_tent(materials, idx_map, collection=None, name="Env_Medical_Tent"):
    """3.2m x 2.6m x 2.35m quarantine field triage tent with steel poles, medical crosses & field cot."""
    bm = bmesh.new()
    m_canvas = idx_map["Mat_Env_MedCanvas"]
    m_cross = idx_map["Mat_Env_MedCross"]
    m_white = idx_map["Mat_Env_PoliceWhite"]
    m_metal = idx_map["Mat_Env_MetalScrap"]
    m_crate = idx_map["Mat_Env_CrateGreen"]
    m_bag = idx_map["Mat_Env_Sandbag"]

    hw, hd = 1.55, 1.25
    eave_z, ridge_z = 1.58, 2.35
    # 6 tubular steel frame poles + top ridge beam
    for px in (-hw, 0.0, hw):
        for py in (-hd, hd):
            add_cylinder(bm, (px, py, 0.0), (px, py, eave_z), 0.042, 0.038, segments=6, mat_idx=m_metal)
    add_cylinder(bm, (-hw, 0.0, ridge_z), (hw, 0.0, ridge_z), 0.040, 0.040, segments=6, mat_idx=m_metal)

    # Pitched canvas roof slopes (south/front & north/back) + canvas side walls
    slope_len = math.hypot(hd + 0.12, ridge_z - eave_z)
    slope_ang = math.atan2(ridge_z - eave_z, hd + 0.12)
    for sy_sign in (-1.0, 1.0):
        add_box(
            bm,
            (0.0, sy_sign * (hd + 0.12) * 0.5, 0.5 * (eave_z + ridge_z) + 0.02),
            (hw * 2.0 + 0.24, slope_len, 0.06),
            rot=(-sy_sign * slope_ang, 0.0, 0.0),
            mat_idx=m_canvas,
        )
    # Left, right, and rear walls (front -Y left open to reveal cot & medical supplies)
    add_box(bm, (-hw + 0.02, 0.0, eave_z * 0.5), (0.05, hd * 2.0, eave_z), mat_idx=m_canvas)
    add_box(bm, ( hw - 0.02, 0.0, eave_z * 0.5), (0.05, hd * 2.0, eave_z), mat_idx=m_canvas)
    add_box(bm, (0.0, hd - 0.02, eave_z * 0.5), (hw * 2.0, 0.05, eave_z), mat_idx=m_canvas)
    # Rolled-up front doorway canvas valance
    add_cylinder(bm, (-hw + 0.10, -hd, eave_z - 0.08), (hw - 0.10, -hd, eave_z - 0.08), 0.09, 0.09, segments=6, mat_idx=m_canvas)

    # Bright white medical emblem patch + crimson cross on left & right walls + roof panel
    for sx in (-hw - 0.02, hw + 0.02):
        add_box(bm, (sx, 0.0, 1.02), (0.03, 0.68, 0.68), mat_idx=m_white)
        add_box(bm, (sx + (0.015 if sx > 0 else -0.015), 0.0, 1.02), (0.02, 0.44, 0.14), mat_idx=m_cross)
        add_box(bm, (sx + (0.015 if sx > 0 else -0.015), 0.0, 1.02), (0.02, 0.14, 0.44), mat_idx=m_cross)
    # Roof cross facing camera (-Y slope)
    rc_y, rc_z = -0.58, 1.99
    add_box(bm, (0.0, rc_y, rc_z), (0.64, 0.62, 0.04), rot=(slope_ang, 0.0, 0.0), mat_idx=m_white)
    add_box(bm, (0.0, rc_y - 0.02, rc_z + 0.015), (0.42, 0.14, 0.04), rot=(slope_ang, 0.0, 0.0), mat_idx=m_cross)
    add_box(bm, (0.0, rc_y - 0.02, rc_z + 0.015), (0.14, 0.42, 0.04), rot=(slope_ang, 0.0, 0.0), mat_idx=m_cross)

    # Interior medical cot + field crate & anchor sandbags
    add_box(bm, (-0.55, 0.10, 0.46), (0.76, 1.68, 0.10), mat_idx=m_bag)
    for lx in (-0.86, -0.24):
        for ly in (-0.64, 0.84):
            add_cylinder(bm, (lx, ly, 0.0), (lx, ly, 0.42), 0.025, 0.025, segments=5, mat_idx=m_metal)
    add_box(bm, (0.65, 0.35, 0.24), (0.68, 0.52, 0.48), bevel=0.02, mat_idx=m_crate)

    obj, tris = finalize_mesh(name, bm, materials, collection=collection)
    apply_box_uvs(obj, tex_scale=0.62)
    return obj, tris


def build_env_supply_crate_loot(materials, idx_map, collection=None, name="Env_Supply_Crate_Loot"):
    """1.45m x 1.05m x 0.88m wooden pallet stacked with military ammo crate, wooden chest & medkit."""
    bm = bmesh.new()
    m_wood = idx_map["Mat_Env_WoodPlank"]
    m_crate = idx_map["Mat_Env_CrateGreen"]
    m_metal = idx_map["Mat_Env_MetalScrap"]
    m_white = idx_map["Mat_Env_PoliceWhite"]
    m_cross = idx_map["Mat_Env_MedCross"]
    m_haz = idx_map["Mat_Env_HazardYellow"]

    # Slatted wooden cargo pallet at Z = 0..0.11
    for px in (-0.54, 0.0, 0.54):
        add_box(bm, (px, 0.0, 0.035), (0.12, 0.98, 0.07), mat_idx=m_wood)
    for py in (-0.38, 0.0, 0.38):
        add_box(bm, (0.0, py, 0.09), (1.36, 0.22, 0.04), mat_idx=m_wood)

    # Large military green ammo crate on left half
    add_box(bm, (-0.28, 0.02, 0.33), (0.72, 0.62, 0.44), bevel=0.02, mat_idx=m_crate)
    add_box(bm, (-0.28, 0.02, 0.56), (0.76, 0.66, 0.06), bevel=0.015, mat_idx=m_metal)
    add_box(bm, (-0.28, -0.30, 0.34), (0.36, 0.03, 0.08), mat_idx=m_haz)

    # Reinforced wooden supply box on right + white red-cross medkit stacked on top
    add_box(bm, (0.36, -0.05, 0.29), (0.50, 0.54, 0.36), rot=(0.0, 0.0, 0.14), bevel=0.02, mat_idx=m_wood)
    add_box(bm, (0.36, -0.05, 0.48), (0.52, 0.56, 0.04), rot=(0.0, 0.0, 0.14), mat_idx=m_metal)
    # First-aid medkit on top of green crate
    add_box(bm, (-0.22, -0.04, 0.68), (0.36, 0.26, 0.18), rot=(0.0, 0.0, -0.22), bevel=0.015, mat_idx=m_white)
    add_box(bm, (-0.22, -0.04, 0.775), (0.16, 0.05, 0.02), rot=(0.0, 0.0, -0.22), mat_idx=m_cross)
    add_box(bm, (-0.22, -0.04, 0.775), (0.05, 0.16, 0.02), rot=(0.0, 0.0, -0.22), mat_idx=m_cross)

    obj, tris = finalize_mesh(name, bm, materials, collection=collection)
    apply_box_uvs(obj, tex_scale=1.15)
    return obj, tris


def build_env_barricade_gate(materials, idx_map, collection=None, name="Env_Barricade_Gate"):
    """3.4m x 0.85m x 2.25m fortified quarantine checkpoint steel mesh gate with barbed crossbars & hazard sign."""
    bm = bmesh.new()
    m_metal = idx_map["Mat_Env_MetalScrap"]
    m_rust = idx_map["Mat_Env_RustHeavy"]
    m_conc = idx_map["Mat_Env_ConcreteCracked"]
    m_haz = idx_map["Mat_Env_HazardYellow"]
    m_bag = idx_map["Mat_Env_Sandbag"]

    # Weighted concrete foot blocks & sandbag ballast at left/right posts
    for sx in (-1.52, 1.52):
        add_box(bm, (sx, 0.0, 0.14), (0.48, 0.64, 0.28), bevel=0.02, taper_top=(0.88, 0.88), mat_idx=m_conc)
        add_cylinder(bm, (sx, 0.0, 0.26), (sx, 0.0, 2.05), 0.058, 0.052, segments=8, mat_idx=m_metal)
        add_box(bm, (sx * 0.84, -0.26, 0.11), (0.44, 0.28, 0.20), rot=(0.0, 0.0, 0.2 * sx), bevel=0.04, mat_idx=m_bag)

    # Gate frame rails (bottom, mid, top) + vertical steel picket bars
    for gz in (0.34, 1.10, 1.86):
        add_box(bm, (0.0, 0.0, gz), (2.96, 0.07, 0.07), mat_idx=m_metal if gz != 1.10 else m_rust)
    for px in (-1.20, -0.80, -0.40, 0.0, 0.40, 0.80, 1.20):
        add_cylinder(bm, (px, 0.0, 0.34), (px, 0.0, 1.88), 0.022, 0.022, segments=5, mat_idx=m_metal if int(abs(px) * 10) % 8 == 0 else m_rust)

    # Angled barbed-wire extension arms on top posts & jagged cross struts
    for sx in (-1.52, 1.52):
        add_cylinder(bm, (sx, 0.0, 2.02), (sx, -0.22, 2.26), 0.032, 0.024, segments=6, mat_idx=m_rust)
    for bz in (2.10, 2.22):
        add_cylinder(bm, (-1.52, -0.14, bz), (1.52, -0.14, bz), 0.014, 0.014, segments=5, mat_idx=m_rust)

    # Quarantine hazard sign bolted onto gate center
    add_box(bm, (-0.18, -0.05, 1.38), (0.86, 0.03, 0.44), rot=(0.0, 0.05, 0.0), mat_idx=m_haz)
    add_box(bm, (-0.18, -0.06, 1.38), (0.74, 0.02, 0.08), rot=(0.0, 0.05, 0.0), mat_idx=m_metal)

    obj, tris = finalize_mesh(name, bm, materials, collection=collection)
    apply_box_uvs(obj, tex_scale=0.95)
    return obj, tris


def build_env_road_intersection(materials, idx_map, collection=None, name="Env_Road_Intersection"):
    """6.0m x 6.0m cracked 4-way asphalt street intersection flush at Z = 0.0 with crosswalks & corner curbs."""
    bm = bmesh.new()
    m_asph = idx_map["Mat_Env_AsphaltCracked"]
    m_soil = idx_map["Mat_Env_SoilCracked"]
    m_conc = idx_map["Mat_Env_ConcreteCracked"]
    m_line = idx_map["Mat_Env_RoadStripe"]
    m_metal = idx_map["Mat_Env_MetalScrap"]
    m_puddle = idx_map["Mat_Env_PuddleWet"]

    # Sub-base cracked earth + full 6m x 6m 4-way cracked asphalt slab flush at Z = 0.0
    add_box(bm, (0.0, 0.0, -0.045), (6.0, 6.0, 0.07), mat_idx=m_soil)
    add_box(bm, (0.0, 0.0, -0.016), (6.0, 6.0, 0.032), mat_idx=m_asph)

    # 4 corner concrete sidewalk quadrants leaving both X and Y lanes (width 4.72m) open
    for cx in (-1.0, 1.0):
        for cy in (-1.0, 1.0):
            add_box(bm, (cx * 2.68, cy * 2.68, 0.040), (0.64, 0.64, 0.10), bevel=0.015, mat_idx=m_conc)

    # Faded yellow crosswalk zebra bars on West/East and North/South approaches
    for side in (-1.0, 1.0):
        for offset in (-1.65, -0.82, 0.0, 0.82, 1.65):
            add_box(bm, (side * 2.48, offset, 0.004), (0.62, 0.24, 0.008), mat_idx=m_line)
            add_box(bm, (offset, side * 2.48, 0.004), (0.24, 0.62, 0.008), mat_idx=m_line)

    # Central iron manhole cover & shallow wet puddle
    add_cylinder(bm, (0.35, -0.45, 0.001), (0.35, -0.45, 0.012), 0.36, 0.36, segments=10, mat_idx=m_metal)
    add_box(bm, (-1.05, 0.95, 0.003), (1.15, 0.68, 0.005), rot=(0.0, 0.0, 0.25), bevel=0.03, mat_idx=m_puddle)

    obj, tris = finalize_mesh(name, bm, materials, collection=collection)
    apply_box_uvs(obj, tex_scale=0.36)
    return obj, tris


def _build_wet_road_puddles(materials, idx_map, col):
    """Add irregular flat mirror-gloss rainwater puddles nestled along road cracks & gutters."""
    bm = bmesh.new()
    m_puddle = idx_map["Mat_Env_PuddleWet"]

    puddle_specs = (
        (-12.2, -1.12, 1.35, 0.54,  0.08, 11),
        ( -6.2,  1.34, 1.45, 0.52, -0.06, 23),
        ( -5.8, -1.16, 1.48, 0.56,  0.12, 41),
        ( -0.4,  1.12, 1.32, 0.50, -0.05, 53),
        (  0.4, -1.18, 1.42, 0.52,  0.10, 67),
        (  5.7,  1.36, 1.40, 0.52, -0.10, 79),
        (  6.4, -1.10, 1.35, 0.50,  0.08, 89),
        ( 11.9,  1.22, 1.44, 0.54, -0.08, 97),
    )

    n_pts = 12
    for px, py, rx, ry, yaw, seed in puddle_specs:
        cy, sy = math.cos(yaw), math.sin(yaw)
        bot_ring = []
        top_ring = []
        for i in range(n_pts):
            t = (2.0 * math.pi * i) / n_pts
            wob = 1.0 + 0.22 * math.sin(2.0 * t + seed) + 0.14 * math.cos(3.0 * t - seed * 1.7)
            lx = rx * wob * math.cos(t)
            ly = ry * wob * math.sin(t)
            wx = px + lx * cy - ly * sy
            wy = py + lx * sy + ly * cy
            bot_ring.append((wx, wy, 0.001))
            top_ring.append((
                px + (lx * 0.94) * cy - (ly * 0.94) * sy,
                py + (lx * 0.94) * sy + (ly * 0.94) * cy,
                0.0055,
            ))
        loft_rings(bm, [bot_ring, top_ring], close_caps=(False, True), mat_idx=m_puddle)

    obj, tris = finalize_mesh("Env_WetPuddles", bm, materials, collection=col)
    apply_box_uvs(obj, tex_scale=0.50)
    return obj, tris


def _build_foundation_and_street_clutter(materials, idx_map, col):
    """Root buildings into the earth with rubble foundations, add broken steel fences & street crates."""
    bm = bmesh.new()
    m_soil = idx_map["Mat_Env_SoilCracked"]
    m_conc = idx_map["Mat_Env_ConcreteCracked"]
    m_dark = idx_map["Mat_Env_ConcreteDark"]
    m_brick = idx_map["Mat_Env_BrickRuined"]
    m_metal = idx_map["Mat_Env_MetalScrap"]
    m_rust = idx_map["Mat_Env_RustHeavy"]
    m_wood = idx_map["Mat_Env_WoodPlank"]
    m_dry = idx_map["Mat_Env_GrassDry"]
    m_lush = idx_map["Mat_Env_GrassLush"]

    # Foundation dirt/rubble collars rooting first-row buildings & walls into ground
    skirts = (
        (-11.8, 7.75, 5.4, 4.3, 0.24,  4.0),
        ( -4.6, 7.95, 5.8, 4.0, 0.22, -2.0),
        (  0.6, 5.60, 4.2, 1.4, 0.20,  2.0),
        (  5.2, 8.15, 5.8, 4.0, 0.22,  3.0),
        ( 12.2, 7.85, 5.4, 4.3, 0.24, -6.0),
        (-16.5, 6.20, 4.2, 1.5, 0.20, 18.0),
        ( 16.8, 6.40, 4.2, 1.5, 0.20,-15.0),
    )
    for k, (sx, sy, sw, sd, sh, rot_deg) in enumerate(skirts):
        rz = math.radians(rot_deg)
        add_box(bm, (sx, sy, sh * 0.35), (sw, sd, sh), rot=(0.0, 0.0, rz),
                bevel=0.14, taper_top=(0.82, 0.80), mat_idx=m_soil)
        _add_stone_chunk(bm, (sx - sw * 0.36, sy - sd * 0.44, 0.14), 0.26, yaw=k * 0.9, mat_idx=m_dark)
        _add_stone_chunk(bm, (sx + sw * 0.34, sy - sd * 0.42, 0.13), 0.22, yaw=k * 1.4, mat_idx=m_conc)
        _add_grass_patch(bm, sx - sw * 0.42, sy - sd * 0.45, 0.02, count=7, spread=0.32,
                         h_min=0.18, h_max=0.45, idx_dry=m_dry, idx_lush=m_lush, seed=k + 30)

    # Broken steel security fences bridging vacant lot gap & arena flanks (transparent silhouettes)
    fence_runs = (
        (-1.55, 6.85,  2.75, 6.95, 11),
        (-18.6, 5.30, -14.8, 5.50, 22),
        ( 14.8, 5.55,  18.8, 5.35, 33),
    )
    for x0, y0, x1, y1, fseed in fence_runs:
        span_v = Vector((x1 - x0, y1 - y0, 0.0))
        length = span_v.length
        yaw = math.atan2(span_v.y, span_v.x)
        # Concrete fence curb
        mid = Vector(((x0 + x1) * 0.5, (y0 + y1) * 0.5, 0.09))
        add_box(bm, mid, (length, 0.22, 0.22), rot=(0.0, 0.0, yaw), bevel=0.02, mat_idx=m_dark)
        n_posts = 4
        for pi in range(n_posts):
            t = pi / (n_posts - 1)
            px = x0 + (x1 - x0) * t
            py = y0 + (y1 - y0) * t
            lean_x = 0.08 * math.sin(pi * 2.1 + fseed)
            lean_y = 0.10 * math.cos(pi * 1.7 + fseed)
            h_post = 1.65 - (0.35 if pi == 2 else 0.0)
            add_cylinder(bm, (px, py, 0.16), (px + lean_x, py + lean_y, h_post),
                         0.036, 0.032, segments=6, mat_idx=m_metal if pi % 2 == 0 else m_rust)
            # Criss-cross wire-frame diamond slats (skip gap on one broken bay)
            if pi < n_posts - 1 and not (pi == 1 and fseed == 11):
                nx = x0 + (x1 - x0) * ((pi + 1) / (n_posts - 1))
                ny = y0 + (y1 - y0) * ((pi + 1) / (n_posts - 1))
                for hz in (0.65, 1.28):
                    add_cylinder(bm, (px, py, hz), (nx, ny, hz - 0.04),
                                 0.016, 0.016, segments=5, mat_idx=m_rust)
                add_cylinder(bm, (px, py, 0.24), (nx, ny, 1.32), 0.014, 0.014, segments=5, mat_idx=m_metal)
                add_cylinder(bm, (px, py, 1.32), (nx, ny, 0.24), 0.014, 0.014, segments=5, mat_idx=m_metal)

    # Supply crates, wooden pallets & scattered brick piles near barricades & shoulders
    crate_spots = (
        (-2.45,  4.45, 0.22, 0.62, 0.48, 0.44,  0.30, m_wood),
        (-2.22,  4.50, 0.58, 0.42, 0.36, 0.32, -0.22, m_rust),
        ( 5.55,  4.18, 0.20, 0.56, 0.50, 0.40,  0.48, m_wood),
        (-11.7, -4.10, 0.20, 0.60, 0.46, 0.40, -0.35, m_wood),
        ( 11.4, -4.15, 0.21, 0.64, 0.48, 0.42,  0.28, m_dark),
    )
    for cx, cy, cz, sx, sy, sz, rz, mat_i in crate_spots:
        add_box(bm, (cx, cy, cz), (sx, sy, sz), rot=(0.0, 0.0, rz), bevel=0.02, mat_idx=mat_i)
    add_box(bm, (-3.1, 4.35, 0.05), (0.95, 0.85, 0.10), rot=(0.0, 0.0, 0.18), mat_idx=m_wood)
    add_box(bm, ( 6.1, 4.30, 0.11), (0.48, 0.36, 0.22), rot=(0.12, -0.1, 0.6), mat_idx=m_brick)

    obj, tris = finalize_mesh("Env_StreetClutter", bm, materials, collection=col)
    apply_box_uvs(obj, tex_scale=0.55)
    return obj, tris


def _build_distant_city_skyline(materials, idx_map, col):
    """Build 360-degree ruined skyscraper ring, collapsed concrete highway overpass & red-beacon radio tower."""
    bm = bmesh.new()
    m_conc = idx_map["Mat_Env_ConcreteCracked"]
    m_dark = idx_map["Mat_Env_ConcreteDark"]
    m_brick = idx_map["Mat_Env_BrickRuined"]
    m_plaster = idx_map["Mat_Env_PlasterDamaged"]
    m_glass = idx_map["Mat_Env_GlassBroken"]
    m_metal = idx_map["Mat_Env_MetalScrap"]
    m_rust = idx_map["Mat_Env_RustHeavy"]
    m_wood = idx_map["Mat_Env_WoodPlank"]
    m_beacon = idx_map["Mat_Env_BeaconRed"]

    # 1. Collapsed Concrete Highway Overpass in North Mid-Background (Y ~ +20.5m)
    oy = 20.5
    # Heavy battered concrete piers along west and east intact spans
    for px in (-21.0, -13.0, -5.5, 6.2, 14.0, 22.0):
        for py_off in (-1.35, 1.35):
            add_box(bm, (px, oy + py_off, 3.4), (1.05, 0.95, 6.8),
                    taper_top=(0.86, 0.86), mat_idx=m_dark)
        add_box(bm, (px, oy, 6.85), (1.35, 4.30, 0.85), bevel=0.06, mat_idx=m_conc)

    # Intact/broken elevated west deck (X = -26..-3.4) & east deck (X = +4.2..+26)
    add_box(bm, (-14.7, oy, 7.62), (22.6, 4.70, 0.72), bevel=0.05, mat_idx=m_conc)
    add_box(bm, (-14.7, oy - 2.18, 8.28), (22.4, 0.32, 0.68), bevel=0.03, mat_idx=m_dark)
    add_box(bm, (-14.7, oy + 2.18, 8.28), (22.4, 0.32, 0.68), bevel=0.03, mat_idx=m_dark)

    add_box(bm, (15.1, oy, 7.62), (21.8, 4.70, 0.72), bevel=0.05, mat_idx=m_conc)
    add_box(bm, (15.1, oy - 2.18, 8.28), (21.6, 0.32, 0.68), bevel=0.03, mat_idx=m_dark)
    add_box(bm, (15.1, oy + 2.18, 8.28), (21.6, 0.32, 0.68), bevel=0.03, mat_idx=m_dark)

    # Tilted collapsed center span hanging from east edge & resting on rubble mound
    add_box(bm, (0.4, oy - 0.1, 3.6), (8.2, 4.50, 0.68), rot=(0.14, 0.56, 0.04), bevel=0.06, mat_idx=m_dark)
    add_box(bm, (-1.8, oy + 0.2, 0.7), (5.2, 3.60, 0.80), rot=(-0.10, -0.25, 0.20), bevel=0.08, mat_idx=m_conc)
    for rz_off in (-1.4, -0.4, 0.7, 1.6):
        add_cylinder(bm, (-3.5, oy + rz_off, 7.55), (-1.9, oy + rz_off, 7.20), 0.04, 0.03, segments=5, mat_idx=m_rust)
        add_cylinder(bm, ( 4.3, oy + rz_off, 7.58), ( 2.8, oy + rz_off, 7.35), 0.04, 0.03, segments=5, mat_idx=m_rust)

    # 2. Leaning Steel Radio / Cell Lattice Tower at (16.2, 22.0) silhouetted against open sky gap
    tx, ty = 16.2, 22.0
    tilt_x, tilt_y = 0.045, 0.025
    add_box(bm, (tx, ty, 0.35), (3.4, 3.4, 0.70), bevel=0.08, mat_idx=m_dark)
    levels = ((0.65, 1.35), (6.0, 1.00), (12.0, 0.68), (17.5, 0.42), (20.8, 0.24))
    corners = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    for li in range(len(levels) - 1):
        z0, w0 = levels[li]
        z1, w1 = levels[li + 1]
        pts0 = [(tx + cx * w0 + z0 * tilt_x, ty + cy * w0 + z0 * tilt_y, z0) for cx, cy in corners]
        pts1 = [(tx + cx * w1 + z1 * tilt_x, ty + cy * w1 + z1 * tilt_y, z1) for cx, cy in corners]
        for ci in range(4):
            ni = (ci + 1) % 4
            add_cylinder(bm, pts0[ci], pts1[ci], 0.095, 0.08, segments=5, mat_idx=m_metal)
            add_cylinder(bm, pts1[ci], pts1[ni], 0.055, 0.055, segments=5, mat_idx=m_rust if li % 2 == 0 else m_metal)
            add_cylinder(bm, pts0[ci], pts1[ni], 0.042, 0.042, segments=4, mat_idx=m_metal)
    top_x = tx + 20.8 * tilt_x
    top_y = ty + 20.8 * tilt_y
    # Crossarms + glowing red beacon crystal
    add_box(bm, (top_x, top_y, 18.2), (2.4, 0.16, 0.16), rot=(0.0, 0.0, 0.3), mat_idx=m_metal)
    add_cylinder(bm, (top_x, top_y, 20.8), (top_x + 0.08, top_y + 0.04, 22.3), 0.09, 0.04, segments=6, mat_idx=m_metal)
    add_box(bm, (top_x + 0.08, top_y + 0.04, 22.45), (0.38, 0.38, 0.42), bevel=0.06, mat_idx=m_beacon)

    # 3. 360-Degree Ruined Skyscrapers, Smokestacks & Rooftop Water Towers (sky gap behind radio tower!)
    skyscrapers = (
        # North skyline backdrop (X, Y, W, D, H, yaw, body_mat, has_water_tower)
        (-42.0, 42.0, 9.5, 8.5, 24.0,  0.12, m_dark,    False),
        (-30.5, 45.0, 10.5, 8.8, 30.0, -0.06, m_plaster, True),
        (-21.5, 38.0, 8.2, 7.6, 18.0,  0.08, m_brick,   False),
        (-13.2, 46.0, 9.6, 8.6, 32.0, -0.04, m_dark,    False),
        ( -4.2, 43.0, 8.5, 7.8, 22.0,  0.05, m_plaster, False),
        (  5.2, 48.0, 10.8, 9.0, 33.0, 0.02, m_dark,    False),
        ( 26.8, 44.0, 9.4, 8.2, 28.0,  0.06, m_brick,   True),
        ( 37.0, 40.0, 8.8, 7.8, 24.0, -0.10, m_dark,    False),
        ( 46.0, 42.0, 9.5, 8.4, 26.0,  0.14, m_plaster, False),
        # Far east/west street corridor framing buildings
        (-31.0, 12.0, 8.2, 8.6, 15.5,  0.04, m_brick,   False),
        (-34.5, -5.5, 8.5, 9.0, 13.0, -0.08, m_dark,    False),
        ( 31.0, 11.5, 8.4, 8.5, 16.5, -0.05, m_plaster, False),
        ( 34.5, -6.0, 8.8, 8.8, 13.5,  0.09, m_brick,   False),
        # Distant south outer perimeter (well outside r=36m camera zone)
        (-34.0,-34.0, 8.8, 8.0, 14.0,  0.22, m_dark,    False),
        (-16.0,-46.0, 9.5, 8.2, 16.0, -0.10, m_plaster, False),
        (  4.0,-50.0, 10.0, 8.5, 15.0, 0.06, m_dark,    False),
        ( 22.0,-44.0, 9.0, 8.0, 14.5,  0.18, m_brick,   False),
        ( 36.0,-30.0, 8.5, 8.2, 13.5, -0.15, m_dark,    False),
    )

    for idx, (bx, by, bw, bd, bh, yaw, bmat, water_tower) in enumerate(skyscrapers):
        # Main stepped skyscraper shell with jagged/broken upper setback
        add_box(bm, (bx, by, bh * 0.42), (bw, bd, bh * 0.84),
                rot=(0.0, 0.0, yaw), mat_idx=bmat)
        # Broken upper crown (offset & shorter to create ragged bombed roofline)
        crown_h = bh * (0.24 + 0.05 * (idx % 3))
        crown_tilt = 0.04 if idx % 2 == 0 else -0.04
        add_box(bm, (bx + bw * 0.12 * (1 if idx % 2 == 0 else -1), by, bh * 0.82 + crown_h * 0.40),
                (bw * 0.68, bd * 0.72, crown_h),
                rot=(crown_tilt, -crown_tilt * 0.8, yaw), mat_idx=m_plaster if bmat == m_dark else m_dark)

        # Dark shattered window floor bands along facade facing street
        n_floors = max(3, int(bh // 4.2))
        for fl in range(1, n_floors):
            fz = fl * 3.8
            if fz < bh * 0.80:
                add_box(bm, (bx, by, fz), (bw + 0.16, bd + 0.16, 1.35),
                        rot=(0.0, 0.0, yaw), mat_idx=m_glass if (fl + idx) % 3 != 0 else m_dark)

        # Optional rooftop water tower
        if water_tower:
            wz_base = bh * 0.84
            add_cylinder(bm, (bx - 1.2, by - 0.8, wz_base), (bx - 1.2, by - 0.8, wz_base + 2.4), 0.14, 0.10, segments=4, mat_idx=m_metal)
            add_cylinder(bm, (bx + 0.2, by - 0.8, wz_base), (bx + 0.2, by - 0.8, wz_base + 2.4), 0.14, 0.10, segments=4, mat_idx=m_metal)
            add_cylinder(bm, (bx - 0.5, by + 0.2, wz_base), (bx - 0.5, by + 0.2, wz_base + 2.4), 0.14, 0.10, segments=4, mat_idx=m_metal)
            add_cylinder(bm, (bx - 0.5, by - 0.4, wz_base + 2.4), (bx - 0.5, by - 0.4, wz_base + 4.9), 1.35, 1.25, segments=8, mat_idx=m_wood)
            add_cone(bm, (bx - 0.5, by - 0.4, wz_base + 4.9), (bx - 0.5, by - 0.4, wz_base + 5.8), 1.45, segments=8, mat_idx=m_rust)

    # Twin ruined industrial factory smokestacks in far north corners
    for sx, sy, sh in ((-35.5, 48.0, 31.0), (35.5, 48.0, 29.0)):
        add_cylinder(bm, (sx, sy, 0.0), (sx + 0.35, sy - 0.2, sh), 2.1, 1.05, segments=10, mat_idx=m_brick)
        add_box(bm, (sx + 0.35, sy - 0.2, sh - 0.4), (2.5, 2.5, 0.7), rot=(0.12, -0.08, 0.4), mat_idx=m_dark)

    obj, tris = finalize_mesh("Env_DistantSkyline", bm, materials, collection=col)
    apply_box_uvs(obj, tex_scale=0.32)
    return obj, tris


ALL_ENV_BUILDERS = [
    ("ground_cracked_earth", build_env_ground_cracked_earth, "ground"),
    ("road_cracked_asphalt", build_env_road_cracked_asphalt, "ground"),
    ("rubble_crater",        build_env_rubble_crater,        "ground"),
    ("building_ruined_corner", build_env_building_ruined_corner, "building"),
    ("building_ruined_store",  build_env_building_ruined_store,  "building"),
    ("wall_ruined_brick",      build_env_wall_ruined_brick,      "building"),
    ("grass_clump_tall",       build_env_grass_clump_tall,       "foliage"),
    ("overgrown_bush",         build_env_overgrown_bush,         "foliage"),
    ("dead_tree",              build_env_dead_tree,              "foliage"),
    ("wrecked_car",            build_env_wrecked_car,            "prop"),
    ("police_cruiser",         build_env_police_cruiser,         "prop"),
    ("medical_tent",           build_env_medical_tent,           "building"),
    ("supply_crate_loot",      build_env_supply_crate_loot,      "prop"),
    ("barricade_gate",         build_env_barricade_gate,         "prop"),
    ("road_intersection",      build_env_road_intersection,      "ground"),
    ("jersey_barrier",         build_env_jersey_barrier,         "prop"),
    ("sandbag_barricade",      build_env_sandbag_barricade,      "prop"),
    ("street_lamp_broken",     build_env_street_lamp_broken,     "prop"),
    ("fire_barrel",            build_env_fire_barrel,            "prop"),
]


# ---------------------------------------------------------------------------
# 5. ASSEMBLED APOCALYPSE STREET BATTLEGROUND DIORAMA (38m x 26m)
# ---------------------------------------------------------------------------
def _place_piece(builder_fn, materials, idx_map, col, inst_name, loc=(0, 0, 0), rot_z_deg=0.0, scale=1.0, uv_scale=None):
    obj, tris = builder_fn(materials, idx_map, collection=col, name=inst_name)
    obj.location = Vector(loc)
    obj.rotation_euler = Euler((0.0, 0.0, math.radians(rot_z_deg)), "XYZ")
    obj.scale = Vector((scale, scale, scale))
    if uv_scale is not None:
        apply_box_uvs(obj, tex_scale=uv_scale)
    return obj, tris


def build_apocalypse_street_scene(materials, idx_map, collection=None):
    """Assemble a cohesive 38m x 26m post-apocalyptic city street diorama aligned for Battle Viewer.

    Blender +Y maps to Three.js -Z (background skyline); Blender -Y maps to Three.js +Z (open camera side).
    Central road X in [-18, +18], Y in [-3.0, +3.0] sits flush at Z = 0.0 so combat units walk & fight cleanly.
    """
    col = collection if collection is not None else bpy.context.scene.collection
    placed = []
    total_tris = 0

    def add(fn, iname, loc, rz=0.0, sc=1.0, uvs=None):
        nonlocal total_tris
        obj, t = _place_piece(fn, materials, idx_map, col, iname, loc=loc, rot_z_deg=rz, scale=sc, uv_scale=uvs)
        placed.append(obj)
        total_tris += t

    # 1. Endless 160m x 160m Wasteland Earth Skirt + Continuing Side Street + Shoulder Strips
    bm_base = bmesh.new()
    m_soil = idx_map["Mat_Env_SoilCracked"]
    m_dark = idx_map["Mat_Env_ConcreteDark"]
    m_asph = idx_map["Mat_Env_AsphaltCracked"]
    m_conc = idx_map["Mat_Env_ConcreteCracked"]
    m_line = idx_map["Mat_Env_RoadStripe"]

    # Seamless outer cracked-earth terrain extending far into fog (top at Z = -0.018)
    add_box(bm_base, (0.0, 0.0, -0.078), (160.0, 160.0, 0.12), mat_idx=m_soil)
    # Raised inner shoulder strips flush under the ruins & props (top at Z = -0.010)
    add_box(bm_base, (0.0,  8.8, -0.050), (42.0, 12.2, 0.08), mat_idx=m_soil)
    add_box(bm_base, (0.0, -8.8, -0.050), (42.0, 12.2, 0.08), mat_idx=m_soil)
    # Outer low-poly wasteland berms/rubble hills outside the combat corridor
    outer_berms = (
        (-28.0,  15.5, 16.0,  8.5, 1.5,  0.22),
        (  0.0,  16.5, 22.0,  6.5, 1.2, -0.05),
        ( 29.0,  16.0, 17.0,  8.5, 1.7, -0.25),
        (-36.0, -18.0, 14.0,  9.0, 1.1,  0.30),
        ( 36.0, -18.0, 14.0,  9.0, 1.2, -0.28),
        (  0.0, -32.0, 34.0, 10.0, 1.4,  0.02),
    )
    for bx, by, bw, bd, bh, rz in outer_berms:
        add_box(bm_base, (bx, by, bh * 0.35 - 0.02), (bw, bd, bh), rot=(0.0, 0.0, rz),
                bevel=0.45, taper_top=(0.62, 0.58), mat_idx=m_soil)

    # Continuing cracked asphalt avenue extending West (-68..-18) and East (+18..+68) into horizon fog
    for dir_x in (-1.0, 1.0):
        ax = dir_x * 43.0
        add_box(bm_base, (ax, 0.0, -0.018), (50.0, 4.72, 0.032), mat_idx=m_asph)
        add_box(bm_base, (ax,  2.66, 0.036), (50.0, 0.64, 0.095), mat_idx=m_conc)
        add_box(bm_base, (ax, -2.66, 0.036), (50.0, 0.64, 0.095), mat_idx=m_conc)
        for dx in range(21, 67, 4):
            add_box(bm_base, (dir_x * dx, 0.02, 0.002), (1.35, 0.12, 0.006), mat_idx=m_line)

    base_obj, base_tris = finalize_mesh("Env_BaseEarth", bm_base, materials, collection=col)
    apply_box_uvs(base_obj, tex_scale=0.18)
    placed.append(base_obj)
    total_tris += base_tris

    # Scattered cracked earth plates along north & south shoulder strips
    for ix, ex in enumerate((-15.0, -9.5, -4.0, 2.0, 8.0, 14.0)):
        add(build_env_ground_cracked_earth, f"Env_Earth_N_{ix}", (ex, 5.2, -0.008), rz=(ix % 4) * 90.0, sc=1.05)
        add(build_env_ground_cracked_earth, f"Env_Earth_S_{ix}", (ex, -5.2, -0.008), rz=((ix + 2) % 4) * 90.0, sc=1.05)

    # 2. Central 6-tile cracked asphalt avenue along X in [-18, +18], Y in [-3, +3]
    for i, rx in enumerate((-15.0, -9.0, -3.0, 3.0, 9.0, 15.0)):
        add(build_env_road_cracked_asphalt, f"Env_Road_{i}", (rx, 0.0, 0.0), rz=180.0 if (i % 2 == 1) else 0.0)

    # 3. North/Background City Ruins Skyline (+Y = Blender background -> Three.js -Z)
    add(build_env_building_ruined_corner, "Env_Bldg_Corner_W",  (-11.8, 7.8, 0.0), rz=4.0)
    add(build_env_building_ruined_store,  "Env_Bldg_Store_WC",  (-4.6,  8.0, 0.0), rz=-2.0)
    add(build_env_wall_ruined_brick,      "Env_Wall_Breach_C",  ( 0.6,  5.6, 0.0), rz=2.0)
    add(build_env_building_ruined_store,  "Env_Bldg_Store_EC",  ( 5.2,  8.2, 0.0), rz=3.0)
    add(build_env_building_ruined_corner, "Env_Bldg_Corner_E",  (12.2,  7.9, 0.0), rz=-6.0)
    add(build_env_wall_ruined_brick,      "Env_Wall_Far_W",     (-16.5, 6.2, 0.0), rz=18.0)
    add(build_env_wall_ruined_brick,      "Env_Wall_Far_E",     (16.8,  6.4, 0.0), rz=-15.0)

    # 4. Background Street Props, Cars, Police Cruiser, Medical Tent, Crates, Gates & Lamps
    add(build_env_wrecked_car,        "Env_Car_W",            (-7.8,  4.0, 0.0), rz=-16.0)
    add(build_env_police_cruiser,     "Env_PoliceCruiser_E",  ( 8.6,  4.3, 0.0), rz=166.0)
    add(build_env_medical_tent,       "Env_MedicalTent_C",    ( 0.3,  9.4, 0.0), rz=3.0)
    add(build_env_supply_crate_loot,  "Env_SupplyCrate_W",    (-5.6,  3.75, 0.0), rz=18.0)
    add(build_env_supply_crate_loot,  "Env_SupplyCrate_E",    ( 2.4,  3.85, 0.0), rz=-22.0)
    add(build_env_barricade_gate,     "Env_BarricadeGate_W",  (-15.0, 3.85, 0.0), rz=18.0)
    add(build_env_barricade_gate,     "Env_BarricadeGate_E",  ( 15.0, 3.85, 0.0), rz=-18.0)
    add(build_env_sandbag_barricade,  "Env_Sandbags_N",       (-1.4,  3.85, 0.0), rz=-6.0)
    add(build_env_jersey_barrier,     "Env_Barrier_N1",     (-11.4, 3.35, 0.0), rz=4.0)
    add(build_env_jersey_barrier,     "Env_Barrier_N2",     ( 3.8,  3.45, 0.0), rz=-5.0)
    add(build_env_street_lamp_broken, "Env_Lamp_W",         (-9.2,  3.05, 0.0), rz=-8.0)
    add(build_env_street_lamp_broken, "Env_Lamp_E",         ( 6.8,  3.10, 0.0), rz=174.0)
    add(build_env_fire_barrel,        "Env_FireBarrel_W",   (-4.4,  3.65, 0.0), rz=25.0)
    add(build_env_fire_barrel,        "Env_FireBarrel_E",   ( 4.6,  3.75, 0.0), rz=-40.0)
    add(build_env_rubble_crater,      "Env_Rubble_N1",      (-8.2,  5.6, 0.0), rz=30.0, sc=0.88)
    add(build_env_rubble_crater,      "Env_Rubble_N2",      ( 9.4,  5.8, 0.0), rz=-45.0, sc=0.92)

    # 5. Dead Trees & Overgrown Grass / Shrubs Along Ruin Margins
    add(build_env_dead_tree, "Env_DeadTree_W", (-15.2, 8.2, 0.0), rz=25.0)
    add(build_env_dead_tree, "Env_DeadTree_E", ( 15.4, 8.6, 0.0), rz=-40.0)
    add(build_env_dead_tree, "Env_DeadTree_C", (  0.8, 10.6, 0.0), rz=110.0, sc=0.90)

    for k, (bx, by, sc, rz) in enumerate((
        (-13.8, 4.4, 1.10, 15), (-7.0, 5.2, 0.95, 70), (-1.8, 5.2, 1.05, 130),
        ( 2.8,  5.0, 0.90, 40), ( 7.6, 5.4, 1.15, 200), (13.6, 4.5, 1.00, 310),
    )):
        add(build_env_overgrown_bush, f"Env_Bush_N_{k}", (bx, by, 0.0), rz=rz, sc=sc)

    for k, (gx, gy, sc, rz) in enumerate((
        (-14.2, 3.1, 1.1, 20), (-10.4, 3.2, 0.95, 85), (-5.8, 3.2, 1.05, 140),
        (-2.8,  3.3, 1.0, 210), ( 0.4, 3.4, 1.15, 45), ( 3.0, 3.2, 0.95, 175),
        ( 6.0,  3.3, 1.05, 95), (10.2, 3.2, 1.10, 260), (14.4, 3.1, 1.05, 15),
    )):
        add(build_env_grass_clump_tall, f"Env_Grass_N_{k}", (gx, gy, 0.0), rz=rz, sc=sc)

    # 6. South/Foreground Shoulder (low props/grass/rubble + flank barriers so default camera stays 100% clear)
    add(build_env_jersey_barrier, "Env_Barrier_S1", (-10.8, -3.55, 0.0), rz=-3.0)
    add(build_env_jersey_barrier, "Env_Barrier_S2", ( 10.8, -3.55, 0.0), rz=5.0)
    add(build_env_rubble_crater,  "Env_Rubble_S1",  (-12.6, -5.8,  0.0), rz=15.0, sc=0.82)
    add(build_env_rubble_crater,  "Env_Rubble_S2",  ( 12.6, -5.6,  0.0), rz=-25.0, sc=0.82)
    add(build_env_wrecked_car,    "Env_Car_FlankS", (-14.8, -6.2,  0.0), rz=22.0)
    add(build_env_dead_tree,      "Env_Tree_FlankS",( 15.8, -6.8,  0.0), rz=65.0, sc=0.88)

    for k, (gx, gy, sc, rz) in enumerate((
        (-13.5, -3.15, 1.0, 40), (-8.5, -3.20, 0.95, 120), (-3.5, -3.25, 0.90, 220),
        ( 3.2,  -3.25, 0.92, 75), ( 8.4, -3.20, 1.00, 190), (13.4, -3.15, 1.05, 300),
    )):
        add(build_env_grass_clump_tall, f"Env_Grass_S_{k}", (gx, gy, 0.0), rz=rz, sc=sc)

    # 7. Wet Road Puddles, Building Foundation Grounding/Fences & 360° Ruined City Skyline
    for extra_fn in (
        _build_wet_road_puddles,
        _build_foundation_and_street_clutter,
        _build_distant_city_skyline,
    ):
        e_obj, e_tris = extra_fn(materials, idx_map, col)
        placed.append(e_obj)
        total_tris += e_tris

    return placed, total_tris
