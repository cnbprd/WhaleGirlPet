#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build the first 3D chibi "blue fat fish" body for WhaleGirlPet.

Run inside Blender 4.5:
  blender --background --factory-startup --python build/build_chibi.py

The output deliberately stays simple and stylized: one skinned mesh, 28 bones,
flat Principled materials, no textures.  The public engine cook step turns the
VRM into the runtime WGM; this script only owns the Blender-side asset.
"""
from __future__ import annotations

import math
import os
import sys
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(os.environ.get("CHIBI_OUT", str(ROOT / "build" / "qform")))
OUT.mkdir(parents=True, exist_ok=True)
CHIBI_EXPR = os.environ.get("CHIBI_EXPR", "0").strip().lower() in ("1", "true", "yes")
GLB = OUT / "whale_girl_chibi.glb"
PREVIEW = OUT / "chibi_preview.png"


def srgb(hex_color: str):
    h = hex_color.lstrip("#")
    vals = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    out = []
    for c in vals:
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return (*out, 1.0)


def make_mat(name: str, color: str, roughness: float = 0.55):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = srgb(color)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = 0.0
    m.diffuse_color = srgb(color)
    return m


SKIN = SKIN_LIGHT = HAIR = HAIR_DARK = HAIR_LIGHT = None
DRESS = DRESS_LIGHT = WHITE = WHITE_SHADE = None
IRIS = IRIS_DARK = PUPIL = BLUSH = MOUTH = GOLD = SHOE = None


def init_materials():
    global SKIN, SKIN_LIGHT, HAIR, HAIR_DARK, HAIR_LIGHT
    global DRESS, DRESS_LIGHT, WHITE, WHITE_SHADE
    global IRIS, IRIS_DARK, PUPIL, BLUSH, MOUTH, GOLD, SHOE
    SKIN = make_mat("Q_Skin", "#6fb9e8")
    SKIN_LIGHT = make_mat("Q_SkinLight", "#a4dcf6")
    HAIR = make_mat("Q_Hair", "#2d4f9e")
    HAIR_DARK = make_mat("Q_HairDark", "#1e3470")
    HAIR_LIGHT = make_mat("Q_HairLight", "#4b78cf")
    DRESS = make_mat("Q_Dress", "#18264f")
    DRESS_LIGHT = make_mat("Q_DressLight", "#2a3d73")
    WHITE = make_mat("Q_Apron", "#f8f6ee")
    WHITE_SHADE = make_mat("Q_ApronShade", "#deddd4")
    IRIS = make_mat("Q_Iris", "#48c6f2")
    IRIS_DARK = make_mat("Q_IrisDark", "#1a6fa8")
    PUPIL = make_mat("Q_Pupil", "#101b33")
    BLUSH = make_mat("Q_Blush", "#eaa0b7")
    MOUTH = make_mat("Q_Mouth", "#5b2842")
    GOLD = make_mat("Q_Gold", "#f4c95d")
    SHOE = make_mat("Q_Shoe", "#24304f")


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for block in (bpy.data.meshes, bpy.data.armatures, bpy.data.materials):
        for item in list(block):
            if item.users == 0:
                block.remove(item)


def apply_obj(obj):
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    obj.select_set(False)


def set_mat(obj, mat):
    obj.data.materials.clear()
    obj.data.materials.append(mat)


def add_sphere(name, loc, scale, mat, seg=24, rings=12, smooth=True):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=1.0, location=loc)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    apply_obj(obj)
    set_mat(obj, mat)
    if smooth:
        bpy.ops.object.shade_smooth()
    return obj


def add_between(name, p1, p2, r1, r2, mat, vertices=16, smooth=True):
    p1 = Vector(p1)
    p2 = Vector(p2)
    d = p2 - p1
    length = d.length
    if length < 1e-5:
        return None
    bpy.ops.mesh.primitive_cone_add(
        vertices=vertices, radius1=r1, radius2=r2, depth=length,
        location=(p1 + p2) * 0.5,
    )
    obj = bpy.context.object
    obj.name = name
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = d.to_track_quat("Z", "Y")
    apply_obj(obj)
    set_mat(obj, mat)
    if smooth:
        bpy.ops.object.shade_smooth()
    return obj


def add_torus(name, loc, major, minor, mat, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(
        major_radius=major, minor_radius=minor,
        major_segments=24, minor_segments=8,
        location=loc, rotation=rot,
    )
    obj = bpy.context.object
    obj.name = name
    apply_obj(obj)
    set_mat(obj, mat)
    bpy.ops.object.shade_smooth()
    return obj


def add_hair_fringe():
    """Two swept fringe panels with a center part and a wavy hem.

    The v4/v5 row of separate bang spheres read as ribs on a helmet. A single
    curtain per side keeps the silhouette soft and gives the fringe a real
    hairline instead of a hard dome edge.
    """
    objs = []
    for side, sgn in (("L", 1), ("R", -1)):
        cols = 6
        verts = []
        for i in range(cols):
            t = i / (cols - 1.0)
            theta = sgn * (0.055 + t * 1.080)
            xt = 0.238 * math.sin(theta)
            yt = -0.238 * math.cos(theta) - 0.010
            zt = 1.028 - 0.070 * (abs(theta) / 1.135) ** 1.7
            xb = 0.260 * math.sin(theta)
            yb = -0.260 * math.cos(theta) - 0.016
            zb = 0.888 - 0.036 * math.cos(3.0 * theta)
            verts.append((xt, yt, zt))
            verts.append((xb, yb, zb))
        faces = []
        for i in range(cols - 1):
            a = i * 2
            faces.append((a, a + 2, a + 3, a + 1))
        mesh = bpy.data.meshes.new(f"HairFringe{side}Mesh")
        mesh.from_pydata(verts, [], faces)
        mesh.update()
        obj = bpy.data.objects.new(f"HairFringe{side}", mesh)
        bpy.context.collection.objects.link(obj)
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        set_mat(obj, HAIR)
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bm.normal_update()
        bm.faces.ensure_lookup_table()
        if bm.faces and bm.faces[0].normal.y > 0:
            bmesh.ops.reverse_faces(bm, faces=list(bm.faces))
        bm.to_mesh(mesh)
        bm.free()
        mod = obj.modifiers.new("Cloth", "SOLIDIFY")
        mod.thickness = 0.012
        mod.offset = 0.0
        bpy.ops.object.modifier_apply(modifier=mod.name)
        bpy.ops.object.shade_smooth()
        objs.append(obj)
    return objs


def add_fluke():
    """A single flat, two-lobed whale fluke with a center notch."""
    pts = [
        (0.000, 0.000, 0.000),
        (-0.050, 0.000, 0.030),
        (-0.130, 0.000, 0.120),
        (-0.170, 0.000, 0.220),
        (-0.060, 0.000, 0.170),
        (0.000, 0.000, 0.090),
        (0.060, 0.000, 0.170),
        (0.170, 0.000, 0.220),
        (0.130, 0.000, 0.120),
        (0.050, 0.000, 0.030),
    ]
    faces = [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 5),
             (0, 5, 6), (0, 6, 7), (0, 7, 8), (0, 8, 9), (0, 9, 1)]
    mesh = bpy.data.meshes.new("FlukeMesh")
    mesh.from_pydata(pts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new("Fluke", mesh)
    bpy.context.collection.objects.link(obj)
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    set_mat(obj, HAIR_LIGHT)
    sub = obj.modifiers.new("Smooth", "SUBSURF")
    sub.levels = 2
    sub.render_levels = 2
    bpy.ops.object.modifier_apply(modifier=sub.name)
    mod = obj.modifiers.new("Cloth", "SOLIDIFY")
    mod.thickness = 0.022
    mod.offset = 0.0
    bpy.ops.object.modifier_apply(modifier=mod.name)
    obj.location = (0.445, 0.200, 0.455)
    obj.rotation_euler = (0, math.radians(12), math.radians(-12))
    apply_obj(obj)
    bpy.ops.object.shade_smooth()
    return obj


def add_apron_panel():
    """A cloth-like front panel instead of an ellipsoid pasted on the belly.

    The surface follows the chest/belly profile in Z and wraps slightly in X,
    so the white apron reads as one piece from bib to hem.
    """
    rows = [
        (0.655, 0.070, -0.190),
        (0.585, 0.095, -0.218),
        (0.500, 0.135, -0.248),
        (0.415, 0.170, -0.280),
        (0.330, 0.190, -0.284),
        (0.270, 0.196, -0.278),
    ]
    verts = []
    for z, w, base_y in rows:
        for t in (-1.0, -0.5, 0.0, 0.5, 1.0):
            x = t * w
            y = base_y + 0.020 * (abs(t) ** 1.6)
            verts.append((x, y, z))
    faces = []
    for r in range(len(rows) - 1):
        for c in range(4):
            a = r * 5 + c
            faces.append((a, a + 1, a + 6, a + 5))
    mesh = bpy.data.meshes.new("ApronPanelMesh")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new("ApronPanel", mesh)
    bpy.context.collection.objects.link(obj)
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    set_mat(obj, WHITE)
    # normals point toward the camera (-Y); flip once if the grid came out
    # inside-out so the outline/backface path stays predictable.
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bm.normal_update()
    bm.faces.ensure_lookup_table()
    if bm.faces and bm.faces[0].normal.y > 0:
        bmesh.ops.reverse_faces(bm, faces=list(bm.faces))
    bm.to_mesh(mesh)
    bm.free()
    mod = obj.modifiers.new("Cloth", "SOLIDIFY")
    mod.thickness = 0.010
    mod.offset = 0.0
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.ops.object.shade_smooth()
    return obj


def add_hair_cap():
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=18, radius=1.0, location=(0, 0, 0))
    obj = bpy.context.object
    obj.name = "HairCap"
    obj.scale = (0.268, 0.255, 0.272)
    apply_obj(obj)
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    doomed = []
    for f in bm.faces:
        c = f.calc_center_median()
        # Open the face window, and trim the bottom so the neck is not covered.
        if c.y < -0.055 and c.z < 0.155:
            doomed.append(f)
        elif c.z < -0.20:
            doomed.append(f)
    if doomed:
        bmesh.ops.delete(bm, geom=doomed, context="FACES")
    bm.to_mesh(obj.data)
    bm.free()
    obj.location = (0, 0.018, 0.840)
    apply_obj(obj)
    set_mat(obj, HAIR)
    bpy.ops.object.shade_smooth()
    # Give the open shell a visible rim instead of a paper-thin edge.
    mod = obj.modifiers.new("Solidify", "SOLIDIFY")
    mod.thickness = 0.012
    mod.offset = 0.0
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=mod.name)
    return obj


def add_bang(name, loc, scale, rot):
    obj = add_sphere(name, loc, scale, HAIR, seg=16, rings=8)
    obj.rotation_euler = rot
    apply_obj(obj)
    return obj


def build_mesh():
    parts = []

    # --- body -----------------------------------------------------------
    # A rounder belly and a shorter chest than v3: the Q silhouette has to
    # read as "chubby fish" before any accessory is visible.
    parts.append(add_sphere("Belly", (0, 0.0, 0.44), (0.300, 0.260, 0.280), SKIN))
    parts.append(add_sphere("Chest", (0, 0.0, 0.605), (0.215, 0.180, 0.165), SKIN))
    # navy maid dress / skirt
    parts.append(add_between("Skirt", (0, 0, 0.290), (0, 0, 0.455), 0.285, 0.235, DRESS, vertices=28))
    parts.append(add_sphere("SkirtHem", (0, 0, 0.292), (0.285, 0.255, 0.045), DRESS_LIGHT))

    # white apron: one curved panel from bib to hem, plus a scalloped hem and
    # a readable whale embroidery. No full ring of beads: that read as a doily.
    parts.append(add_sphere("ApronBacking", (0, -0.242, 0.355), (0.188, 0.020, 0.142), WHITE, seg=20, rings=10))
    parts.append(add_apron_panel())
    parts.append(add_between("ApronStrapL", (-0.072, -0.195, 0.655), (-0.125, -0.155, 0.730), 0.012, 0.010, WHITE, vertices=8))
    parts.append(add_between("ApronStrapR", (0.072, -0.195, 0.655), (0.125, -0.155, 0.730), 0.012, 0.010, WHITE, vertices=8))
    # scalloped bottom hem: a short row, not a border around the whole panel
    for i in range(9):
        x = -0.176 + (0.352 * i) / 8.0
        parts.append(add_sphere(f"ApronHem{i}", (x, -0.286, 0.266),
                                (0.027, 0.012, 0.018), WHITE_SHADE, seg=12, rings=6))
    # whale embroidery: body + head + tail + tiny eye, on the panel front
    parts.append(add_sphere("ApronMarkBody", (0, -0.300, 0.420), (0.055, 0.004, 0.028), IRIS_DARK, seg=16, rings=8))
    parts.append(add_sphere("ApronMarkHead", (-0.050, -0.300, 0.430), (0.026, 0.004, 0.022), IRIS_DARK, seg=12, rings=6))
    parts.append(add_sphere("ApronMarkTailA", (0.060, -0.300, 0.440), (0.026, 0.004, 0.011), IRIS_DARK, seg=12, rings=6))
    parts.append(add_sphere("ApronMarkTailB", (0.064, -0.300, 0.420), (0.021, 0.004, 0.010), IRIS_DARK, seg=12, rings=6))
    parts.append(add_sphere("ApronMarkEye", (-0.056, -0.305, 0.435), (0.006, 0.002, 0.006), WHITE, seg=8, rings=4))
    # white collar and waistband
    parts.append(add_torus("Collar", (0, 0.0, 0.665), 0.094, 0.012, WHITE, rot=(math.radians(90), 0, 0)))
    parts.append(add_torus("ApronWaist", (0, 0.0, 0.485), 0.252, 0.013, WHITE, rot=(math.radians(90), 0, 0)))

    # --- head -----------------------------------------------------------
    parts.append(add_sphere("Head", (0, 0, 0.840), (0.255, 0.235, 0.250), SKIN, seg=32, rings=16))
    parts.append(add_sphere("Face", (0, -0.200, 0.822), (0.195, 0.035, 0.180), SKIN_LIGHT, seg=24, rings=12))
    parts.append(add_hair_cap())
    # back hair mass: keeps the head from reading as a bare helmet
    parts.append(add_sphere("HairBack", (0, 0.085, 0.790), (0.255, 0.185, 0.285), HAIR_DARK, seg=24, rings=12))
    parts.append(add_sphere("HairBackLow", (0, 0.110, 0.590), (0.220, 0.140, 0.205), HAIR, seg=20, rings=10))

    # soft fringe mass + pointed lower locks: a smooth hairline instead of a
    # visible dome rim, with a shallow center part.
    parts.append(add_sphere("HairFringeMass", (0, -0.205, 1.000), (0.235, 0.075, 0.100), HAIR, seg=32, rings=16))
    parts.append(add_sphere("HairPart", (0, -0.284, 1.010), (0.007, 0.006, 0.080), HAIR_DARK, seg=10, rings=6))
    for i, x in enumerate((-0.160, -0.080, 0.000, 0.080, 0.160)):
        obj = add_sphere(f"HairFringeTip{i}", (x, -0.292, 0.938), (0.072, 0.024, 0.085), HAIR, seg=16, rings=8)
        obj.rotation_euler = (0, -0.22 * (x / 0.160), 0)
        apply_obj(obj)
    # top volume lumps break the perfect dome silhouette
    parts.append(add_sphere("HairTopA", (0, 0.000, 1.075), (0.180, 0.145, 0.060), HAIR_LIGHT, seg=20, rings=10))
    parts.append(add_sphere("HairTopB", (-0.120, 0.015, 1.055), (0.105, 0.100, 0.052), HAIR, seg=16, rings=8))
    parts.append(add_sphere("HairTopC", (0.120, 0.015, 1.055), (0.105, 0.100, 0.052), HAIR, seg=16, rings=8))

    # long side locks, three tapered segments each
    for side, sx in (("L", 1), ("R", -1)):
        parts.append(add_between(f"SideLock{side}1", (sx * 0.210, -0.055, 0.910),
                                 (sx * 0.292, -0.075, 0.700), 0.060, 0.043, HAIR, vertices=12))
        parts.append(add_between(f"SideLock{side}2", (sx * 0.292, -0.075, 0.700),
                                 (sx * 0.315, -0.070, 0.545), 0.043, 0.025, HAIR_DARK, vertices=12))
        parts.append(add_between(f"SideLock{side}3", (sx * 0.315, -0.070, 0.545),
                                 (sx * 0.305, -0.055, 0.430), 0.025, 0.008, HAIR, vertices=10))
        parts.append(add_between(f"Ponytail{side}1", (sx * 0.205, 0.075, 0.890),
                                 (sx * 0.285, 0.125, 0.690), 0.065, 0.048, HAIR_LIGHT, vertices=12))
        parts.append(add_between(f"Ponytail{side}2", (sx * 0.285, 0.125, 0.690),
                                 (sx * 0.310, 0.130, 0.510), 0.048, 0.018, HAIR, vertices=12))

    # fin ears: a pointed outer fin with a pale inner membrane
    for side, sx in (("L", 1), ("R", -1)):
        parts.append(add_between(f"Fin{side}", (sx * 0.220, 0.000, 0.850),
                                 (sx * 0.380, 0.035, 0.915), 0.085, 0.012, HAIR_LIGHT, vertices=14))
        parts.append(add_between(f"FinInner{side}", (sx * 0.235, -0.010, 0.850),
                                 (sx * 0.345, 0.020, 0.895), 0.048, 0.008, SKIN_LIGHT, vertices=12))

    # maid headdress: a white crown band, back frills, and a small blue bow.
    # Deliberately not a torus across the forehead (v3 read as a headband).
    for i, x in enumerate((-0.145, -0.072, 0.000, 0.072, 0.145)):
        z = 1.062 - 0.45 * x * x
        y = -0.286 + 0.045 * (abs(x) / 0.145) ** 1.5
        parts.append(add_sphere(f"HeaddressBand{i}", (x, y, z),
                                (0.052, 0.016, 0.020), WHITE, seg=12, rings=6))
    for i, (x, y, z) in enumerate([(-0.135, 0.135, 0.980), (-0.045, 0.165, 0.995),
                                   (0.045, 0.165, 0.995), (0.135, 0.135, 0.980)]):
        parts.append(add_sphere(f"HeaddressFrill{i}", (x, y, z),
                                (0.045, 0.032, 0.035), WHITE, seg=12, rings=6))
    for side, sx in (("L", 1), ("R", -1)):
        parts.append(add_sphere(f"HeaddressBow{side}", (sx * 0.045, -0.282, 1.088),
                                (0.036, 0.018, 0.024), HAIR_LIGHT, seg=12, rings=6))
    parts.append(add_sphere("HeaddressKnot", (0, -0.282, 1.088), (0.016, 0.016, 0.016), WHITE, seg=10, rings=5))
    # one ahoge for the "fish antenna" silhouette
    parts.append(add_between("Ahoge", (0, -0.060, 1.090), (0.025, -0.100, 1.165), 0.016, 0.003, HAIR, vertices=8))

    # --- face -----------------------------------------------------------
    for side, sx in (("L", 1), ("R", -1)):
        parts.append(add_sphere(f"EyeWhite{side}", (sx * 0.086, -0.224, 0.820), (0.066, 0.018, 0.086), WHITE, seg=20, rings=10))
        parts.append(add_sphere(f"Iris{side}", (sx * 0.086, -0.239, 0.815), (0.042, 0.009, 0.055), IRIS, seg=18, rings=9))
        parts.append(add_sphere(f"IrisRim{side}", (sx * 0.086, -0.243, 0.815), (0.030, 0.006, 0.040), IRIS_DARK, seg=16, rings=8))
        parts.append(add_sphere(f"Pupil{side}", (sx * 0.086, -0.248, 0.813), (0.019, 0.005, 0.028), PUPIL, seg=14, rings=7))
        parts.append(add_sphere(f"Glint{side}", (sx * 0.086 - 0.013, -0.253, 0.838), (0.011, 0.004, 0.013), WHITE, seg=10, rings=5))
        # no separate lash/brow line: at this scale it read as a frown
        parts.append(add_sphere(f"Blush{side}", (sx * 0.150, -0.218, 0.760), (0.043, 0.006, 0.021), BLUSH, seg=12, rings=6))
    parts.append(add_sphere("Mouth", (0, -0.242, 0.720), (0.040, 0.007, 0.016), MOUTH, seg=14, rings=7))
    parts.append(add_sphere("Nose", (0, -0.243, 0.770), (0.010, 0.006, 0.008), SKIN_LIGHT, seg=10, rings=5))

    # --- arms -----------------------------------------------------------
    # Short, thick segments; the elbow gap is hidden by overlapping radii.
    for side, sx in (("L", 1), ("R", -1)):
        parts.append(add_between(f"UpperArm{side}", (sx * 0.205, 0, 0.605), (sx * 0.300, 0, 0.480), 0.078, 0.062, SKIN, vertices=16))
        parts.append(add_between(f"LowerArm{side}", (sx * 0.300, 0, 0.480), (sx * 0.338, -0.005, 0.370), 0.062, 0.052, SKIN, vertices=16))
        parts.append(add_sphere(f"Hand{side}", (sx * 0.345, -0.012, 0.335), (0.070, 0.064, 0.072), SKIN_LIGHT, seg=16, rings=8))
        parts.append(add_sphere(f"Cuff{side}", (sx * 0.338, -0.005, 0.382), (0.060, 0.054, 0.020), WHITE, seg=14, rings=6))

    # --- legs -----------------------------------------------------------
    for side, sx in (("L", 1), ("R", -1)):
        parts.append(add_between(f"UpperLeg{side}", (sx * 0.110, 0, 0.310), (sx * 0.120, 0, 0.180), 0.086, 0.072, SKIN, vertices=16))
        parts.append(add_between(f"LowerLeg{side}", (sx * 0.120, 0, 0.180), (sx * 0.120, 0, 0.065), 0.072, 0.058, SKIN, vertices=16))
        parts.append(add_sphere(f"Sock{side}", (sx * 0.120, -0.005, 0.090), (0.067, 0.062, 0.060), WHITE, seg=14, rings=7))
        parts.append(add_sphere(f"Shoe{side}", (sx * 0.120, -0.040, 0.038), (0.086, 0.115, 0.045), SHOE, seg=18, rings=8))

    # --- tail -----------------------------------------------------------
    # Curves out to the character's left so the fluke is visible from the
    # front instead of hiding directly behind the body.
    tail_pts = [
        ((0.100, 0.190, 0.310), (0.225, 0.255, 0.345), 0.100, 0.082),
        ((0.225, 0.255, 0.345), (0.355, 0.250, 0.395), 0.082, 0.062),
        ((0.355, 0.250, 0.395), (0.455, 0.215, 0.455), 0.062, 0.038),
    ]
    for i, (p1, p2, r1, r2) in enumerate(tail_pts):
        parts.append(add_between(f"Tail{i+1}", p1, p2, r1, r2, HAIR_LIGHT, vertices=16))
    parts.append(add_fluke())

    return parts


BONES = {
    # name: (head, tail, parent)
    "hips": ((0, 0, 0.330), (0, 0, 0.430), None),
    "spine": ((0, 0, 0.430), (0, 0, 0.525), "hips"),
    "chest": ((0, 0, 0.525), (0, 0, 0.615), "spine"),
    "neck": ((0, 0, 0.615), (0, 0, 0.700), "chest"),
    "head": ((0, 0, 0.700), (0, 0, 1.000), "neck"),
    "leftShoulder": ((0.025, 0, 0.590), (0.205, 0, 0.605), "chest"),
    "leftUpperArm": ((0.205, 0, 0.605), (0.300, 0, 0.480), "leftShoulder"),
    "leftLowerArm": ((0.300, 0, 0.480), (0.338, -0.005, 0.370), "leftUpperArm"),
    "leftHand": ((0.338, -0.005, 0.370), (0.345, -0.012, 0.315), "leftLowerArm"),
    "rightShoulder": ((-0.025, 0, 0.590), (-0.205, 0, 0.605), "chest"),
    "rightUpperArm": ((-0.205, 0, 0.605), (-0.300, 0, 0.480), "rightShoulder"),
    "rightLowerArm": ((-0.300, 0, 0.480), (-0.338, -0.005, 0.370), "rightUpperArm"),
    "rightHand": ((-0.338, -0.005, 0.370), (-0.345, -0.012, 0.315), "rightLowerArm"),
    "leftUpperLeg": ((0.110, 0, 0.310), (0.120, 0, 0.180), "hips"),
    "leftLowerLeg": ((0.120, 0, 0.180), (0.120, 0, 0.065), "leftUpperLeg"),
    "leftFoot": ((0.120, 0, 0.065), (0.120, -0.10, 0.038), "leftLowerLeg"),
    "rightUpperLeg": ((-0.110, 0, 0.310), (-0.120, 0, 0.180), "hips"),
    "rightLowerLeg": ((-0.120, 0, 0.180), (-0.120, 0, 0.065), "rightUpperLeg"),
    "rightFoot": ((-0.120, 0, 0.065), (-0.120, -0.10, 0.038), "rightLowerLeg"),
    "tail1": ((0.100, 0.190, 0.310), (0.225, 0.255, 0.345), "hips"),
    "tail2": ((0.225, 0.255, 0.345), (0.355, 0.250, 0.395), "tail1"),
    "tail3": ((0.355, 0.250, 0.395), (0.455, 0.215, 0.455), "tail2"),
    "hair.L1": ((0.210, -0.055, 0.910), (0.292, -0.075, 0.700), "head"),
    "hair.L2": ((0.292, -0.075, 0.700), (0.315, -0.070, 0.545), "hair.L1"),
    "hair.R1": ((-0.210, -0.055, 0.910), (-0.292, -0.075, 0.700), "head"),
    "hair.R2": ((-0.292, -0.075, 0.700), (-0.315, -0.070, 0.545), "hair.R1"),
    "fin.L": ((0.220, 0.000, 0.850), (0.380, 0.035, 0.915), "head"),
    "fin.R": ((-0.220, 0.000, 0.850), (-0.380, 0.035, 0.915), "head"),
}


def build_armature():
    arm_data = bpy.data.armatures.new("ChibiRig")
    arm = bpy.data.objects.new("ChibiRig", arm_data)
    bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    for name, (h, t, parent) in BONES.items():
        eb = arm_data.edit_bones.new(name)
        eb.head = h
        eb.tail = t
        if parent:
            eb.parent = arm_data.edit_bones[parent]
        eb.use_connect = False
    bpy.ops.object.mode_set(mode="OBJECT")
    arm.select_set(False)
    return arm


EXPR_KEYS = (
    "EyeBlinkLeft", "EyeBlinkRight", "EyeSquintLeft", "EyeSquintRight",
    "CheekSquintLeft", "CheekSquintRight",
    "MouthSmileLeft", "MouthSmileRight", "MouthFrownLeft", "MouthFrownRight",
    "MouthClose",
)


def _deform_expression(part_name: str, key_name: str, co) -> None:
    """Apply one ARKit-named shape key to a part's local vertex coordinate."""
    eye_parts = ("Eye", "Iris", "Pupil", "Glint")
    if part_name.startswith(eye_parts):
        side = "Left" if part_name.endswith("L") else "Right"
        if key_name.endswith(side) and (
            key_name.startswith("EyeBlink") or key_name.startswith("EyeSquint")
            or key_name.startswith("CheekSquint")
        ):
            if key_name.startswith("EyeBlink"):
                factor = 0.12
            elif key_name.startswith("EyeSquint"):
                factor = 0.62
            else:
                factor = 0.82
            co.z *= factor
        return

    if part_name != "Mouth":
        return
    if key_name in ("MouthSmileLeft", "MouthSmileRight"):
        sign = 1.0 if key_name.endswith("Left") else -1.0
        if co.x * sign > 0.0:
            co.z += 0.018 * min(abs(co.x) / 0.040, 1.0) ** 1.4
    elif key_name in ("MouthFrownLeft", "MouthFrownRight"):
        sign = 1.0 if key_name.endswith("Left") else -1.0
        if co.x * sign > 0.0:
            co.z -= 0.018 * min(abs(co.x) / 0.040, 1.0) ** 1.4
    elif key_name == "MouthClose":
        co.z *= 0.55


def add_expression_keys(p) -> None:
    """Stamp the same ARKit-named keys on every part so join() can merge them."""
    if p.data.shape_keys:
        return
    p.shape_key_add(name="Basis", from_mix=False)
    baseline = [v.co.copy() for v in p.data.vertices]
    for key_name in EXPR_KEYS:
        key = p.shape_key_add(name=key_name, from_mix=False)
        for i, base in enumerate(baseline):
            co = base.copy()
            _deform_expression(p.name, key_name, co)
            key.data[i].co = co


def bind(parts, arm):
    mapping = {
        "Belly": "spine", "Chest": "chest", "Skirt": "hips", "SkirtHem": "hips",
        "Apron": "hips", "ApronBib": "chest", "ApronMarkBody": "hips",
        "ApronMarkHead": "hips", "ApronMarkTailA": "hips", "ApronMarkTailB": "hips",
        "ApronMarkEye": "hips", "ApronStrapL": "chest", "ApronStrapR": "chest",
        "Collar": "chest", "ApronWaist": "hips",
        "Head": "head", "Face": "head", "HairCap": "head", "HairBack": "head",
        "HairBackLow": "head", "Ahoge": "head",
        "Mouth": "head", "Nose": "head",
    }
    for p in parts:
        n = p.name
        body = None
        if n.startswith("Bang") or n.startswith("Headdress") or n.startswith("Lash") or n.startswith("HairFringe") or n.startswith("HairPart") or n.startswith("HairTop"):
            body = "head"
        elif n.startswith("SideLock"):
            side = n[8]
            idx = "2" if n.endswith("2") or n.endswith("3") else "1"
            body = f"hair.{side}{idx}"
        elif n.startswith("Ponytail"):
            side = n[8]
            idx = "2" if n.endswith("2") else "1"
            body = f"hair.{side}{idx}"
        elif n.startswith("FinInner") or n.startswith("Fin"):
            body = "fin." + n[-1]
        elif n.startswith("Eye") or n.startswith("Iris") or n.startswith("Pupil") or n.startswith("Glint") or n.startswith("Brow") or n.startswith("Blush"):
            body = "head"
        elif n.startswith("UpperArm"):
            body = "leftUpperArm" if n.endswith("L") else "rightUpperArm"
        elif n.startswith("LowerArm") or n.startswith("Cuff"):
            body = "leftLowerArm" if n.endswith("L") else "rightLowerArm"
        elif n.startswith("Hand"):
            body = "leftHand" if n.endswith("L") else "rightHand"
        elif n.startswith("UpperLeg"):
            body = "leftUpperLeg" if n.endswith("L") else "rightUpperLeg"
        elif n.startswith("LowerLeg") or n.startswith("Sock"):
            body = "leftLowerLeg" if n.endswith("L") else "rightLowerLeg"
        elif n.startswith("Shoe"):
            body = "leftFoot" if n.endswith("L") else "rightFoot"
        elif n.startswith("Tail1"):
            body = "tail1"
        elif n.startswith("Tail2"):
            body = "tail2"
        elif n.startswith("Tail3") or n.startswith("Fluke"):
            body = "tail3"
        if body is None:
            body = mapping.get(n, "hips")
        vg = p.vertex_groups.new(name=body)
        vg.add(list(range(len(p.data.vertices))), 1.0, "REPLACE")
        # white vertex colour keeps the engine's vColor path neutral
        if not p.data.color_attributes:
            ca = p.data.color_attributes.new(name="Col", type="BYTE_COLOR", domain="CORNER")
            for item in ca.data:
                item.color = (1.0, 1.0, 1.0, 1.0)
        if CHIBI_EXPR:
            add_expression_keys(p)

    # join every part into one skinned mesh
    meshes = [p for p in parts if p and p.type == "MESH"]
    bpy.ops.object.select_all(action="DESELECT")
    for p in meshes:
        p.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.join()
    body = bpy.context.object
    body.name = "ChibiBody"
    mod = body.modifiers.new("Armature", "ARMATURE")
    mod.object = arm
    body.parent = arm
    return body


def setup_preview():
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.render.resolution_x = 600
    scene.render.resolution_y = 800
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = str(PREVIEW)

    cam_data = bpy.data.cameras.new("QCam")
    cam = bpy.data.objects.new("QCam", cam_data)
    bpy.context.collection.objects.link(cam)
    cam.location = (0, -3.0, 0.56)
    cam.rotation_euler = (math.radians(88), 0, 0)
    cam_data.lens = 55
    scene.camera = cam

    def area(name, loc, energy, size, color):
        d = bpy.data.lights.new(name, "AREA")
        d.energy = energy
        d.shape = "DISK"
        d.size = size
        d.color = color
        o = bpy.data.objects.new(name, d)
        bpy.context.collection.objects.link(o)
        o.location = loc
        direction = Vector((0, 0, 0.55)) - o.location
        o.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        return o

    area("Key", (-2.0, -2.5, 2.6), 420, 2.0, (1.0, 0.96, 0.90))
    area("Fill", (2.2, -2.0, 1.4), 220, 2.2, (0.78, 0.88, 1.0))
    area("Rim", (0.8, 2.2, 2.4), 320, 1.8, (0.70, 0.85, 1.0))
    world = bpy.data.worlds.new("QWorld")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.35
    scene.world = world


def main():
    clear_scene()
    init_materials()
    parts = build_mesh()
    arm = build_armature()
    body = bind(parts, arm)
    setup_preview()
    bpy.ops.object.select_all(action="DESELECT")
    arm.select_set(True)
    body.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.export_scene.gltf(
        filepath=str(GLB),
        export_format="GLB",
        use_selection=True,
        export_animations=False,
        export_skins=True,
        export_morph=CHIBI_EXPR,
        export_apply=False,
        export_vertex_color="ACTIVE",
        export_all_vertex_colors=True,
        export_yup=True,
    )
    print("EXPORTED", GLB)
    bpy.ops.render.render(write_still=True)
    print("PREVIEW", PREVIEW)


if __name__ == "__main__":
    main()
