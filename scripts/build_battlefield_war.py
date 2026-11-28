"""Build & export rich, matte, Baked-AO War-Torn Human Fortress Siege-Lane Battlefield GLB + QA render."""
import json
import math
import os
import struct
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(SCRIPT_DIR)
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import bmesh
import bpy
import numpy as np
from mathutils import Euler, Vector
from mathutils.bvhtree import BVHTree

from build_survivor import clear_scene, export_glb, make_collection, world_bounds
from environment_apocalypse import (
    _add_broken_glass_window,
    _place_piece,
    build_env_dead_tree,
    build_env_fire_barrel,
    build_env_grass_clump_tall,
    build_env_jersey_barrier,
    build_env_police_cruiser,
    build_env_rubble_crater,
    build_env_sandbag_barricade,
    build_env_street_lamp_broken,
    build_env_wrecked_car,
)
from mesh_utils import (
    add_box,
    add_cylinder,
    apply_box_uvs,
    apply_sharp_smooth_bmesh,
    finalize_mesh,
)
from palette import create_materials
from render_environment import _add_bounded_atmosphere_haze, _add_dusk_lights
from render_preview import aim_camera, configure_renderer, load_rgba_np, render_image, save_rgba_np


def _assert_pure_tris(mesh_objs):
    for m in mesh_objs:
        non_tris = sum(1 for p in m.data.polygons if len(p.vertices) != 3)
        if non_tris:
            raise RuntimeError(f"Non-triangle faces on {m.name}: {non_tris}")


def _inspect_glb(glb_path):
    with open(glb_path, "rb") as f:
        raw = f.read()
    jlen = struct.unpack("<I", raw[12:16])[0]
    g = json.loads(raw[20:20 + jlen].decode("utf-8"))
    meshes_meta = g.get("meshes", [])
    has_color0 = (
        len(meshes_meta) > 0
        and all(
            any("COLOR_0" in prim.get("attributes", {}) for prim in m.get("primitives", []))
            for m in meshes_meta
        )
    )
    return {
        "bytes": len(raw),
        "meshes": len(meshes_meta),
        "mesh_names": [m.get("name", "") for m in meshes_meta],
        "materials": len(g.get("materials", [])),
        "material_defs": g.get("materials", []),
        "images": len(g.get("images", [])),
        "has_color0": has_color0,
    }


def _add_barbed_coil(bm, p0, p1, radius=0.18, turns=4, mat_idx=0):
    """Build lightweight low-poly spiral barbed wire coil segments between p0 and p1."""
    v0, v1 = Vector(p0), Vector(p1)
    axis = v1 - v0
    if axis.length < 0.05:
        return
    z_dir = axis.normalized()
    ref = Vector((0, 0, 1)) if abs(z_dir.z) < 0.8 else Vector((0, 1, 0))
    x_dir = z_dir.cross(ref).normalized()
    y_dir = z_dir.cross(x_dir).normalized()

    steps = max(8, turns * 4)
    pts = []
    for i in range(steps + 1):
        t = i / steps
        ang = t * turns * 2.0 * math.pi
        pos = v0 + axis * t + (x_dir * math.cos(ang) + y_dir * math.sin(ang)) * radius
        pts.append(tuple(pos))
    for i in range(steps):
        add_cylinder(bm, pts[i], pts[i + 1], 0.015, 0.015, segments=3, mat_idx=mat_idx)


def _add_czech_hedgehog(bm, cx, cy, cz=0.0, scale=0.85, yaw=0.0, mat_steel=0, mat_rust=0):
    """Three crossed rusted steel I-beams anchored in the earth as anti-tank obstacle."""
    axes = (
        Vector(( 0.85,  0.52, 0.90)),
        Vector((-0.85,  0.52, 0.90)),
        Vector(( 0.00, -0.92, 0.90)),
    )
    rot_m = Euler((0.0, 0.0, yaw), "XYZ").to_matrix()
    center = Vector((cx, cy, cz + 0.44 * scale))
    for i, a in enumerate(axes):
        d = (rot_m @ a).normalized() * (0.72 * scale)
        add_cylinder(bm, tuple(center - d), tuple(center + d),
                     0.065 * scale, 0.055 * scale, segments=4, mat_idx=mat_rust if i % 2 else mat_steel)


def build_muddy_battlefield_terrain(materials, idx_map, col):
    """War-torn matte brown street & mud-buried broken asphalt avenue with curbs, sidewalks & duckboards."""
    bm = bmesh.new()
    m_mud = idx_map["Mat_Env_MudWet"]
    m_asph = idx_map["Mat_Env_AsphaltCracked"]
    m_line = idx_map["Mat_Env_RoadStripe"]
    m_wood = idx_map["Mat_Env_WoodPlank"]
    m_conc = idx_map["Mat_Env_ConcreteCracked"]
    m_dark = idx_map["Mat_Env_ConcreteDark"]
    m_brick = idx_map["Mat_Env_BrickRuined"]
    m_metal = idx_map["Mat_Env_MetalScrap"]

    # Outer horizon skirt (X in [-24, +38], Y in [-22, +22], top at Z = -0.02)
    add_box(bm, (7.0, 0.0, -0.10), (62.0, 44.0, 0.16), mat_idx=m_mud)

    # Subdivided visible battlegrid (X in [-10.0, +18.0], Y in [-8.0, +8.0]) for crisp baked AO
    x0, x1, nx = -10.0, 18.0, 26
    y0, y1, ny = -8.0, 8.0, 16
    grid_verts = []
    for iy in range(ny + 1):
        row = []
        wy = y0 + (y1 - y0) * (iy / ny)
        for ix in range(nx + 1):
            wx = x0 + (x1 - x0) * (ix / nx)
            wz = 0.0
            if abs(wy) >= 4.2:
                edge_t = min(1.0, (abs(wy) - 4.2) / 3.8)
                wz = edge_t * 0.14 * (0.5 + 0.5 * math.sin(wx * 0.50 + wy * 0.70))
            row.append(bm.verts.new((wx, wy, wz)))
        grid_verts.append(row)

    for iy in range(ny):
        for ix in range(nx):
            f = bm.faces.new((
                grid_verts[iy][ix],
                grid_verts[iy][ix + 1],
                grid_verts[iy + 1][ix + 1],
                grid_verts[iy + 1][ix],
            ))
            f.material_index = m_mud

    # 5 fragmented mud-buried asphalt road slabs along center avenue (flush top at Z = +0.002)
    asphalt_slabs = (
        (-2.9,  0.05, 3.0, 4.9,  0.015),
        ( 0.9, -0.10, 3.4, 4.6, -0.022),
        ( 5.0,  0.08, 3.6, 4.8,  0.018),
        ( 9.4, -0.06, 3.8, 4.7, -0.016),
        (14.2,  0.04, 4.4, 5.0,  0.012),
    )
    for ax, ay, aw, ad, arz in asphalt_slabs:
        add_box(bm, (ax, ay, -0.004), (aw, ad, 0.012), rot=(0.0, 0.0, arz), mat_idx=m_asph)

    # Faded broken yellow road center dashes (top at Z = +0.004)
    for dx in (-3.2, -0.4, 2.2, 5.2, 8.2, 11.4, 14.6):
        add_box(bm, (dx, 0.02 * math.sin(dx), 0.001), (1.35, 0.13, 0.006),
                rot=(0.0, 0.0, 0.018 * math.cos(dx)), mat_idx=m_line)

    # Weathered broken zebra crosswalk bars framing the Overpass approach (x = 10.65)
    for k, zy in enumerate((-1.90, -0.95, 0.00, 0.95, 1.90)):
        add_box(bm, (10.65 + (k % 2) * 0.05, zy, 0.001), (1.28, 0.34, 0.006),
                rot=(0.0, 0.0, 0.022 * ((k % 3) - 1)), mat_idx=m_conc)

    # 2 Flush cast-iron street manhole covers on cracked asphalt
    for mx, my in ((1.40, 0.95), (8.35, -0.88)):
        add_cylinder(bm, (mx, my, -0.002), (mx, my, 0.004), 0.35, 0.34, segments=12, mat_idx=m_dark)
        add_cylinder(bm, (mx, my, -0.001), (mx, my, 0.005), 0.28, 0.28, segments=12, mat_idx=m_metal)
        add_box(bm, (mx, my, 0.006), (0.48, 0.04, 0.004), mat_idx=m_dark)

    # 4 Sidewalk gutter storm drain grates along curb edges
    for gx, gy in ((0.35, 2.58), (6.75, 2.58), (0.35, -2.58), (6.75, -2.58)):
        add_box(bm, (gx, gy, 0.002), (0.76, 0.38, 0.012), mat_idx=m_dark)
        for bx in (-0.24, -0.08, 0.08, 0.24):
            add_box(bm, (gx + bx, gy, 0.008), (0.042, 0.30, 0.010), mat_idx=m_metal)

    # Shattered concrete sidewalk curbs (y = +/-2.82) & sidewalk pavement chunks along BOTH flanks
    curb_runs = (
        (-2.8,  2.82, 2.4,  0.02, 0.01),
        ( 0.5,  2.84, 2.6, -0.03, 0.02),
        ( 4.0,  2.80, 2.5,  0.04,-0.02),
        ( 7.6,  2.85, 2.8, -0.02, 0.01),
        (11.6,  2.82, 2.6,  0.03, 0.02),
        (14.8,  2.84, 2.2, -0.02,-0.01),
        (-2.6, -2.82, 2.5, -0.02, 0.02),
        ( 0.8, -2.84, 2.4,  0.03,-0.01),
        ( 4.3, -2.80, 2.7, -0.03, 0.02),
        ( 8.0, -2.85, 2.6,  0.02,-0.02),
        (11.8, -2.82, 2.5, -0.04, 0.01),
        (14.8, -2.84, 2.2,  0.02, 0.02),
    )
    for idx, (cx, cy, clen, rz, tilt) in enumerate(curb_runs):
        side_s = 1.0 if cy > 0 else -1.0
        add_box(bm, (cx, cy, 0.052), (clen, 0.34, 0.11),
                rot=(tilt, 0.015 * side_s, rz), bevel=0.025,
                mat_idx=m_conc if idx % 2 == 0 else m_dark)
        # Sidewalk concrete slab backing behind curb (|Y| = 3.15..4.85, low 0.035m flush)
        add_box(bm, (cx + 0.15, cy + side_s * 1.02, 0.015), (clen * 1.12, 1.72, 0.04),
                rot=(0.0, 0.0, rz * 0.5),
                mat_idx=m_dark if idx % 3 == 0 else m_conc)

    # Low broken curb rubble chunks strictly along curb margins (|Y| in [2.95, 4.25])
    curb_debris = (
        (-1.4,  3.15, 0.85, 0.52, 0.16,  0.32, m_conc),
        ( 2.2,  3.08, 0.92, 0.56, 0.14, -0.24, m_brick),
        ( 6.6,  3.12, 0.78, 0.48, 0.15,  0.42, m_dark),
        ( 9.5,  3.25, 0.95, 0.58, 0.18, -0.18, m_brick),
        (-1.0, -3.12, 0.88, 0.52, 0.15, -0.28, m_brick),
        ( 1.9, -3.10, 0.82, 0.50, 0.16,  0.36, m_conc),
        ( 7.2, -3.14, 0.90, 0.54, 0.17, -0.22, m_dark),
        (10.2, -3.22, 0.86, 0.52, 0.16,  0.26, m_conc),
    )
    for dx, dy, dw, dd, dh, rz, mat_i in curb_debris:
        add_box(bm, (dx, dy, 0.03), (dw, dd, dh), rot=(0.08, -0.07, rz), bevel=0.04, mat_idx=mat_i)

    # 4 sunken wooden duckboards near Fortress approach (Z <= 0.014)
    for dx, dy, length, rz in (
        (-4.0,  2.35, 1.9,  0.04),
        (-1.3,  2.55, 1.8, -0.05),
        (-3.8, -2.35, 1.9, -0.04),
        (-1.1, -2.55, 1.8,  0.05),
    ):
        add_box(bm, (dx, dy, 0.006), (length, 0.42, 0.012), rot=(0.015, -0.01, rz), mat_idx=m_wood)
        for sx in (-0.65, -0.22, 0.22, 0.65):
            add_box(bm, (dx + sx * (length / 2.0), dy, 0.011), (0.14, 0.46, 0.009),
                    rot=(-0.015, 0.015, rz + 0.03 * sx), mat_idx=m_wood)

    # Outer earth berms framing beyond sidewalks
    for mx, my, mw, md, mh, rz in (
        (-6.0,  11.0, 18.0, 7.5, 1.15,  0.10),
        ( 7.0,  11.5, 20.0, 7.5, 1.25, -0.06),
        (-5.5, -11.0, 18.0, 7.5, 1.10, -0.08),
        ( 7.5, -11.5, 20.0, 7.5, 1.20,  0.08),
    ):
        add_box(bm, (mx, my, mh * 0.30), (mw, md, mh), rot=(0.0, 0.0, rz),
                bevel=0.40, taper_top=(0.56, 0.54), mat_idx=m_mud)

    obj, tris = finalize_mesh("Env_MuddyGround", bm, materials, collection=col)
    apply_box_uvs(obj, tex_scale=0.24)
    return obj, tris


def build_human_fortress_base(materials, idx_map, col):
    """Detailed Apocalypse Scrap-Metal Fortress + Blast Gate + Watchtower + Forward Pillboxes."""
    bm = bmesh.new()
    m_steel = idx_map["Mat_Env_FortressSteel"]
    m_rust = idx_map["Mat_Env_RustHeavy"]
    m_wood = idx_map["Mat_Env_WoodPlank"]
    m_bag = idx_map["Mat_Env_Sandbag"]
    m_wire = idx_map["Mat_Env_BarbedWire"]
    m_haz = idx_map["Mat_Env_HazardYellow"]
    m_blue = idx_map["Mat_Env_BeaconBlue"]
    m_ember = idx_map["Mat_Env_EmberGlow"]
    m_fire = idx_map["Mat_Env_FireCore"]
    m_conc = idx_map["Mat_Env_ConcreteDark"]
    m_metal = idx_map["Mat_Env_MetalScrap"]
    m_crate = idx_map["Mat_Env_CrateGreen"]

    # 1. Angled Scrap-Metal Palisade Perimeter Wings
    wall_segments = (
        (-5.65,  2.55, 2.35, 3.15, -14.0),
        (-6.35,  4.45, 2.25, 3.25, -34.0),
        (-7.95,  5.55, 2.40, 3.00, -70.0),
        (-5.65, -2.55, 2.35, 3.15,  14.0),
        (-6.35, -4.45, 2.25, 3.25,  34.0),
        (-7.95, -5.55, 2.40, 3.00,  70.0),
    )
    for idx, (wx, wy, wlen, wh, rz_deg) in enumerate(wall_segments):
        rz = math.radians(rz_deg)
        add_box(bm, (wx, wy, wh * 0.5), (0.34, wlen, wh), rot=(0.0, 0.0, rz), bevel=0.03, mat_idx=m_steel)
        add_box(bm, (wx, wy, 0.22), (0.58, wlen * 0.96, 0.44), rot=(0.0, 0.0, rz), bevel=0.04, mat_idx=m_conc)
        for k in (-0.36, 0.36):
            rx = wx - math.sin(rz) * (wlen * k)
            ry = wy + math.cos(rz) * (wlen * k)
            add_box(bm, (rx + 0.14 * math.cos(rz), ry + 0.14 * math.sin(rz), wh * 0.52),
                    (0.18, 0.16, wh * 1.02), rot=(0.0, 0.0, rz), mat_idx=m_rust if idx % 2 else m_metal)
        add_box(bm, (wx + 0.19 * math.cos(rz), wy + 0.19 * math.sin(rz), wh * 0.46),
                (0.06, wlen * 0.55, 0.72), rot=(0.06, 0.0, rz), mat_idx=m_rust)
        if abs(wy) < 3.5:
            add_box(bm, (wx + 0.21 * math.cos(rz), wy + 0.21 * math.sin(rz), 1.55),
                    (0.05, wlen * 0.48, 0.24), rot=(0.0, 0.0, rz), mat_idx=m_haz)
        add_box(bm, (wx, wy, wh + 0.14), (0.48, wlen * 0.92, 0.28), rot=(0.0, 0.0, rz), bevel=0.05, mat_idx=m_bag)
        p_start = (wx + 0.22 * math.cos(rz) - math.sin(rz) * wlen * 0.45,
                   wy + 0.22 * math.sin(rz) + math.cos(rz) * wlen * 0.45, wh + 0.42)
        p_end = (wx + 0.22 * math.cos(rz) + math.sin(rz) * wlen * 0.45,
                 wy + 0.22 * math.sin(rz) - math.cos(rz) * wlen * 0.45, wh + 0.42)
        _add_barbed_coil(bm, p_start, p_end, radius=0.18, turns=4, mat_idx=m_wire)
        bx = wx - 0.85 * math.cos(rz)
        by = wy - 0.85 * math.sin(rz)
        add_cylinder(bm, (bx, by, 0.0), (wx - 0.15 * math.cos(rz), wy - 0.15 * math.sin(rz), wh * 0.72),
                     0.09, 0.08, segments=6, mat_idx=m_wood)

    # 2. Central Armored Steel Blast Gate Towers + Ribbed Overhead Gantry
    for side in (-1.0, 1.0):
        gy = side * 1.48
        add_box(bm, (-5.38, gy, 1.65), (0.72, 0.68, 3.30), bevel=0.04, taper_top=(0.90, 0.90), mat_idx=m_conc)
        add_box(bm, (-5.34, gy, 1.55), (0.78, 0.56, 2.40), bevel=0.02, mat_idx=m_steel)
        add_box(bm, (-4.98, gy, 1.40), (0.08, 0.46, 0.34), mat_idx=m_haz)
        add_box(bm, (-5.38, gy, 3.44), (0.28, 0.28, 0.28), bevel=0.04, mat_idx=m_blue)
        for sb_k in range(3):
            add_box(bm, (-4.98, gy + side * 0.42 + (sb_k - 1) * 0.18, 0.22 + sb_k * 0.20),
                    (0.54, 0.42, 0.22), rot=(0.0, 0.0, side * 0.35), bevel=0.04, mat_idx=m_bag)

    add_box(bm, (-5.38, 0.0, 3.12), (0.78, 3.65, 0.52), bevel=0.04, mat_idx=m_steel)
    add_box(bm, (-5.00, 0.0, 3.12), (0.08, 2.60, 0.24), mat_idx=m_haz)
    # Overhead steel structural cross-ribs atop Blast Gate Gantry (adds crisp top-down detail)
    for ry in (-1.2, -0.4, 0.4, 1.2):
        add_box(bm, (-5.38, ry, 3.40), (0.86, 0.14, 0.08), mat_idx=m_rust)
    add_box(bm, (-5.38, 0.0, 3.40), (0.14, 3.30, 0.07), mat_idx=m_metal)
    _add_barbed_coil(bm, (-5.20, -1.75, 3.58), (-5.20, 1.75, 3.58), radius=0.20, turns=5, mat_idx=m_wire)
    for side in (-1.0, 1.0):
        add_box(bm, (-5.58, side * 1.24, 1.15), (0.78, 0.12, 2.25), rot=(0.0, 0.0, side * 0.38), bevel=0.02, mat_idx=m_rust)

    # 3. Elevated Guard Watchtower ("Menara Jaga") at X = -6.50, Y = +3.35
    wt_x, wt_y = -6.50, 3.35
    wt_r = 1.02
    wt_h = 3.45
    corners = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    for cx, cy in corners:
        lx0, ly0 = wt_x + cx * (wt_r + 0.16), wt_y + cy * (wt_r + 0.16)
        lx1, ly1 = wt_x + cx * wt_r, wt_y + cy * wt_r
        add_cylinder(bm, (lx0, ly0, 0.0), (lx1, ly1, wt_h), 0.13, 0.10, segments=6, mat_idx=m_wood)
        add_cylinder(bm, (lx1, ly1, wt_h), (lx1, ly1, wt_h + 1.95), 0.08, 0.07, segments=6, mat_idx=m_wood)

    for c_i in range(4):
        c0 = corners[c_i]
        c1 = corners[(c_i + 1) % 4]
        add_cylinder(bm, (wt_x + c0[0] * (wt_r + 0.14), wt_y + c0[1] * (wt_r + 0.14), 0.35),
                     (wt_x + c1[0] * (wt_r + 0.05), wt_y + c1[1] * (wt_r + 0.05), wt_h * 0.52), 0.05, 0.05, segments=4, mat_idx=m_wood)
        add_cylinder(bm, (wt_x + c1[0] * (wt_r + 0.14), wt_y + c1[1] * (wt_r + 0.14), 0.35),
                     (wt_x + c0[0] * (wt_r + 0.05), wt_y + c0[1] * (wt_r + 0.05), wt_h * 0.52), 0.05, 0.05, segments=4, mat_idx=m_wood)

    add_box(bm, (wt_x, wt_y, wt_h), (2.48, 2.48, 0.20), bevel=0.03, mat_idx=m_wood)
    for wall_pos, wall_sz in (
        ((wt_x + 1.12, wt_y, wt_h + 0.45), (0.20, 2.35, 0.72)),
        ((wt_x - 1.12, wt_y, wt_h + 0.45), (0.20, 2.35, 0.72)),
        ((wt_x, wt_y - 1.12, wt_h + 0.45), (2.35, 0.20, 0.72)),
        ((wt_x, wt_y + 1.12, wt_h + 0.45), (2.35, 0.20, 0.72)),
    ):
        add_box(bm, wall_pos, wall_sz, bevel=0.02, mat_idx=m_steel)
    add_box(bm, (wt_x + 1.12, wt_y, wt_h + 0.90), (0.28, 2.10, 0.24), bevel=0.04, mat_idx=m_bag)

    # Sloped corrugated watchtower roof + overhead structural cross-ribs (reads crisply from 47deg camera)
    add_box(bm, (wt_x, wt_y, wt_h + 2.02), (2.68, 2.68, 0.18), rot=(0.0, -0.14, 0.0), bevel=0.03, mat_idx=m_rust)
    for ry in (-0.90, 0.0, 0.90):
        add_box(bm, (wt_x, wt_y + ry, wt_h + 2.13), (2.74, 0.14, 0.07), rot=(0.0, -0.14, 0.0), mat_idx=m_metal)
    for sy_off in (-0.58, 0.58):
        add_cylinder(bm, (wt_x + 1.05, wt_y + sy_off, wt_h + 1.65), (wt_x + 1.48, wt_y + sy_off - 0.10, wt_h + 1.50),
                     0.14, 0.20, segments=6, mat_idx=m_metal)
        add_box(bm, (wt_x + 1.48, wt_y + sy_off - 0.10, wt_h + 1.50), (0.05, 0.26, 0.26), mat_idx=m_fire)
    add_cylinder(bm, (wt_x - 0.35, wt_y, wt_h + 2.05), (wt_x - 0.35, wt_y, wt_h + 4.10), 0.055, 0.03, segments=6, mat_idx=m_metal)
    add_box(bm, (wt_x - 0.35, wt_y, wt_h + 4.18), (0.22, 0.22, 0.26), bevel=0.03, mat_idx=m_ember)

    # 4. 2 Forward Curved Sandbag Firing Pillboxes + Stacked Military Ammo Crates
    for side in (-1.0, 1.0):
        px, py = -4.25, side * 2.15
        for row_i in range(2):
            add_box(bm, (px + row_i * 0.06, py, 0.18 + row_i * 0.28),
                    (0.55, 1.45, 0.30), rot=(0.0, 0.0, -side * 0.42), bevel=0.05, mat_idx=m_bag)
        # Ammo crates nestled behind pillbox
        add_box(bm, (px - 0.45, py + side * 0.22, 0.24), (0.58, 0.44, 0.48), rot=(0.0, 0.0, side * 0.25), bevel=0.02, mat_idx=m_crate)
        add_box(bm, (px - 0.42, py + side * 0.24, 0.62), (0.44, 0.34, 0.28), rot=(0.0, 0.0, -side * 0.15), bevel=0.02, mat_idx=m_crate)

    # 5. 2 Front Anti-Tank Czech Hedgehogs flanking approach
    for hx, hy, sc, yaw in (
        (-4.15,  2.95, 0.86,  0.42),
        (-4.15, -2.95, 0.86, -0.48),
    ):
        _add_czech_hedgehog(bm, hx, hy, cz=0.0, scale=sc, yaw=yaw, mat_steel=m_steel, mat_rust=m_rust)

    obj, tris = finalize_mesh("Env_HumanFortress", bm, materials, collection=col)
    apply_box_uvs(obj, tex_scale=0.52)
    return obj, tris


def _build_war_ruin_piece(materials, idx_map, col, name, loc, rot_z_deg=0.0, height=7.0, variant=0):
    """Artillery-shelled abandoned building ruin with recessed windows, stringcourse, balcony, AC & awning."""
    bm = bmesh.new()
    m_conc = idx_map["Mat_Env_ConcreteCracked"]
    m_dark = idx_map["Mat_Env_ConcreteDark"]
    m_brick = idx_map["Mat_Env_BrickRuined"]
    m_plaster = idx_map["Mat_Env_PlasterDamaged"]
    m_rust = idx_map["Mat_Env_RustHeavy"]
    m_metal = idx_map["Mat_Env_MetalScrap"]
    m_glass = idx_map["Mat_Env_GlassBroken"]
    m_wood = idx_map["Mat_Env_WoodPlank"]
    m_trim = idx_map["Mat_Env_UrbanTrim"]
    m_haz = idx_map["Mat_Env_HazardYellow"]

    w, d = 5.4, 3.8
    wall_mat = m_brick if variant % 2 == 0 else m_conc
    # Foundation plinth + rear wall (+Y) + left/right flank walls
    add_box(bm, (0.0, 0.0, 0.22), (w + 0.55, d + 0.45, 0.44), bevel=0.08, mat_idx=m_dark)
    add_box(bm, (0.0, d * 0.42, height * 0.46), (w, 0.34, height * 0.92), bevel=0.03, mat_idx=wall_mat)
    add_box(bm, (-w * 0.45, 0.0, height * 0.42), (0.36, d, height * 0.84), bevel=0.03, mat_idx=m_plaster)
    add_box(bm, ( w * 0.45, 0.0, height * 0.36), (0.36, d, height * 0.72), bevel=0.03, mat_idx=m_conc)

    # Avenue-facing (-Y) ground-floor piers & broken storefront parapet (frames sidewalk)
    add_box(bm, (-1.85, -d * 0.42, 1.65), (1.30, 0.34, 2.85), mat_idx=m_brick)
    add_box(bm, ( 0.00, -d * 0.42, 0.65), (2.40, 0.34, 0.88), mat_idx=m_brick)
    add_box(bm, ( 1.85, -d * 0.42, 1.55), (1.28, 0.34, 2.65), mat_idx=wall_mat)
    add_box(bm, (-0.15, -d * 0.42, 3.15), (4.60, 0.36, 0.42), mat_idx=m_dark)

    # Horizontal concrete stringcourse / floor-divider belt ledge around facade
    add_box(bm, (0.0, -d * 0.45, height * 0.46), (w + 0.22, 0.22, 0.16), mat_idx=m_dark)
    add_box(bm, (-w * 0.48, 0.0, height * 0.46), (0.22, d + 0.18, 0.16), mat_idx=m_dark)

    # Corner structural columns + exposed bent rebar rods
    col_heights = (height * 0.88, height * 0.74, height * 0.96, height * 0.62)
    col_xy = ((-w * 0.46, -d * 0.44), (w * 0.46, -d * 0.44), (-w * 0.46, d * 0.44), (w * 0.46, d * 0.44))
    for (cx, cy), ch in zip(col_xy, col_heights):
        add_box(bm, (cx, cy, ch * 0.5), (0.44, 0.44, ch), bevel=0.03, mat_idx=m_dark)
        for rk in range(2):
            add_cylinder(bm, (cx + (rk - 0.5) * 0.10, cy, ch - 0.05),
                         (cx + (rk - 0.5) * 0.18, cy + (0.10 if rk else -0.10), ch + 0.55),
                         0.022, 0.015, segments=4, mat_idx=m_rust)

    # Collapsed 2nd-floor slab + jagged upper bay wall + rooftop HVAC unit & antenna
    add_box(bm, (-0.35, 0.10, height * 0.48), (w * 0.86, d * 0.82, 0.24),
            rot=(0.22 if variant % 2 == 0 else -0.18, 0.14, 0.04), bevel=0.04, mat_idx=m_conc)
    add_box(bm, (-0.95, -d * 0.42, height * 0.74), (w * 0.54, 0.32, 0.62),
            rot=(0.04, -0.05, 0.0), bevel=0.03, mat_idx=m_dark)
    add_box(bm, (-1.10,  0.35, height * 0.78), (2.40, 2.90, 0.20), mat_idx=m_dark)
    add_box(bm, (-1.35,  0.45, height * 0.84), (1.05, 0.88, 0.54), bevel=0.02, mat_idx=m_trim)
    add_cylinder(bm, (-2.10, -0.85, height * 0.84), (-2.05, -0.78, height * 0.84 + 1.45), 0.032, 0.018, segments=5, mat_idx=m_metal)

    # Cantilevered broken 2nd-floor concrete balcony jutting toward street (-Y) with bent rails
    add_box(bm, (-0.85, -d * 0.56, height * 0.47), (2.35, 0.82, 0.18),
            rot=(0.08, -0.04, 0.0), bevel=0.02, mat_idx=m_conc)
    for bx in (-1.85, -1.05, -0.25, 0.20):
        add_cylinder(bm, (bx, -d * 0.66, height * 0.48), (bx + 0.04, -d * 0.68, height * 0.48 + 0.68),
                     0.022, 0.020, segments=4, mat_idx=m_rust)
    add_cylinder(bm, (-1.85, -d * 0.66, height * 0.48 + 0.64), (0.20, -d * 0.68, height * 0.48 + 0.56),
                 0.022, 0.022, segments=4, mat_idx=m_rust)

    # Real recessed windows with sills, lintels, shattered glass & wooden barricade planks
    _add_broken_glass_window(bm, (-0.65, -d * 0.43, 1.88), 1.05, 1.18, depth=0.34, along_x=True,
                             frame_mat=m_dark, glass_mat=m_glass, board_mat=m_wood, boarded=True, seed=10 + variant)
    _add_broken_glass_window(bm, ( 0.65, -d * 0.43, 1.88), 1.05, 1.18, depth=0.34, along_x=True,
                             frame_mat=m_dark, glass_mat=m_glass, board_mat=m_wood, boarded=False, seed=20 + variant)
    _add_broken_glass_window(bm, (-1.05, -d * 0.42, height * 0.66), 1.10, 1.12, depth=0.32, along_x=True,
                             frame_mat=m_dark, glass_mat=m_glass, board_mat=m_wood, boarded=True, seed=30 + variant)
    _add_broken_glass_window(bm, (-w * 0.45, -0.70, 2.05), 1.08, 1.16, depth=0.36, along_x=False,
                             frame_mat=m_dark, glass_mat=m_glass, board_mat=m_wood, boarded=True, seed=40 + variant)
    _add_broken_glass_window(bm, ( w * 0.45, -0.65, 2.05), 1.04, 1.12, depth=0.36, along_x=False,
                             frame_mat=m_dark, glass_mat=m_glass, board_mat=m_wood, boarded=True, seed=50 + variant)

    # Rusted corrugated shop awning + crooked hanging shop sign over sidewalk (-Y)
    add_box(bm, (0.35, -d * 0.56, 2.75), (3.45, 0.92, 0.07), rot=(0.24, -0.04, 0.0), mat_idx=m_trim)
    add_box(bm, (1.85, -d * 0.62, 3.25), (0.95, 0.08, 0.52), rot=(0.06, 0.14, 0.12), mat_idx=m_haz)
    add_cylinder(bm, (1.65, -d * 0.44, 3.55), (1.85, -d * 0.62, 3.50), 0.025, 0.022, segments=4, mat_idx=m_metal)

    # Vertical exterior drainage downspout + wall-mounted AC condenser box on West/East faces
    add_cylinder(bm, (-w * 0.49, 1.05, 0.24), (-w * 0.49, 1.05, height * 0.78), 0.065, 0.060, segments=6, mat_idx=m_rust)
    add_box(bm, (-w * 0.51, -0.70, 3.35), (0.42, 0.68, 0.48), rot=(0.08, -0.05, 0.0), bevel=0.02, mat_idx=m_trim)
    add_box(bm, ( w * 0.51,  0.55, 2.95), (0.42, 0.68, 0.48), rot=(-0.06, 0.06, 0.0), bevel=0.02, mat_idx=m_trim)

    # Front street rubble mound
    add_box(bm, (0.55, -d * 0.38, 0.42), (2.4, 1.35, 0.82), rot=(0.10, -0.12, 0.25), bevel=0.10, taper_top=(0.58, 0.55), mat_idx=m_brick)

    obj, _ = finalize_mesh(name, bm, materials, collection=col)
    obj.location = Vector(loc)
    obj.rotation_euler = Euler((0.0, 0.0, math.radians(rot_z_deg)), "XYZ")
    apply_box_uvs(obj, tex_scale=0.40)
    return obj


def _add_catenary_cable(bm, p0, p1, sag=0.58, segs=6, radius=0.018, mat_idx=0):
    """Build lightweight overhead sagging catenary cable spanning cleanly between street structures."""
    v0, v1 = Vector(p0), Vector(p1)
    pts = []
    for i in range(segs + 1):
        t = i / segs
        pos = v0.lerp(v1, t)
        pos.z -= sag * 4.0 * t * (1.0 - t)
        pts.append(tuple(pos))
    for i in range(segs):
        add_cylinder(bm, pts[i], pts[i + 1], radius, radius, segments=4, mat_idx=mat_idx)


def _build_fire_hydrant(materials, idx_map, collection=None, name="Tmp_Hydrant"):
    """0.4m x 0.4m x 0.85m weathered cast-iron red street fire hydrant on sidewalk pad."""
    bm = bmesh.new()
    m_red = idx_map["Mat_Env_BarrelRed"]
    m_rust = idx_map["Mat_Env_RustHeavy"]
    m_metal = idx_map["Mat_Env_MetalScrap"]
    m_conc = idx_map["Mat_Env_ConcreteDark"]

    add_box(bm, (0.0, 0.0, 0.03), (0.34, 0.34, 0.06), bevel=0.015, mat_idx=m_conc)
    add_cylinder(bm, (0.0, 0.0, 0.06), (0.0, 0.0, 0.62), 0.13, 0.115, segments=8, mat_idx=m_red)
    add_cylinder(bm, (0.0, 0.0, 0.62), (0.0, 0.0, 0.72), 0.145, 0.075, segments=8, mat_idx=m_rust)
    add_cylinder(bm, (0.0, 0.0, 0.72), (0.0, 0.0, 0.80), 0.045, 0.035, segments=6, mat_idx=m_metal)
    # Left & right hose nozzles + front pumper outlet
    add_cylinder(bm, (0.0, -0.18, 0.46), (0.0, 0.18, 0.46), 0.048, 0.048, segments=6, mat_idx=m_metal)
    add_cylinder(bm, (0.0, 0.0, 0.44), (0.17, 0.0, 0.44), 0.058, 0.052, segments=6, mat_idx=m_metal)

    apply_sharp_smooth_bmesh(bm, angle_deg=42.0)
    obj, tris = finalize_mesh(name, bm, materials, collection=collection, preserve_smooth=True)
    apply_box_uvs(obj, tex_scale=1.10)
    return obj, tris


def _build_street_clutter_bin(materials, idx_map, collection=None, name="Tmp_StreetTrash"):
    """Toppled dented sidewalk trash drum, scrap crate & bent road warning sign."""
    bm = bmesh.new()
    m_trim = idx_map["Mat_Env_UrbanTrim"]
    m_metal = idx_map["Mat_Env_MetalScrap"]
    m_haz = idx_map["Mat_Env_HazardYellow"]
    m_conc = idx_map["Mat_Env_ConcreteDark"]

    # Toppled metal trash drum lying sideways on sidewalk
    add_cylinder(bm, (-0.28, -0.08, 0.24), (0.34, 0.14, 0.21), 0.23, 0.22, segments=10, mat_idx=m_trim)
    add_box(bm, (0.48, 0.18, 0.12), (0.34, 0.28, 0.22), rot=(0.15, -0.18, 0.40), mat_idx=m_conc)
    # Bent road sign post & tilted yellow diamond panel
    add_cylinder(bm, (-0.42, 0.22, 0.0), (-0.30, 0.26, 1.35), 0.028, 0.025, segments=5, mat_idx=m_metal)
    add_box(bm, (-0.28, 0.28, 1.32), (0.04, 0.44, 0.44), rot=(0.78, 0.16, 0.22), mat_idx=m_haz)

    apply_sharp_smooth_bmesh(bm, angle_deg=42.0)
    obj, tris = finalize_mesh(name, bm, materials, collection=collection, preserve_smooth=True)
    apply_box_uvs(obj, tex_scale=0.95)
    return obj, tris


def _build_top_overpass_arch(materials, idx_map, col):
    """Shattered concrete highway overpass piers + snapped deck stubs framing East/top zombie spawn."""
    bm = bmesh.new()
    m_conc = idx_map["Mat_Env_ConcreteCracked"]
    m_dark = idx_map["Mat_Env_ConcreteDark"]
    m_asph = idx_map["Mat_Env_AsphaltCracked"]
    m_rust = idx_map["Mat_Env_RustHeavy"]
    m_haz = idx_map["Mat_Env_HazardYellow"]

    ox = 12.6
    for side in (-1.0, 1.0):
        py = side * 4.45
        # Heavy highway concrete pier footing & tapered column
        add_box(bm, (ox, py, 0.35), (2.3, 2.2, 0.70), bevel=0.06, mat_idx=m_dark)
        add_box(bm, (ox, py, 2.35), (1.75, 1.65, 3.90), bevel=0.05, taper_top=(0.86, 0.88), mat_idx=m_conc)
        add_box(bm, (ox, py - side * 0.86, 1.45), (0.22, 0.06, 0.65), mat_idx=m_haz)
        # Crosshead support beam
        add_box(bm, (ox, py - side * 0.35, 4.35), (2.5, 2.6, 0.58), bevel=0.04, mat_idx=m_dark)

        # Broken jagged overpass deck stub jutting inward toward center road (leaves ~4.7m sky gap open)
        stub_y = side * 3.55
        tilt_x = side * 0.06
        add_box(bm, (ox, stub_y, 4.78), (3.1, 2.75, 0.44), rot=(tilt_x, 0.0, side * 0.04), bevel=0.04, mat_idx=m_conc)
        add_box(bm, (ox, stub_y, 5.02), (2.95, 2.55, 0.08), rot=(tilt_x, 0.0, side * 0.04), mat_idx=m_asph)
        # Broken highway parapet guardrails
        add_box(bm, (ox - 1.38, stub_y, 5.28), (0.24, 2.45, 0.56), rot=(tilt_x, 0.0, side * 0.04), bevel=0.03, mat_idx=m_dark)
        add_box(bm, (ox + 1.38, stub_y, 5.28), (0.24, 2.45, 0.56), rot=(tilt_x, 0.0, side * 0.04), bevel=0.03, mat_idx=m_dark)

        # Snapped exposed steel rebar jutting inward from fractured concrete edge
        edge_y = side * 2.22
        for k, rx_off in enumerate((-1.0, -0.35, 0.35, 1.0)):
            add_cylinder(
                bm,
                (ox + rx_off, edge_y, 4.72 + (k % 2) * 0.10),
                (ox + rx_off + 0.12 * (k % 2 - 0.5), edge_y - side * (0.68 + 0.14 * (k % 2)), 4.48 - 0.15 * (k % 2)),
                0.032, 0.022, segments=4, mat_idx=m_rust,
            )

    obj, _ = finalize_mesh("Tmp_Overpass_Top", bm, materials, collection=col)
    apply_box_uvs(obj, tex_scale=0.36)
    return obj


def _build_military_ammo_stack(materials, idx_map, collection=None, name="Tmp_AmmoStack"):
    """Lightweight stacked olive military ammo/supply crates for sidewalk fortifications."""
    bm = bmesh.new()
    m_crate = idx_map["Mat_Env_CrateGreen"]
    m_wood = idx_map["Mat_Env_WoodPlank"]
    m_metal = idx_map["Mat_Env_MetalScrap"]

    add_box(bm, (0.0, 0.0, 0.24), (0.82, 0.58, 0.48), bevel=0.02, mat_idx=m_crate)
    add_box(bm, (0.0, 0.0, 0.25), (0.84, 0.10, 0.44), mat_idx=m_metal)
    add_box(bm, (0.14, 0.56, 0.20), (0.64, 0.44, 0.40), rot=(0.0, 0.0, 0.28), bevel=0.02, mat_idx=m_wood)
    add_box(bm, (-0.06, 0.08, 0.64), (0.58, 0.42, 0.34), rot=(0.0, 0.0, -0.22), bevel=0.02, mat_idx=m_crate)

    obj, tris = finalize_mesh(name, bm, materials, collection=collection)
    apply_box_uvs(obj, tex_scale=0.65)
    return obj, tris


def _merge_objects_into_single_mesh(name, src_objs, materials, col, preserve_smooth=False):
    """Merge transformed piece objects into 1 draw-call mesh while preserving Box UVs, normals & material indices."""
    bpy.context.view_layer.update()
    bm = bmesh.new()
    uv_dst = bm.loops.layers.uv.new("UVMap")

    for o in src_objs:
        me = o.data
        mat_xform = o.matrix_world.copy()
        bm_tmp = bmesh.new()
        bm_tmp.from_mesh(me)
        bmesh.ops.transform(bm_tmp, matrix=mat_xform, verts=bm_tmp.verts)
        uv_tmp = bm_tmp.loops.layers.uv.active
        v_map = {}
        for v in bm_tmp.verts:
            v_map[v.index] = bm.verts.new(v.co)
        for f in bm_tmp.faces:
            try:
                nf = bm.faces.new([v_map[v.index] for v in f.verts])
                nf.material_index = f.material_index
                nf.smooth = f.smooth
                if uv_tmp is not None:
                    for ls, ld in zip(f.loops, nf.loops):
                        ld[uv_dst].uv = ls[uv_tmp].uv
            except ValueError:
                pass
        bm_tmp.free()

    for o in src_objs:
        me = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.meshes.remove(me)

    return finalize_mesh(name, bm, materials, collection=col, preserve_smooth=preserve_smooth)


def _hemisphere_samples(count=24):
    """Deterministic golden-spiral cosine-biased unit sample vectors over +Z hemisphere."""
    samples = []
    golden_angle = math.pi * (3.0 - math.sqrt(5.0))
    for i in range(count):
        t = (i + 0.5) / count
        z = 0.14 + 0.84 * t
        r = math.sqrt(max(0.0, 1.0 - z * z))
        phi = golden_angle * i
        samples.append(Vector((r * math.cos(phi), r * math.sin(phi), z)).normalized())
    return samples


def _bake_scene_vertex_ao(objs):
    """Bake real BVH raycast contact AO, crevices & mud/soot grounding into 'Col' vertex colors."""
    bpy.context.view_layer.update()
    bm_all = bmesh.new()
    for obj in objs:
        bm_tmp = bmesh.new()
        bm_tmp.from_mesh(obj.data)
        bmesh.ops.transform(bm_tmp, matrix=obj.matrix_world, verts=bm_tmp.verts)
        v_map = {v.index: bm_all.verts.new(v.co) for v in bm_tmp.verts}
        for f in bm_tmp.faces:
            try:
                bm_all.faces.new([v_map[v.index] for v in f.verts])
            except ValueError:
                pass
        bm_tmp.free()

    bmesh.ops.recalc_face_normals(bm_all, faces=list(bm_all.faces))
    bvh = BVHTree.FromBMesh(bm_all)
    bm_all.free()

    samples = _hemisphere_samples(24)
    max_dist = 2.6

    for obj in objs:
        mesh = obj.data
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bm.verts.ensure_lookup_table()
        bm.faces.ensure_lookup_table()
        bm.normal_update()

        mat_names = [
            (slot.material.name if slot.material else "")
            for slot in obj.material_slots
        ]
        is_ground = obj.name == "Env_MuddyGround"
        cache = {}
        loop_colors = [None] * len(mesh.loops)
        m_world = obj.matrix_world

        for f in bm.faces:
            mname = mat_names[f.material_index] if f.material_index < len(mat_names) else ""
            skip_ao = any(k in mname for k in ("Glow", "Fire", "Ember", "Beacon", "Glass"))
            fn = f.normal
            if fn.length < 1e-6:
                fn = Vector((0.0, 0.0, 1.0))
            else:
                fn = fn.normalized()
            f_center = m_world @ f.calc_center_median()

            ref = Vector((0.0, 0.0, 1.0)) if abs(fn.z) < 0.85 else Vector((0.0, 1.0, 0.0))
            t1 = fn.cross(ref).normalized()
            t2 = fn.cross(t1).normalized()

            for loop in f.loops:
                if skip_ao:
                    loop_colors[loop.index] = (1.0, 1.0, 1.0, 1.0)
                    continue

                v_w = m_world @ loop.vert.co
                key = (
                    loop.vert.index,
                    int(round(fn.x * 4)),
                    int(round(fn.y * 4)),
                    int(round(fn.z * 4)),
                )
                cached = cache.get(key)
                if cached is None:
                    to_ctr = (f_center - v_w)
                    if to_ctr.length > 1e-5:
                        to_ctr.normalize()
                    origin = v_w + fn * 0.032 + to_ctr * 0.025
                    occ = 0.0
                    for s in samples:
                        r_dir = (t1 * s.x + t2 * s.y + fn * s.z).normalized()
                        hit_loc, _, _, hit_dist = bvh.ray_cast(origin, r_dir, max_dist)
                        if hit_loc is not None and hit_dist > 0.015:
                            occ += (1.0 - hit_dist / max_dist) ** 1.15
                    occ_frac = occ / len(samples)
                    ao = max(0.42, min(1.0, 1.0 - 0.58 * min(1.0, occ_frac * 1.65)))
                    r = g = b = ao

                    if is_ground:
                        if -6.0 <= v_w.x <= 16.0 and abs(v_w.y) <= 2.7:
                            lane_t = 1.0 - abs(v_w.y) / 2.7
                            r *= 1.0 - 0.11 * lane_t
                            g *= 1.0 - 0.13 * lane_t
                            b *= 1.0 - 0.15 * lane_t
                        rad = math.hypot(v_w.x - 3.0, v_w.y)
                        if rad > 19.0:
                            vig = min(1.0, (rad - 19.0) / 14.0)
                            r *= 1.0 - 0.34 * vig
                            g *= 1.0 - 0.36 * vig
                            b *= 1.0 - 0.38 * vig
                    else:
                        if 0.0 <= v_w.z < 0.78:
                            gf = ((1.0 - v_w.z / 0.78) ** 1.5) * 0.38
                            r = r * (1.0 - gf) + 0.56 * gf
                            g = g * (1.0 - gf) + 0.48 * gf
                            b = b * (1.0 - gf) + 0.42 * gf
                        if fn.z < -0.1:
                            b = min(1.0, b * 1.06)

                    cached = (max(0.0, min(1.0, r)), max(0.0, min(1.0, g)), max(0.0, min(1.0, b)), 1.0)
                    cache[key] = cached
                loop_colors[loop.index] = cached

        bm.free()
        col_attr = mesh.color_attributes.get("Col")
        if col_attr is None:
            col_attr = mesh.color_attributes.new(name="Col", type="BYTE_COLOR", domain="CORNER")
        col_data = col_attr.data
        for idx, c in enumerate(loop_colors):
            col_data[idx].color = c


def _prune_unused_materials(objs):
    """Strip unused material slots from meshes & remove unreferenced materials/images before export."""
    for obj in objs:
        mesh = obj.data
        used_idx = sorted({p.material_index for p in mesh.polygons})
        old_mats = [slot.material for slot in obj.material_slots]
        remap = {}
        kept_mats = []
        for old_i in used_idx:
            if 0 <= old_i < len(old_mats) and old_mats[old_i] is not None:
                remap[old_i] = len(kept_mats)
                kept_mats.append(old_mats[old_i])
        new_indices = [remap.get(p.material_index, 0) for p in mesh.polygons]
        mesh.materials.clear()
        for m in kept_mats:
            mesh.materials.append(m)
        mesh.polygons.foreach_set("material_index", new_indices)
        mesh.update()

    for mat in list(bpy.data.materials):
        if mat.users == 0:
            bpy.data.materials.remove(mat)
    for img in list(bpy.data.images):
        if img.users == 0:
            bpy.data.images.remove(img)


def build_war_battlefield_scene(materials, idx_map, collection=None):
    """Assemble lightweight 4-mesh Siege-Lane Human Fortress Diorama (dense left+right flanking detail)."""
    col = collection if collection is not None else bpy.context.scene.collection

    ground_obj, _ = build_muddy_battlefield_terrain(materials, idx_map, col)
    fortress_obj, _ = build_human_fortress_base(materials, idx_map, col)

    # Flanking bombed ruins (Left + Right) + Shattered Top Highway Overpass Arch + Overhead Street Cables
    bm_cables = bmesh.new()
    m_wire = idx_map["Mat_Env_MetalScrap"]
    _add_catenary_cable(bm_cables, (4.80,  3.70, 5.05), ( 5.20, -3.65, 5.05), sag=0.62, segs=6, radius=0.018, mat_idx=m_wire)
    _add_catenary_cable(bm_cables, (7.40,  4.85, 5.25), (12.20,  3.95, 4.90), sag=0.52, segs=6, radius=0.018, mat_idx=m_wire)
    _add_catenary_cable(bm_cables, (7.10, -4.90, 5.25), (12.20, -3.95, 4.90), sag=0.52, segs=6, radius=0.018, mat_idx=m_wire)
    cables_obj, _ = finalize_mesh("Tmp_StreetCables", bm_cables, materials, collection=col)
    apply_box_uvs(cables_obj, tex_scale=0.50)

    ruin_pieces = [
        _build_war_ruin_piece(materials, idx_map, col, "Tmp_Ruin_L", (7.8,  5.4, 0.0), rot_z_deg=-8.0,  height=6.8, variant=1),
        _build_war_ruin_piece(materials, idx_map, col, "Tmp_Ruin_R", (7.4, -5.5, 0.0), rot_z_deg=186.0, height=7.0, variant=2),
        _build_top_overpass_arch(materials, idx_map, col),
        cables_obj,
    ]
    ruins_obj, _ = _merge_objects_into_single_mesh("Env_VisibleRuins", ruin_pieces, materials, col, preserve_smooth=True)

    # Curated storytelling props framing BOTH Left (+Y Blender) & Right (-Y Blender) sidewalks
    prop_specs = (
        # Left flank (+Y Blender / -Z Three.js)
        (build_env_fire_barrel,        "Tmp_FireBarrel_GateN", (-4.55,  2.35, 0.0),  15.0, 1.0),
        (build_env_sandbag_barricade,  "Tmp_Sandbag_L1",       (-2.80,  3.45, 0.0), -12.0, 1.0),
        (_build_military_ammo_stack,   "Tmp_Crate_L1",         (-2.00,  3.85, 0.0),  18.0, 1.0),
        (build_env_wrecked_car,        "Tmp_WreckedCar_L",     (-0.90,  4.10, 0.0), -16.0, 1.0),
        (_build_fire_hydrant,          "Tmp_Hydrant_L",        ( 0.85,  3.05, 0.0),  14.0, 1.0),
        (build_env_rubble_crater,      "Tmp_Crater_L",         ( 1.20,  4.80, 0.0),  25.0, 0.88),
        (build_env_police_cruiser,     "Tmp_PoliceCruiser",    ( 3.20,  4.20, 0.0), 162.0, 1.0),
        (build_env_street_lamp_broken, "Tmp_Lamp_L",           ( 4.80,  3.70, 0.0), 172.0, 1.0),
        (build_env_jersey_barrier,     "Tmp_Barrier_L",        ( 5.50,  3.35, 0.0), -10.0, 1.0),
        (_build_military_ammo_stack,   "Tmp_Crate_L2",         ( 6.50,  3.85, 0.0), -22.0, 1.0),
        (_build_street_clutter_bin,    "Tmp_StreetTrash_L",    ( 7.60,  3.25, 0.0), -28.0, 1.0),
        (build_env_dead_tree,          "Tmp_DeadTree_L",       (10.40,  5.00, 0.0),  40.0, 0.90),
        (build_env_grass_clump_tall,   "Tmp_DeadGrass_L0",     (-2.60,  3.15, 0.0),  35.0, 0.92),
        (build_env_grass_clump_tall,   "Tmp_DeadGrass_L2",     ( 5.90,  3.25, 0.0), 215.0, 0.92),

        # Right flank (-Y Blender / +Z Three.js)
        (build_env_fire_barrel,        "Tmp_FireBarrel_GateS", (-4.55, -2.35, 0.0), -25.0, 1.0),
        (_build_military_ammo_stack,   "Tmp_Crate_R1",         (-3.30, -3.55, 0.0), -14.0, 1.0),
        (_build_street_clutter_bin,    "Tmp_StreetTrash_R",    (-2.05, -3.22, 0.0),  38.0, 1.0),
        (build_env_jersey_barrier,     "Tmp_Barrier_R1",       (-1.60, -3.55, 0.0),  12.0, 1.0),
        (build_env_sandbag_barricade,  "Tmp_Sandbag_R1",       ( 0.40, -3.45, 0.0), 175.0, 1.0),
        (build_env_rubble_crater,      "Tmp_Crater_R",         ( 1.60, -4.80, 0.0), -28.0, 0.90),
        (build_env_wrecked_car,        "Tmp_WreckedCar_R",     ( 3.10, -4.25, 0.0),  24.0, 1.0),
        (build_env_fire_barrel,        "Tmp_FireBarrel_MidR",  ( 2.60, -3.35, 0.0),  35.0, 1.0),
        (_build_fire_hydrant,          "Tmp_Hydrant_R",        ( 4.35, -3.05, 0.0), -18.0, 1.0),
        (build_env_street_lamp_broken, "Tmp_Lamp_R",           ( 5.20, -3.65, 0.0),  -8.0, 1.0),
        (build_env_jersey_barrier,     "Tmp_Barrier_R2",       ( 5.60, -3.45, 0.0), -15.0, 1.0),
        (_build_military_ammo_stack,   "Tmp_Crate_R2",         ( 9.80, -3.85, 0.0),  25.0, 1.0),
        (build_env_dead_tree,          "Tmp_DeadTree_R",       (10.80, -5.00, 0.0), 125.0, 0.90),
        (build_env_grass_clump_tall,   "Tmp_DeadGrass_R0",     (-2.40, -3.15, 0.0),  55.0, 0.92),
        (build_env_grass_clump_tall,   "Tmp_DeadGrass_R2",     ( 6.10, -3.25, 0.0), 275.0, 0.92),
    )
    prop_pieces = []
    for fn, pname, ploc, prz, psc in prop_specs:
        pobj, _ = _place_piece(fn, materials, idx_map, col, pname, loc=ploc, rot_z_deg=prz, scale=psc)
        prop_pieces.append(pobj)
    props_obj, _ = _merge_objects_into_single_mesh("Env_WarProps", prop_pieces, materials, col, preserve_smooth=True)

    placed = [ground_obj, fortress_obj, ruins_obj, props_obj]
    _bake_scene_vertex_ao(placed)
    _prune_unused_materials(placed)

    total_tris = sum(sum(1 for _ in o.data.polygons) for o in placed)
    return placed, total_tris


def render_war_qa_sheet(out_path):
    tmp_dir = os.path.join(PROJECT_DIR, "renders", "_tmp_war_qa")
    os.makedirs(tmp_dir, exist_ok=True)
    clear_scene()
    scene = bpy.context.scene
    configure_renderer(scene)
    materials, idx_map = create_materials(with_env_textures=True, env_vertex_ao=True)
    build_war_battlefield_scene(materials, idx_map)

    _add_dusk_lights(center=(3.0, 0.0, 1.4), scale=3.2, bg_rgb=(0.08, 0.10, 0.14), atmospheric_sky=True)
    _add_bounded_atmosphere_haze(scene)

    for lname, lx, ly in (("FireGateN", -4.55, 2.35), ("FireGateS", -4.55, -2.35), ("FireMidR", 2.60, -3.35)):
        pl_data = bpy.data.lights.new(name=lname, type="POINT")
        pl_data.energy = 380.0
        pl_data.color = (1.0, 0.48, 0.14)
        pl_data.shadow_soft_size = 0.30
        pl = bpy.data.objects.new(name=lname, object_data=pl_data)
        pl.location = (lx, ly, 1.45)
        scene.collection.objects.link(pl)

    cam_data = bpy.data.cameras.new("WarQACam")
    cam_data.type = "PERSP"
    cam_data.lens = 25.0
    cam_data.clip_start = 0.1
    cam_data.clip_end = 220.0
    cam = bpy.data.objects.new("WarQACam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam

    views = [
        ("siege_lane",      (-11.4, -0.45, 16.2), ( 3.4, 0.05, 0.2), 1400, 620),
        ("diagonal_wide",   ( -5.2, -18.5, 10.6), ( 2.2, 0.20, 1.2), 1400, 620),
        ("fortress_detail", ( -9.2,  -3.8,  9.6), (-2.0, 0.20, 1.0), 1400, 620),
    ]
    panels = []
    for tag, loc, tgt, w, h in views:
        aim_camera(cam, loc, tgt)
        p = os.path.join(tmp_dir, f"war_{tag}.png")
        render_image(scene, p, w, h)
        panels.append(load_rgba_np(p))

    gap = 6
    h0, w0, _ = panels[0].shape
    out_arr = np.zeros((h0 * 3 + gap * 2, w0, 4), dtype=np.float32)
    out_arr[:, :, :3] = 0.05
    out_arr[:, :, 3] = 1.0
    out_arr[:h0, :, :] = panels[0]
    out_arr[h0 + gap:h0 * 2 + gap, :, :] = panels[1]
    out_arr[(h0 + gap) * 2:, :, :] = panels[2]
    save_rgba_np(out_arr, out_path)

    for fn in os.listdir(tmp_dir):
        os.remove(os.path.join(tmp_dir, fn))
    os.rmdir(tmp_dir)
    print(f"Saved War Battlefield QA sheet: {out_path}")


def main():
    env_dir = os.path.join(PROJECT_DIR, "output", "environment")
    os.makedirs(env_dir, exist_ok=True)
    os.makedirs(os.path.join(PROJECT_DIR, "renders"), exist_ok=True)

    print("=" * 74)
    print("BUILDING DENSE MATTE SIEGE-LANE FORTRESS BATTLEFIELD (BAKED AO)")
    clear_scene()
    col = make_collection("WarBattlefield")
    materials, idx_map = create_materials(with_env_textures=True, env_vertex_ao=True)
    objs, total_tris = build_war_battlefield_scene(materials, idx_map, collection=col)
    _assert_pure_tris(objs)

    mins, maxs = world_bounds(objs)
    blend_path = os.path.join(env_dir, "battlefield_fortress_war.blend")
    glb_path = os.path.join(env_dir, "battlefield_fortress_war.glb")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    export_glb(glb_path, selected_only=False, export_animations=False)
    info = _inspect_glb(glb_path)
    print(
        f"  WAR BATTLEFIELD : {len(objs)} meshes ({info['mesh_names']}) | {total_tris} tris | "
        f"span {maxs[0]-mins[0]:.1f}x{maxs[1]-mins[1]:.1f}x{maxs[2]-mins[2]:.1f}m | "
        f"mats={info['materials']} | imgs={info['images']} | color0={info['has_color0']} | "
        f"{info['bytes'] / (1024*1024):.2f} MB"
    )
    if len(objs) != 4:
        raise RuntimeError(f"Expected 4 meshes, got {len(objs)}")
    if total_tris > 28000:
        raise RuntimeError(f"Expected <= 28000 tris, got {total_tris}")
    if info["bytes"] >= 4.5 * 1024 * 1024:
        raise RuntimeError(f"Expected GLB < 4.5 MB, got {info['bytes'] / (1024*1024):.2f} MB")
    if info["images"] < 10:
        raise RuntimeError(f"Expected >= 10 PBR images, got {info['images']}")
    if not info["has_color0"]:
        raise RuntimeError("Missing baked COLOR_0 vertex AO attribute in exported GLB")

    render_war_qa_sheet(os.path.join(PROJECT_DIR, "renders", "battlefield_fortress_war_qa.png"))
    print("=" * 74)
    print("WAR BATTLEFIELD BUILD COMPLETE")


if __name__ == "__main__":
    main()
