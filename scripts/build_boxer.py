"""Petinju low-poly untuk game Jotos (repo boxing).

Dirakit dari bagian survivor (kepala, badan, rangka Mixamo, bobot) lalu diganti:
tangan -> sarung tinju, baju -> singlet, celana -> celana pendek tinju, sepatu -> sepatu tinju.

Jalankan:
  blender -b --factory-startup -P scripts/build_boxer.py -- [--out <glb>] [--color red|blue]
Hasil: output/boxer/boxer_<color>.blend + .glb, render QA di renders/boxer_*.png.
"""
import math
import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(SCRIPT_DIR)
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import bmesh
import bpy
from mathutils import Euler, Vector

import rig_mixamo
from build_survivor import clear_scene, export_glb, make_collection, verify_body_weights, world_bounds
from head_sculpt import build_character_head
from mesh_utils import (
    add_box,
    apply_box_uvs,
    bake_character_vertex_ao,
    finalize_mesh,
    loft_rings,
    ring_ellipse,
    ring_yz,
)
from palette import create_materials, rgba
from rig_mixamo import create_mixamo_armature, make_proportions, skin_body_to_armature
from survivors import _build_base_torso_and_arms, _tag

# Warna sudut ring: sarung, singlet, celana. Pinggang, kelim, dan sol putih.
CORNERS = {
    "red": {"glove": "#C42026", "kit": "#B3202A", "kit_dark": "#7E1620"},
    "blue": {"glove": "#1F55C4", "kit": "#1E4FA8", "kit_dark": "#143672"},
}

# Sarung dan pergelangan menempel kaku ke tulang tangan (sarung tidak menekuk).
_base_region_map = rig_mixamo._region_bone_map


def _region_map_with_gloves():
    rigid, soft = _base_region_map()
    rigid = dict(rigid)
    rigid["glove_L"] = "mixamorig:LeftHand"
    rigid["glove_R"] = "mixamorig:RightHand"
    return rigid, soft


rig_mixamo._region_bone_map = _region_map_with_gloves


def _add_material(materials, idx_map, name, hex_color, rough=0.6):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = rgba(hex_color)
    bsdf.inputs["Roughness"].default_value = rough
    mat.diffuse_color = rgba(hex_color)
    idx_map[name] = len(materials)
    materials.append(mat)


def _remove_hands(bm, regions, cuff_x):
    """Buang tangan berjari bawaan survivor; sarung tinju menggantikannya."""
    doomed = [v for v in bm.verts if abs(v.co.x) > cuff_x + 0.004 and v.co.z > 1.0]
    bmesh.ops.delete(bm, geom=doomed, context="VERTS")
    for k in list(regions):
        regions[k] = [v for v in regions[k] if v.is_valid]


def _build_glove(bm, idx_map, regions, P, side, sx):
    """Sarung tinju: badan bulat besar ke arah jari (+X di T-pose), ibu jari menempel di depan,
    manset pendek menutup pergelangan dengan pita putih."""
    s = P["scale"]
    wx = P["wrist"][0]
    cy = P["wrist"][1]
    cz = P["wrist"][2]
    # (jarak dari pergelangan, jari-jari depan-belakang, jari-jari atas-bawah)
    # Sarung tinju asli hampir sebesar kepala: lebar sekitar 0,17 m.
    spec = [
        (-0.090, 0.046, 0.044),  # tepi manset di lengan bawah
        (-0.045, 0.056, 0.053),
        (0.000, 0.066, 0.062),
        (0.050, 0.082, 0.077),  # pangkal kepalan
        (0.110, 0.088, 0.083),  # bagian terlebar
        (0.165, 0.080, 0.075),
        (0.200, 0.058, 0.055),
        (0.218, 0.022, 0.021),  # ujung bulat
    ]
    rings = [ring_yz(sx * (wx + d * s), cy, cz + 0.004 * s, ry * s, rz * s, n=10) for d, ry, rz in spec]
    if sx < 0:
        rings = list(reversed(rings))
    verts = loft_rings(bm, rings, close_caps=(True, True), mat_idx=idx_map["Mat_BoxGlove"])
    # Pita putih manset: satu cincin sedikit lebih besar di atas pergelangan.
    band = [
        ring_yz(sx * (wx - 0.070 * s), cy, cz + 0.004 * s, 0.053 * s, 0.050 * s, n=10),
        ring_yz(sx * (wx - 0.034 * s), cy, cz + 0.004 * s, 0.060 * s, 0.057 * s, n=10),
    ]
    if sx < 0:
        band = list(reversed(band))
    verts += loft_rings(bm, band, close_caps=(True, True), mat_idx=idx_map["Mat_KitWhite"])
    # Ibu jari: menempel di sisi depan kepalan (-Y), mengarah ke ujung sarung.
    verts += add_box(
        bm,
        center=(sx * (wx + 0.080 * s), cy - 0.076 * s, cz - 0.008 * s),
        size=(0.090 * s, 0.040 * s, 0.050 * s),
        rot=(0.0, 0.0, sx * -0.25),
        bevel=0.008 * s,
        taper_top=(0.75, 0.8),
        mat_idx=idx_map["Mat_BoxGlove"],
    )
    _tag(verts, regions, f"glove_{side}")


def build_boxer(color="red"):
    clear_scene()
    materials, idx_map = create_materials(with_human_textures=True)
    c = CORNERS[color]
    _add_material(materials, idx_map, "Mat_BoxGlove", c["glove"], rough=0.35)
    _add_material(materials, idx_map, "Mat_Kit", c["kit"], rough=0.55)
    _add_material(materials, idx_map, "Mat_KitDark", c["kit_dark"], rough=0.6)
    _add_material(materials, idx_map, "Mat_KitWhite", "#ECEBE6", rough=0.6)
    _add_material(materials, idx_map, "Mat_ShoeBlack", "#1C1C1F", rough=0.5)

    col_char = make_collection("Boxer")
    col_rig = make_collection("Boxer_Rig")
    P = make_proportions(height=1.80, female=False, shoulder_scale=1.04)
    s = P["scale"]
    bm = bmesh.new()
    regions = {}

    build_character_head(
        bm, idx_map, regions, P, gender="male",
        skin_mat="Mat_SkinTan", hair_mat="Mat_HairBlack", lip_mat="Mat_LipWarm",
        headgear="short_hair", beard="stubble",
    )
    T = _build_base_torso_and_arms(
        bm, idx_map, regions, P,
        shirt_mat="Mat_Kit", sleeve_mat="Mat_SkinTan", pants_mat="Mat_SkinTan",
        skin_mat="Mat_SkinTan", glove_mat="Mat_SkinTan",
        boot_mat="Mat_ShoeBlack", sole_mat="Mat_KitWhite",
    )
    hx, r_th = T["hx"], T["r_th"]
    kn_z = P["knee"][2]

    # Singlet: lubang lengan lebar dan leher bulat jadi kulit; kelim putih di bawah.
    for f in bm.faces:
        if f.material_index != idx_map["Mat_Kit"]:
            continue
        cen = f.calc_center_median()
        armhole = cen.z > 1.33 * s and abs(cen.x) > 0.118 * s
        neck = cen.z > 1.41 * s and abs(cen.x) < 0.085 * s and cen.y < 0.0
        if armhole or neck:
            f.material_index = idx_map["Mat_SkinTan"]
        elif cen.z < 0.95 * s:
            f.material_index = idx_map["Mat_KitWhite"]

    _remove_hands(bm, regions, P["wrist"][0] - 0.018 * s)
    for side, sx in (("L", 1.0), ("R", -1.0)):
        _build_glove(bm, idx_map, regions, P, side, sx)

    # Celana pendek tinju: panggul berwarna kit, pinggang lebar putih, kaki celana longgar sampai atas lutut.
    for f in bm.faces:
        cen = f.calc_center_median()
        if f.material_index == idx_map["Mat_SkinTan"] and 0.72 * s < cen.z < 0.96 * s and abs(cen.x) < 0.2 * s:
            f.material_index = idx_map["Mat_Kit"]
    waist = [
        ring_ellipse(0.0, 0.004 * s, 0.925 * s, 0.168 * s, 0.112 * s, n=12),
        ring_ellipse(0.0, 0.004 * s, 0.995 * s, 0.166 * s, 0.110 * s, n=12),
    ]
    _tag(loft_rings(bm, waist, close_caps=(True, True), mat_idx=idx_map["Mat_KitWhite"]), regions, "hips_rigid")
    for side, sx in (("L", 1.0), ("R", -1.0)):
        leg = [
            ring_ellipse(sx * hx * 1.02, 0.000, kn_z + 0.110 * s, r_th * 1.22, r_th * 1.18, n=10),
            ring_ellipse(sx * hx * 0.98, 0.002 * s, 0.760 * s, r_th * 1.24, r_th * 1.20, n=10),
            ring_ellipse(sx * hx * 0.90, 0.004 * s, 0.900 * s, r_th * 1.16, r_th * 1.14, n=10),
        ]
        v = loft_rings(bm, leg, close_caps=(True, True), mat_idx=idx_map["Mat_Kit"])
        # Garis samping gelap di sisi luar celana.
        for f in {f for vv in v for f in vv.link_faces}:
            if sx * f.calc_center_median().x > hx + r_th * 0.95:
                f.material_index = idx_map["Mat_KitDark"]
        _tag(v, regions, f"leg_{side}")
        # Sepatu tinju tinggi: batang naik sampai betis bawah.
        _tag(loft_rings(bm, [
            ring_ellipse(sx * hx, 0.016 * s, 0.210 * s, 0.062 * s, 0.072 * s, n=8),
            ring_ellipse(sx * hx, 0.012 * s, 0.300 * s, 0.066 * s, 0.072 * s, n=8),
        ], close_caps=(True, True), mat_idx=idx_map["Mat_ShoeBlack"]), regions, f"leg_{side}")

    bm.verts.ensure_lookup_table()
    bm.verts.index_update()
    region_indices = {k: {v.index for v in vl if v.is_valid} for k, vl in regions.items()}
    name = f"Boxer_{color.capitalize()}"
    body, tris = finalize_mesh(f"{name}_Body", bm, materials, collection=col_char)
    apply_box_uvs(body, tex_scale=2.8)
    bake_character_vertex_ao(body, style="survivor")
    arm, specs = create_mixamo_armature(collection=col_rig, proportions=P)
    arm.name = f"{name}_Armature"
    skin_body_to_armature(body, arm, specs, region_indices)
    verify_body_weights(body)
    return body, tris, arm


def _render(path, cam_loc, target=(0.0, 0.0, 1.0), ortho=1.1, res=(900, 1100)):
    scene = bpy.context.scene
    cam = bpy.data.objects.get("QA_Cam")
    if cam is None:
        cam = bpy.data.objects.new("QA_Cam", bpy.data.cameras.new("QA_Cam"))
        scene.collection.objects.link(cam)
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = ortho
    cam.location = cam_loc
    d = Vector(target) - Vector(cam_loc)
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


def _setup_render():
    scene = bpy.context.scene
    try:
        scene.render.engine = "BLENDER_EEVEE_NEXT"
    except TypeError:
        try:
            scene.render.engine = "BLENDER_EEVEE"
        except TypeError as e:
            print("engine:", e)
    world = bpy.data.worlds.new("QA") if scene.world is None else scene.world
    scene.world = world
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = rgba("#2A2C33")
    bg.inputs[1].default_value = 1.0
    sun = bpy.data.objects.new("QA_Sun", bpy.data.lights.new("QA_Sun", "SUN"))
    sun.data.energy = 3.5
    sun.rotation_euler = Euler((math.radians(50), math.radians(10), math.radians(30)))
    scene.collection.objects.link(sun)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    color = argv[argv.index("--color") + 1] if "--color" in argv else "red"
    out_dir = os.path.join(PROJECT_DIR, "output", "boxer")
    os.makedirs(out_dir, exist_ok=True)
    glb = argv[argv.index("--out") + 1] if "--out" in argv else os.path.join(out_dir, f"boxer_{color}.glb")

    body, tris, arm = build_boxer(color)
    mins, maxs = world_bounds([body])
    print(f"BOXER {color}: {tris} tris, tinggi {maxs[2] - mins[2]:.3f} m, lebar {maxs[0] - mins[0]:.3f} m")

    bpy.ops.object.select_all(action="DESELECT")
    body.select_set(True)
    arm.select_set(True)
    export_glb(glb, selected_only=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out_dir, f"boxer_{color}.blend"))
    print("GLB:", glb)

    if "--no-render" in argv:
        return
    _setup_render()
    rdir = os.path.join(PROJECT_DIR, "renders")
    _render(os.path.join(rdir, f"boxer_{color}_front.png"), (0.0, -6.0, 0.92), (0.0, 0.0, 0.92), ortho=2.05)
    _render(os.path.join(rdir, f"boxer_{color}_side.png"), (6.0, 0.0, 0.92), (0.0, 0.0, 0.92), ortho=2.05)
    _render(os.path.join(rdir, f"boxer_{color}_glove.png"), (0.95, -1.6, 1.55), (0.80, 0.0, 1.40), ortho=0.5, res=(900, 700))
    _render(os.path.join(rdir, f"boxer_{color}_upper.png"), (1.2, -4.0, 1.35), (0.0, 0.0, 1.35), ortho=1.0)


if __name__ == "__main__":
    main()
