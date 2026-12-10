#!/usr/bin/env python3
"""Build a stylised adult head blockout with the 52 ARKit target names.

Run inside Blender 4.5:
  blender --background --factory-startup --python 3d/tools/build_stylized_head.py

This is a dedicated-rebuild head pass, not the final art. It exists to put a
real 52-target mesh on the engine path before sculpting/painting is finished.
The mesh is one object with disconnected face parts so every target can move
brows, lids, eyes, lips and jaw without a second rig.
"""
from __future__ import annotations

import math
import os
from pathlib import Path

import bmesh
import bpy
from mathutils import Euler, Vector

ROOT = Path(r"F:\WhaleGirlPet")
OUT = ROOT / "build" / "route_b_rebuild"
OUT.mkdir(parents=True, exist_ok=True)
MODEL_SCALE = 0.70
MODEL_Z_SQUASH = 0.19
SHIP_Y = 1.45  # head centre height on the final 1.68 m character
TARGETS = [
    "BrowDownLeft", "BrowDownRight", "BrowInnerUp", "BrowOuterUpLeft",
    "BrowOuterUpRight", "CheekPuff", "CheekSquintLeft", "CheekSquintRight",
    "EyeBlinkLeft", "EyeBlinkRight", "EyeLookDownLeft", "EyeLookDownRight",
    "EyeLookInLeft", "EyeLookInRight", "EyeLookOutLeft", "EyeLookOutRight",
    "EyeLookUpLeft", "EyeLookUpRight", "EyeSquintLeft", "EyeSquintRight",
    "EyeWideLeft", "EyeWideRight", "JawForward", "JawLeft", "JawRight",
    "JawOpen", "MouthClose", "MouthFunnel", "MouthPucker", "MouthLeft",
    "MouthRight", "MouthSmileLeft", "MouthSmileRight", "MouthFrownLeft",
    "MouthFrownRight", "MouthDimpleLeft", "MouthDimpleRight",
    "MouthStretchLeft", "MouthStretchRight", "MouthRollLower",
    "MouthRollUpper", "MouthShrugLower", "MouthShrugUpper",
    "MouthPressLeft", "MouthPressRight", "MouthLowerDownLeft",
    "MouthLowerDownRight", "MouthUpperUpLeft", "MouthUpperUpRight",
    "NoseSneerLeft", "NoseSneerRight", "TongueOut",
]


def reset() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def mat(name: str, rgba: tuple[float, float, float, float], rough: float = 0.55,
        metallic: float = 0.0, emission: float = 0.0) -> bpy.types.Material:
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metallic
    if emission > 0:
        bsdf.inputs["Emission Color"].default_value = rgba
        bsdf.inputs["Emission Strength"].default_value = emission
    return m


def mesh_obj(name: str, verts, faces, material):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    # Make the shell consistently outward-facing before materials/render.
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(material)
    return ob


def uv_sphere(name: str, center, scale, material, u=20, v=12):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=1.0)
    bmesh.ops.scale(bm, vec=Vector(scale), verts=bm.verts)
    bmesh.ops.translate(bm, vec=Vector(center), verts=bm.verts)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(material)
    return ob


def ribbon(name: str, pts, width, material, thickness=0.002):
    """Create a flat strip along pts then give it a small solid thickness.

    `width` may be a single number or one width per point, which lets the
    fringe and side locks taper to a point instead of ending as flat cards.
    """
    widths = list(width) if isinstance(width, (list, tuple)) else [width] * len(pts)
    verts = []
    for i, p in enumerate(pts):
        p = Vector(p)
        if i == 0:
            tangent = Vector(pts[1]) - p
        elif i == len(pts) - 1:
            tangent = p - Vector(pts[-2])
        else:
            tangent = Vector(pts[i + 1]) - Vector(pts[i - 1])
        tangent.normalize()
        # Ribbons lie mostly on the X/Z face plane; width goes along X.
        side = Vector((1.0, 0.0, 0.0))
        side = (side - tangent * side.dot(tangent))
        if side.length < 1e-5:
            side = Vector((0.0, 1.0, 0.0))
        side.normalize()
        verts.append(tuple(p - side * (widths[i] * 0.5)))
        verts.append(tuple(p + side * (widths[i] * 0.5)))
    faces = []
    for i in range(len(pts) - 1):
        a = i * 2
        faces.append((a, a + 1, a + 3, a + 2))
    ob = mesh_obj(name, verts, faces, material)
    sol = ob.modifiers.new("thick", "SOLIDIFY")
    sol.thickness = thickness
    sol.offset = 0.0
    return ob


def almond(name, center, width, height, material, n=18, y_bulge=0.003):
    """A flat almond-shaped eye card in the X/Z plane, front = -Y."""
    cx, cy, cz = center
    verts = []
    for i in range(n + 1):
        t = i / float(n)
        x = cx - width + 2.0 * width * t
        z = cz + height * math.sin(math.pi * t)
        y = cy - y_bulge * math.sin(math.pi * t)
        verts.append((x, y, z))
    for i in range(n + 1):
        t = i / float(n)
        x = cx + width - 2.0 * width * t
        z = cz - height * math.sin(math.pi * t)
        y = cy - y_bulge * math.sin(math.pi * t)
        verts.append((x, y, z))
    # Fan the perimeter from a centre vertex. The old ring-strip topology
    # connected the end of the upper arc back to the start of the lower arc
    # and produced degenerate bow-tie faces.
    center = len(verts)
    verts.append((cx, cy - y_bulge * 0.35, cz))
    perimeter = list(range(n + 1)) + list(range(2 * n + 1, n, -1))
    faces = []
    for i in range(len(perimeter)):
        a = perimeter[i]
        b = perimeter[(i + 1) % len(perimeter)]
        faces.append((center, a, b))
    ob = mesh_obj(name, verts, faces, material)
    sol = ob.modifiers.new("thick", "SOLIDIFY")
    sol.thickness = 0.0015
    sol.offset = 0.0
    print("almond apply", flush=True)
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.modifier_apply(modifier="thick")
    print("almond applied", flush=True)
    return ob


def disc(name, center, radius, material, n=16, squash=1.0):
    """A small disc in the X/Z plane facing -Y."""
    cx, cy, cz = center
    verts = [(cx, cy, cz)]
    for i in range(n):
        a = 2.0 * math.pi * i / n
        verts.append((cx + radius * math.cos(a), cy, cz + radius * squash * math.sin(a)))
    faces = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    return mesh_obj(name, verts, faces, material)


def tube(name, pts, rx, ry, material, segments=8, caps=True):
    """Tapered elliptical tube along a polyline; reads as a 3D hair lock."""
    rxs = list(rx) if isinstance(rx, (list, tuple)) else [rx] * len(pts)
    rys = list(ry) if isinstance(ry, (list, tuple)) else [ry] * len(pts)
    verts = []
    for i, p in enumerate(pts):
        p = Vector(p)
        if i == 0:
            tangent = Vector(pts[1]) - p
        elif i == len(pts) - 1:
            tangent = p - Vector(pts[-2])
        else:
            tangent = Vector(pts[i + 1]) - Vector(pts[i - 1])
        tangent.normalize()
        side = Vector((1.0, 0.0, 0.0))
        side = side - tangent * side.dot(tangent)
        if side.length < 1e-5:
            side = Vector((0.0, 1.0, 0.0))
        side.normalize()
        other = tangent.cross(side)
        other.normalize()
        for k in range(segments):
            a = 2.0 * math.pi * k / segments
            verts.append(tuple(p + side * (rxs[i] * math.cos(a)) +
                               other * (rys[i] * math.sin(a)))
        )
    faces = []
    for i in range(len(pts) - 1):
        for k in range(segments):
            a = i * segments + k
            b = i * segments + (k + 1) % segments
            c = (i + 1) * segments + (k + 1) % segments
            d = (i + 1) * segments + k
            faces.append((a, b, c, d))
    if caps:
        faces.append(tuple(range(segments - 1, -1, -1)))
        base = (len(pts) - 1) * segments
        faces.append(tuple(base + k for k in range(segments)))
    return mesh_obj(name, verts, faces, material)


def lid_cover(name, center, width, height, material, upper=True):
    """Skin-toned eyelid hood laid over the top (or bottom) of the eye card."""
    cx, cy, cz = center
    y = cy - 0.001
    n = 14
    verts = []
    arc = []
    for i in range(n + 1):
        t = i / float(n)
        x = cx - width + 2.0 * width * t
        z = cz + height * math.sin(math.pi * t) * (1.0 if upper else -1.0)
        arc.append((x, z))
        verts.append((x, y, z))
    inner_z = cz + (0.016 if upper else -0.020)
    for i in range(n + 1):
        x = cx - width + 2.0 * width * (i / float(n))
        verts.append((x, y, inner_z + (0.002 * math.sin(math.pi * i / n))))
    faces = []
    for i in range(n):
        a = i
        b = (i + 1) % (n + 1)
        faces.append((a, b, n + 2 + i, n + 1 + i))
    ob = mesh_obj(name, verts, faces, material)
    return ob


def join_head(parts, head):
    bpy.ops.object.select_all(action="DESELECT")
    for ob in parts:
        ob.select_set(True)
    head.select_set(True)
    bpy.context.view_layer.objects.active = head
    bpy.ops.object.join()


def assign_group(ob, name, indices):
    vg = ob.vertex_groups.new(name=name)
    vg.add(list(indices), 1.0, "REPLACE")


def build_head():
    skin = mat("Skin", (0.80, 0.68, 0.66, 1), 0.5)
    lips = mat("Lips", (0.52, 0.22, 0.25, 1), 0.38)
    mouth = mat("MouthInner", (0.15, 0.03, 0.06, 1), 0.6)
    tongue = mat("Tongue", (0.72, 0.32, 0.34, 1), 0.45)
    brow = mat("Brow", (0.035, 0.05, 0.11, 1), 0.35)
    eye_white = mat("EyeWhite", (0.88, 0.92, 0.94, 1), 0.25)
    iris = mat("Iris", (0.04, 0.42, 0.46, 1), 0.22, emission=0.15)
    pupil = mat("Pupil", (0.008, 0.015, 0.025, 1), 0.3)
    shine = mat("EyeShine", (1, 1, 1, 1), 0.1, emission=1.2)
    mark = mat("BeautyMark", (0.16, 0.07, 0.08, 1), 0.4)

    # ---- head + neck rings, front = -Y ----
    segments = 56
    zs = [1.000, 0.995, 0.980, 0.955, 0.920, 0.870, 0.800, 0.720,
          0.620, 0.500, 0.360, 0.220, 0.080, -0.060, -0.180, -0.300,
          -0.400, -0.480, -0.540, -0.580, -0.600]
    verts = []
    for z in zs:
        u = max(0.0, min(1.0, (1.0 - z) / 1.6))
        r = math.sqrt(max(0.0, 1.0 - (2.0 * u - 1.0) ** 2))
        if u > 0.68:
            r *= 1.0 - 0.38 * ((u - 0.68) / 0.32) ** 1.4
        rx = 0.108 * r
        ry_front = 0.100 * r
        ry_back = 0.118 * r
        # chin pushes forward and narrows near the bottom
        if z < -0.20:
            q = min(1.0, (-z - 0.20) / 0.38)
            ry_front += 0.006 * q
            rx *= 1.0 - 0.28 * q
        for s in range(segments):
            a = 2.0 * math.pi * s / segments
            x = rx * math.cos(a)
            ys = math.sin(a)
            y = (ry_front if ys < 0 else ry_back) * ys
            # flatten the very front of the face slightly
            if ys < 0:
                y -= 0.004 * max(0.0, -ys) * (1.0 - abs(z))
            verts.append((x, y, z))
    faces = []
    for r in range(len(zs) - 1):
        for s in range(segments):
            a = r * segments + s
            b = r * segments + (s + 1) % segments
            c = (r + 1) * segments + (s + 1) % segments
            d = (r + 1) * segments + s
            faces.append((a, b, c, d))
    # top cap
    top = len(verts)
    verts.append((0, 0, 1.01))
    for s in range(segments):
        faces.append((top, s, (s + 1) % segments))
    # neck rings
    neck_start = len(verts)
    neck_zs = [-0.58 - i * (0.45 / 7.0) for i in range(8)]
    for z in neck_zs:
        q = (-z - 0.58) / 0.45
        rx = 0.060 - 0.008 * q
        ry = 0.052 - 0.006 * q
        for s in range(24):
            a = 2.0 * math.pi * s / 24
            verts.append((rx * math.cos(a), ry * math.sin(a) - 0.004, z))
    for r in range(len(neck_zs) - 1):
        for s in range(24):
            a = neck_start + r * 24 + s
            b = neck_start + r * 24 + (s + 1) % 24
            c = neck_start + (r + 1) * 24 + (s + 1) % 24
            d = neck_start + (r + 1) * 24 + s
            faces.append((a, b, c, d))
    # connect head bottom to neck top
    bottom = (len(zs) - 1) * segments
    for s in range(24):
        a = bottom + s
        b = bottom + (s + 1) % 24
        c = neck_start + (s + 1) % 24
        d = neck_start + s
        faces.append((a, b, c, d))
    # neck bottom cap
    bottom_ring = neck_start + 7 * 24
    center = len(verts)
    verts.append((0, -0.004, neck_zs[-1]))
    for s in range(24):
        faces.append((center, bottom_ring + (s + 1) % 24, bottom_ring + s))

    head = mesh_obj("Head", verts, faces, skin)

    print("head built", flush=True)
    parts = [head]
    # Component vertex groups are assigned before join so lids/brows/eyes never
    # get confused with the head surface by a loose bounding-box test.
    for side, sx in (("L", -1.0), ("R", 1.0)):
        eye = almond(f"EyeWhite{side}", (sx * 0.046, -0.1025, 0.178),
                     0.022, 0.038, eye_white, 18, 0.003)
        assign_group(eye, f"eye_{side.lower()}", range(len(eye.data.vertices)))
        parts.append(eye)

    for side, sx in (("L", -1.0), ("R", 1.0)):
        iris_ob = disc(f"Iris{side}", (sx * 0.046, -0.1060, 0.178),
                       0.0100, iris, 18, 1.20)
        pupil_ob = disc(f"Pupil{side}", (sx * 0.046, -0.1063, 0.178),
                        0.0040, pupil, 14, 1.45)
        shine_ob = disc(f"Shine{side}", (sx * 0.041, -0.1066, 0.190),
                        0.0024, shine, 10, 1.0)
        for ob in (iris_ob, pupil_ob, shine_ob):
            assign_group(ob, f"eye_{side.lower()}", range(len(ob.data.vertices)))
            parts.append(ob)

    print("eye cards", flush=True)
    # ---- eyelids: a skin hood over the top half of the eye card, plus a dark
    # lash line and a thin lower lid. Blink moves the hood down over the eye.
    for side, sx in (("L", -1.0), ("R", 1.0)):
        up = lid_cover(f"LidUpper{side}", (sx * 0.046, -0.1074, 0.178),
                       0.022, 0.038, skin, True)
        lo = lid_cover(f"LidLower{side}", (sx * 0.046, -0.1068, 0.178),
                       0.022, 0.038, skin, False)
        pts = []
        for i in range(11):
            t = i / 10.0
            x = sx * (0.046 - 0.022 + 0.044 * t)
            pts.append((x, -0.1080, 0.178 + 0.038 * math.sin(math.pi * t)))
        lash = ribbon(f"Lash{side}", pts, 0.0026, brow, 0.0015)
        assign_group(up, f"lid_upper_{side.lower()}", range(len(up.data.vertices)))
        assign_group(lo, f"lid_lower_{side.lower()}", range(len(lo.data.vertices)))
        assign_group(lash, f"lid_upper_{side.lower()}", range(len(lash.data.vertices)))
        parts.extend([up, lo, lash])

    print("lids", flush=True)
    # ---- brows ----
    for side, sx in (("L", -1.0), ("R", 1.0)):
        pts = []
        for i in range(9):
            t = i / 8.0
            x = sx * (0.018 + t * 0.075)
            z = 0.238 + 0.010 * t + 0.004 * math.sin(math.pi * t)
            pts.append((x, -0.1045, z))
        b = ribbon(f"Brow{side}", pts, [0.0055, 0.0065, 0.0070, 0.0060, 0.0045,
                                       0.0035, 0.0028, 0.0022, 0.0018], brow, 0.0015)
        assign_group(b, f"brow_{side.lower()}", range(len(b.data.vertices)))
        parts.append(b)

    print("brows", flush=True)
    # ---- mouth: two lip strips + inner patch + tongue ----
    mx = (-0.034, -0.022, -0.008, 0.0, 0.008, 0.022, 0.034)
    upper_pts = [(x, -0.092, -0.232 + 0.005 * math.cos(x / 0.034 * math.pi * 0.5)) for x in mx]
    lower_pts = [(x, -0.092, -0.241 - 0.003 * math.cos(x / 0.034 * math.pi * 0.5)) for x in mx]
    upper = ribbon("LipUpper", upper_pts, 0.014, lips, 0.0025)
    lower = ribbon("LipLower", lower_pts, 0.017, lips, 0.0025)
    assign_group(upper, "mouth_upper", range(len(upper.data.vertices)))
    assign_group(lower, "mouth_lower", range(len(lower.data.vertices)))
    parts.extend([upper, lower])

    # inner mouth patch, slightly behind lips
    patch = []
    for i in range(7):
        t = i / 6.0
        x = -0.030 + 0.060 * t
        patch.append((x, -0.0865, -0.236))
    patch2 = []
    for i in range(7):
        t = i / 6.0
        x = -0.030 + 0.060 * t
        patch2.append((x, -0.0865, -0.222))
    pverts = patch + patch2
    pfaces = [(i, i + 1, i + 8, i + 7) for i in range(6)]
    inner = mesh_obj("MouthInnerPatch", pverts, pfaces, mouth)
    assign_group(inner, "mouth_inner", range(len(inner.data.vertices)))
    parts.append(inner)

    tongue_ob = uv_sphere("Tongue", (0, -0.0865, -0.230), (0.016, 0.003, 0.008), tongue, 12, 8)
    assign_group(tongue_ob, "tongue", range(len(tongue_ob.data.vertices)))
    parts.append(tongue_ob)

    print("mouth", flush=True)
    # ---- nose: a narrow bridge tube plus a rounded tip ----
    nose_bridge = tube("NoseBridge",
                       [(0, -0.097, 0.150), (0, -0.104, 0.085),
                        (0, -0.113, 0.020), (0, -0.110, -0.012)],
                       [0.011, 0.012, 0.015, 0.010],
                       [0.008, 0.010, 0.013, 0.008], skin, 10)
    assign_group(nose_bridge, "nose", range(len(nose_bridge.data.vertices)))
    parts.append(nose_bridge)
    nose_tip = uv_sphere("NoseTip", (0, -0.116, 0.004), (0.017, 0.012, 0.010), skin, 16, 10)
    assign_group(nose_tip, "nose", range(len(nose_tip.data.vertices)))
    parts.append(nose_tip)

    # ---- beauty mark under one eye ----
    mark_ob = uv_sphere("BeautyMark", (-0.044, -0.1035, 0.143),
                        (0.0032, 0.0014, 0.0032), mark, 10, 6)
    parts.append(mark_ob)

    print("join", flush=True)
    join_head(parts, head)

    # Surface-only groups for jaw/cheek/nose/neck. Brows, lids, eyes and lips
    # already carry their component groups from before the join.
    def idx(pred):
        return [v.index for v in head.data.vertices if pred(v.co)]

    assign_group(head, "cheek_l", idx(lambda c: c.x < -0.055 and -0.16 < c.z < 0.10 and c.y < -0.04))
    assign_group(head, "cheek_r", idx(lambda c: c.x > 0.055 and -0.16 < c.z < 0.10 and c.y < -0.04))
    assign_group(head, "jaw", idx(lambda c: c.z < -0.20 and c.y < 0.0))
    assign_group(head, "head", [v.index for v in head.data.vertices])
    assign_group(head, "neck", idx(lambda c: c.z < -0.54))

    return head, skin, lips, mouth, tongue, brow, eye_white, iris, pupil, shine, mark


def add_shape_keys(head):
    # Basis first.
    head.shape_key_add(name="Basis", from_mix=False)

    def vg(name):
        try:
            return head.vertex_groups[name]
        except KeyError:
            return None

    def members(group):
        g = vg(group)
        if not g:
            return set()
        out = set()
        for v in head.data.vertices:
            for ge in v.groups:
                if ge.group == g.index and ge.weight > 0.01:
                    out.add(v.index)
        return out

    groups = {n: members(n) for n in (
        "brow_l", "brow_r", "lid_upper_l", "lid_upper_r", "lid_lower_l",
        "lid_lower_r", "eye_l", "eye_r", "mouth_lower", "mouth_upper",
        "mouth_inner", "tongue", "cheek_l", "cheek_r", "nose", "jaw", "neck")}

    def add(name, fn):
        key = head.shape_key_add(name=name, from_mix=False)
        key.value = 0.0
        for vi in range(len(head.data.vertices)):
            co = head.data.vertices[vi].co.copy()
            delta = fn(vi, co)
            if delta is not None:
                key.data[vi].co = co + Vector(delta)

    def brow(side, dz=0.0, dy=0.0, dx=0.0):
        g = groups[f"brow_{side}"]
        return lambda vi, co: (dx, dy, dz) if vi in g else None

    def lid(side, upper=True, dz=0.0, dy=0.0):
        g = groups[f"lid_upper_{side}" if upper else f"lid_lower_{side}"]
        return lambda vi, co: (0, dy, dz) if vi in g else None

    def eye_move(side, dx=0.0, dz=0.0):
        g = groups[f"eye_{side}"]
        return lambda vi, co: (dx, 0, dz) if vi in g else None

    def mouth(side=None, dz=0.0, dx=0.0, dy=0.0, lower=False, upper=False):
        gl = groups["mouth_lower"]
        gu = groups["mouth_upper"]
        target = set()
        if lower:
            target |= gl
        if upper:
            target |= gu
        if side == "l":
            target = {i for i in target if head.data.vertices[i].co.x < 0}
        if side == "r":
            target = {i for i in target if head.data.vertices[i].co.x > 0}
        return lambda vi, co: (dx, dy, dz) if vi in target else None

    def jaw(dz=0.0, dx=0.0, dy=0.0):
        g = groups["jaw"]
        return lambda vi, co: (dx, dy, dz) if vi in g else None

    # Brows
    add("BrowDownLeft", brow("l", dz=-0.008, dy=0.003))
    add("BrowDownRight", brow("r", dz=-0.008, dy=0.003))
    add("BrowInnerUp", lambda vi, co: ((0.0, -0.002, 0.010) if vi in groups["brow_l"] or vi in groups["brow_r"] else None))
    add("BrowOuterUpLeft", brow("l", dz=0.008))
    add("BrowOuterUpRight", brow("r", dz=0.008))

    # Cheeks
    add("CheekPuff", lambda vi, co: ((0.010 if co.x < 0 else -0.010), -0.006, 0.0)
         if vi in groups["cheek_l"] or vi in groups["cheek_r"] else None)
    add("CheekSquintLeft", lambda vi, co: (0.0, 0.0, 0.008) if vi in groups["cheek_l"] else None)
    add("CheekSquintRight", lambda vi, co: (0.0, 0.0, 0.008) if vi in groups["cheek_r"] else None)

    # Eyes
    add("EyeBlinkLeft", lid("l", True, dz=-0.052, dy=0.006))
    add("EyeBlinkRight", lid("r", True, dz=-0.052, dy=0.006))
    add("EyeLookDownLeft", eye_move("l", dz=-0.010))
    add("EyeLookDownRight", eye_move("r", dz=-0.010))
    add("EyeLookInLeft", eye_move("l", dx=0.009))
    add("EyeLookInRight", eye_move("r", dx=-0.009))
    add("EyeLookOutLeft", eye_move("l", dx=-0.009))
    add("EyeLookOutRight", eye_move("r", dx=0.009))
    add("EyeLookUpLeft", eye_move("l", dz=0.010))
    add("EyeLookUpRight", eye_move("r", dz=0.010))
    add("EyeSquintLeft", lid("l", True, dz=-0.010, dy=0.004))
    add("EyeSquintRight", lid("r", True, dz=-0.010, dy=0.004))
    add("EyeWideLeft", lid("l", True, dz=0.010))
    add("EyeWideRight", lid("r", True, dz=0.010))

    # Jaw
    add("JawForward", jaw(dy=-0.010))
    add("JawLeft", jaw(dx=-0.012))
    add("JawRight", jaw(dx=0.012))
    add("JawOpen", jaw(dz=-0.030, dy=0.004))

    # Mouth
    add("MouthClose", mouth(dz=0.004, lower=True, upper=True))
    add("MouthFunnel", lambda vi, co: ((0.0, -0.006, 0.0) if vi in groups["mouth_upper"] or vi in groups["mouth_lower"] else None))
    add("MouthPucker", lambda vi, co: ((-0.006 if co.x < 0 else 0.006), -0.004, 0.0)
         if vi in groups["mouth_upper"] or vi in groups["mouth_lower"] else None)
    add("MouthLeft", mouth(dx=-0.012, lower=True, upper=True))
    add("MouthRight", mouth(dx=0.012, lower=True, upper=True))
    add("MouthSmileLeft", mouth("l", dz=0.010, dx=-0.003, lower=True, upper=True))
    add("MouthSmileRight", mouth("r", dz=0.010, dx=0.003, lower=True, upper=True))
    add("MouthFrownLeft", mouth("l", dz=-0.010, lower=True, upper=True))
    add("MouthFrownRight", mouth("r", dz=-0.010, lower=True, upper=True))
    add("MouthDimpleLeft", mouth("l", dz=0.004, dy=0.004, lower=True, upper=True))
    add("MouthDimpleRight", mouth("r", dz=0.004, dy=0.004, lower=True, upper=True))
    add("MouthStretchLeft", mouth("l", dx=-0.012, lower=True, upper=True))
    add("MouthStretchRight", mouth("r", dx=0.012, lower=True, upper=True))
    add("MouthRollLower", mouth(dy=0.006, lower=True))
    add("MouthRollUpper", mouth(dy=0.006, upper=True))
    add("MouthShrugLower", mouth(dz=0.006, lower=True))
    add("MouthShrugUpper", mouth(dz=0.004, upper=True))
    add("MouthPressLeft", mouth("l", dy=0.005, lower=True, upper=True))
    add("MouthPressRight", mouth("r", dy=0.005, lower=True, upper=True))
    add("MouthLowerDownLeft", mouth("l", dz=-0.012, lower=True))
    add("MouthLowerDownRight", mouth("r", dz=-0.012, lower=True))
    add("MouthUpperUpLeft", mouth("l", dz=0.010, upper=True))
    add("MouthUpperUpRight", mouth("r", dz=0.010, upper=True))

    # Nose
    add("NoseSneerLeft", lambda vi, co: (0.0, -0.004, 0.006) if vi in groups["nose"] and co.x < 0 else None)
    add("NoseSneerRight", lambda vi, co: (0.0, -0.004, 0.006) if vi in groups["nose"] and co.x > 0 else None)

    # Tongue
    add("TongueOut", lambda vi, co: (0.0, -0.020, -0.004) if vi in groups["tongue"] else None)

    # Any contract target not explicitly covered gets a zero key, still present.
    for name in TARGETS:
        if name not in head.data.shape_keys.key_blocks:
            add(name, lambda vi, co: None)

    return head


def build_hair():
    hair_mat = mat("Hair", (0.012, 0.028, 0.085, 1), 0.30, metallic=0.18)
    hair_light = mat("HairLight", (0.025, 0.065, 0.16, 1), 0.28)
    fin_mat = mat("Fin", (0.05, 0.30, 0.34, 1), 0.35, metallic=0.1)

    # A single helmet shell with a face window. It follows the skull instead of
    # floating as a halo: rear/sides/top are covered, the front is cut open.
    segments = 56
    rings = 34
    zs = [1.02 - i * (1.62 / (rings - 1)) for i in range(rings)]
    hv = []
    for z in zs:
        u = max(0.0, min(1.0, (1.02 - z) / 1.62))
        r = math.sqrt(max(0.0, 1.0 - (2.0 * u - 1.0) ** 2))
        if u > 0.72:
            r *= 1.0 - 0.30 * ((u - 0.72) / 0.28) ** 1.4
        rx = 0.118 * r + 0.004
        ry_front = 0.109 * r + 0.004
        ry_back = 0.128 * r + 0.004
        for s in range(segments):
            a = 2.0 * math.pi * s / segments
            ys = math.sin(a)
            hv.append((rx * math.cos(a),
                       (ry_front if ys < 0 else ry_back) * ys,
                       z))
    hf = []
    for ri in range(rings - 1):
        for s in range(segments):
            a = ri * segments + s
            b = ri * segments + (s + 1) % segments
            c = (ri + 1) * segments + (s + 1) % segments
            d = (ri + 1) * segments + s
            cx = (hv[a][0] + hv[b][0] + hv[c][0] + hv[d][0]) / 4
            cy = (hv[a][1] + hv[b][1] + hv[c][1] + hv[d][1]) / 4
            cz = (hv[a][2] + hv[b][2] + hv[c][2] + hv[d][2]) / 4
            # Face window: from just above the brows down, leave the centre open.
            if cy < -0.012 and cz < 0.60:
                continue
            hf.append((a, b, c, d))
    top = len(hv)
    hv.append((0, 0, 1.04))
    for s in range(segments):
        hf.append((top, s, (s + 1) % segments))
    shell = mesh_obj("HairShell", hv, hf, hair_mat)
    sol = shell.modifiers.new("thick", "SOLIDIFY")
    sol.thickness = 0.007
    sol.offset = 0.0
    bpy.context.view_layer.objects.active = shell
    bpy.ops.object.modifier_apply(modifier="thick")

    parts = [shell]
    # Curtain fringe: four smooth, side-swept masses rather than a row of
    # spikes. The centre is parted; the outer locks graze the cheekbones.
    curtain = [
        ((0.004, -0.090, 0.620), (-0.035, -0.104, 0.570), (-0.078, -0.112, 0.520), (-0.106, -0.108, 0.465)),
        ((0.012, -0.092, 0.625), (-0.012, -0.105, 0.575), (-0.048, -0.112, 0.525), (-0.068, -0.108, 0.480)),
        ((0.020, -0.092, 0.625), (0.042, -0.105, 0.575), (0.065, -0.112, 0.525), (0.082, -0.108, 0.480)),
        ((0.028, -0.090, 0.620), (0.072, -0.104, 0.570), (0.104, -0.112, 0.520), (0.118, -0.108, 0.465)),
    ]
    for i, pts in enumerate(curtain):
        parts.append(tube(f"Bang{i}", pts,
                          [0.030, 0.027, 0.019, 0.006],
                          [0.012, 0.012, 0.010, 0.004],
                          hair_mat if i in (0, 3) else hair_light, 10))

    # long side locks: two broad masses per side, not four thin spaghetti tubes
    for side, sx in (("L", -1), ("R", 1)):
        for layer in range(2):
            x0 = 0.100 + layer * 0.008
            pts = [(sx * x0, -0.016 + layer * 0.004, 0.545),
                   (sx * (x0 + 0.014), -0.030 + layer * 0.004, 0.300),
                   (sx * (x0 + 0.018), -0.038 + layer * 0.004, 0.030),
                   (sx * (x0 + 0.010), -0.030 + layer * 0.004, -0.280),
                   (sx * (x0 - 0.014), -0.016 + layer * 0.004, -0.560)]
            parts.append(tube(f"SideLock{side}{layer}", pts,
                              [0.020, 0.019, 0.017, 0.013, 0.005],
                              [0.010, 0.010, 0.009, 0.007, 0.003],
                              hair_mat if layer == 0 else hair_light, 10))

    # long back locks behind the shell
    for i, x in enumerate((-0.060, 0.0, 0.060)):
        pts = [(x, 0.120, 0.56), (x * 1.08, 0.150, 0.22), (x * 1.18, 0.160, -0.18),
               (x * 1.10, 0.140, -0.62)]
        parts.append(tube(f"BackHair{i}", pts,
                          [0.038, 0.034, 0.028, 0.014],
                          [0.016, 0.015, 0.012, 0.006],
                          hair_light if i == 1 else hair_mat, 10))

    # whale ear fins, small and tucked behind the side locks
    for side, sx in (("L", -1), ("R", 1)):
        pts = [(sx * 0.098, 0.012, 0.10), (sx * 0.140, 0.006, 0.04),
               (sx * 0.158, 0.020, -0.02), (sx * 0.132, 0.040, 0.02),
               (sx * 0.098, 0.030, 0.06)]
        verts = [(x, y, z) for x, y, z in pts]
        faces = [(0, 1, 2), (0, 2, 3), (0, 3, 4)]
        parts.append(mesh_obj(f"Fin{side}", verts, faces, fin_mat))

    # join hair parts into one object
    bpy.ops.object.select_all(action="DESELECT")
    for ob in parts:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    parts[0].name = "Hair"
    return parts[0]


def build_rig(head):
    # Minimal humanoid: enough for VRM mapping and for static engine loading.
    bpy.ops.object.armature_add(enter_editmode=True, location=(0, 0, 0))
    arm = bpy.context.object
    arm.name = "Armature"
    eb = arm.data.edit_bones
    for b in list(eb):
        eb.remove(b)
    def bone(name, head_co, tail_co, parent=None):
        b = eb.new(name)
        b.head = Vector((head_co[0] * MODEL_SCALE,
                          head_co[1] * MODEL_SCALE,
                          head_co[2] * MODEL_SCALE * MODEL_Z_SQUASH + SHIP_Y))
        b.tail = Vector((tail_co[0] * MODEL_SCALE,
                          tail_co[1] * MODEL_SCALE,
                          tail_co[2] * MODEL_SCALE * MODEL_Z_SQUASH + SHIP_Y))
        if parent:
            b.parent = eb.get(parent)
        return b
    bone("root", (0, 0, -0.60), (0, 0, -0.50))
    bone("hips", (0, 0, -0.50), (0, 0, -0.35), "root")
    bone("spine", (0, 0, -0.35), (0, 0, -0.20), "hips")
    bone("chest", (0, 0, -0.20), (0, 0, -0.05), "spine")
    bone("neck", (0, 0, -0.05), (0, 0, 0.02), "chest")
    bone("head", (0, 0, 0.02), (0, 0, 0.55), "neck")
    bone("jaw", (0, -0.02, -0.16), (0, -0.06, -0.32), "head")
    bone("eyeL", (-0.066, -0.08, 0.18), (-0.066, -0.10, 0.18), "head")
    bone("eyeR", (0.066, -0.08, 0.18), (0.066, -0.10, 0.18), "head")
    bpy.ops.object.mode_set(mode="OBJECT")

    head.parent = arm
    mod = head.modifiers.new("Armature", "ARMATURE")
    mod.object = arm
    # Head vertices default to head; jaw/neck/eyes override.
    vg_head = head.vertex_groups.get("head") or head.vertex_groups.new(name="head")
    for v in head.data.vertices:
        if not v.groups:
            vg_head.add([v.index], 1.0, "REPLACE")
    # Normalise mixed groups so the skin does not double-transform.
    for v in head.data.vertices:
        total = sum(g.weight for g in v.groups)
        if total > 0 and abs(total - 1.0) > 1e-4:
            for g in v.groups:
                head.vertex_groups[g.group].add([v.index], g.weight / total, "REPLACE")
    return arm


def scale_for_ship(head, hair):
    bpy.ops.object.select_all(action="DESELECT")
    for ob in (head, hair):
        ob.select_set(True)
    bpy.context.view_layer.objects.active = head
    for ob in (head, hair):
        ob.scale = (MODEL_SCALE, MODEL_SCALE, MODEL_SCALE * MODEL_Z_SQUASH)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    for ob in (head, hair):
        ob.location = (0.0, 0.0, SHIP_Y)
    bpy.ops.object.transform_apply(location=True, rotation=False, scale=False)


def setup_scene():
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.eevee.taa_render_samples = 24
    scene.render.resolution_x = 640
    scene.render.resolution_y = 820
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    world = bpy.data.worlds.new("World")
    scene.world = world
    world.color = (0.02, 0.025, 0.04)
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = (0.025, 0.035, 0.055, 1)
    bg.inputs[1].default_value = 0.4

    cam_data = bpy.data.cameras.new("Cam")
    cam_data.lens = 70
    cam_data.sensor_width = 36
    cam = bpy.data.objects.new("Cam", cam_data)
    bpy.context.collection.objects.link(cam)
    scene.camera = cam
    return cam


def look_at(obj, target):
    d = Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def add_lights():
    def area(name, loc, energy, size, color):
        data = bpy.data.lights.new(name, "AREA")
        data.energy = energy
        data.shape = "DISK"
        data.size = size
        data.color = color
        ob = bpy.data.objects.new(name, data)
        bpy.context.collection.objects.link(ob)
        ob.location = loc
        look_at(ob, (0, 0, SHIP_Y + 0.03))
        return ob
    area("Key", (-0.55, -0.75, SHIP_Y + 0.55), 14, 1.2, (1.0, 0.92, 0.86))
    area("Fill", (0.55, -0.45, SHIP_Y + 0.20), 6, 1.0, (0.55, 0.75, 1.0))
    area("Rim", (0.1, 0.55, SHIP_Y + 0.55), 12, 1.0, (0.45, 0.65, 1.0))


def render_matrix(head, cam):
    shapes = head.data.shape_keys.key_blocks
    angles = {"front": 0, "left30": -30, "right30": 30}
    states = {
        "neutral": {},
        "sad": {"BrowInnerUp": 0.8, "MouthFrownLeft": 0.8, "MouthFrownRight": 0.8,
                "EyeSquintLeft": 0.45, "EyeSquintRight": 0.45},
        "angry": {"BrowDownLeft": 0.9, "BrowDownRight": 0.9,
                  "EyeSquintLeft": 0.7, "EyeSquintRight": 0.7,
                  "MouthPressLeft": 0.4, "MouthPressRight": 0.4,
                  "NoseSneerLeft": 0.2, "NoseSneerRight": 0.2},
        "speaking": {"JawOpen": 0.75, "MouthFunnel": 0.15},
    }
    scene = bpy.context.scene
    for state, values in states.items():
        for k in shapes:
            if k.name != "Basis":
                k.value = 0.0
        for name, val in values.items():
            if name in shapes:
                shapes[name].value = val
        for angle_name, deg in angles.items():
            a = math.radians(deg)
            r = 0.82
            cam.location = (r * math.sin(a), -r * math.cos(a), SHIP_Y + 0.02)
            look_at(cam, (0, 0, SHIP_Y))
            scene.render.filepath = str(OUT / f"head_{state}_{angle_name}.png")
            bpy.ops.render.render(write_still=True)
            print("rendered", scene.render.filepath)
    for k in shapes:
        if k.name != "Basis":
            k.value = 0.0


def export_glb(head, arm, hair):
    bpy.ops.object.select_all(action="DESELECT")
    for ob in (head, hair, arm):
        ob.select_set(True)
    bpy.context.view_layer.objects.active = arm
    path = OUT / "whale_head.glb"
    bpy.ops.export_scene.gltf(
        filepath=str(path),
        export_format="GLB",
        export_morph=True,
        export_morph_normal=False,
        export_skins=True,
        export_apply=False,
        export_yup=True,
        use_selection=True,
    )
    print("exported", path, path.stat().st_size)


def main():
    reset()
    print("stage build_head", flush=True)
    head, *_ = build_head()
    print("stage shape_keys", flush=True)
    add_shape_keys(head)
    print("stage hair", flush=True)
    hair = build_hair()
    # Ship units first, then rig; parenting a scaled child to a scaled armature
    # double-applies the factor (the first pass ended up 0.008 m wide).
    scale_for_ship(head, hair)
    arm = build_rig(head)
    cam = setup_scene()
    add_lights()
    if os.environ.get("WHALE_HEAD_DEBUG_NO_HAIR"):
        hair.hide_render = True
    print("stage save", flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT / "whale_head.blend"))
    print("stage export", flush=True)
    export_glb(head, arm, hair)
    if not os.environ.get("WHALE_HEAD_NO_RENDER"):
        print("stage render", flush=True)
        render_matrix(head, cam)
    print("DONE", len(head.data.shape_keys.key_blocks), "shape keys")


if __name__ == "__main__":
    main()














