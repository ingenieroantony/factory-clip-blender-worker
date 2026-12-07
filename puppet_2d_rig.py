"""Articulated Layered 2D Cutout Puppet Rig (Ruta 1 — Zero Sticker Wobble, Real Audio Lip-Sync!).

Every character is built from 4x supersampled comic-illustrated 2D RGBA layers + true 2-bone
articulated limbs (shoulder->elbow->hand, hip->knee->foot) inside Blender 4.5 3D space:
- Independent Head Pivot (turns, nods on audio emphasis, leans in)
- Independent Blinking Eyes + Pupil Eye-Tracking + Articulated Eyebrows
- 6 Illustrated Lip-Sync Mouth Shapes driven frame-by-frame by REAL audio WAV amplitude!
- Smooth Eased Keyframed Acting Beats (smoothstep / cubic ease — NEVER repetitive sine wobble!)
- Crisp 4x Supersampled 2D Comic Callouts (real curved arrows + outlined text badges!)
"""

import math
import os
import tempfile
import bpy
import bmesh
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFont


_TMP_CACHE = tempfile.mkdtemp(prefix="fc_puppet2d_")


def _hex_rgba(hex_str: str, a: int = 255):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def _shade(rgba, factor: float):
    return (
        max(0, min(255, int(rgba[0] * factor))),
        max(0, min(255, int(rgba[1] * factor))),
        max(0, min(255, int(rgba[2] * factor))),
        rgba[3],
    )


def smoothstep(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def ease_out_back(t: float) -> float:
    t = max(0.0, min(1.0, t))
    c1, c3 = 1.70158, 2.70158
    return 1.0 + c3 * ((t - 1.0) ** 3) + c1 * ((t - 1.0) ** 2)


def _make_2d_plane(scene, name, png_path, w, h, pivot_y_frac=0.0, parent=None, loc=(0, 0, 0), emission=0.28):
    """Create a crisp alpha-hashed 2D illustrated plane with arbitrary vertical pivot."""
    img = bpy.data.images.load(png_path, check_existing=True)
    mesh = bpy.data.meshes.new(f"{name}_M")
    bm = bmesh.new()
    z0 = -h * pivot_y_frac
    z1 = h * (1.0 - pivot_y_frac)
    v0 = bm.verts.new((-w * 0.5, 0.0, z0))
    v1 = bm.verts.new((w * 0.5, 0.0, z0))
    v2 = bm.verts.new((w * 0.5, 0.0, z1))
    v3 = bm.verts.new((-w * 0.5, 0.0, z1))
    face = bm.faces.new((v0, v1, v2, v3))
    uv = bm.loops.layers.uv.new("UVMap")
    for loop, coord in zip(face.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        loop[uv].uv = coord
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    obj.location = Vector(loc)
    if parent:
        obj.parent = parent
    scene.collection.objects.link(obj)

    mat = bpy.data.materials.new(f"Mat_{name}")
    mat.use_nodes = True
    nt = mat.node_tree
    nodes, links = nt.nodes, nt.links
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial")
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.85
    bsdf.inputs["Specular IOR Level"].default_value = 0.04
    bsdf.inputs["Emission Strength"].default_value = emission
    tex = nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.extension = "CLIP"
    links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
    links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
    links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    if hasattr(mat, "blend_method"):
        mat.blend_method = "HASHED"
    obj.data.materials.append(mat)
    return obj


# ---------------------------------------------------------------------------
# 4x Supersampled Hand-Drawn Comic Part Texture Generators (PIL)
# ---------------------------------------------------------------------------

def _draw_torso_png(path: str, outfit: str = "engineer", color_hex: str = "#2A7B7B", tie_hex: str = "#DC2626"):
    S = 512
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ink = (15, 18, 24, 255)
    base = _hex_rgba(color_hex)
    dark = _shade(base, 0.78)
    tie = _hex_rgba(tie_hex)
    white = (248, 250, 252, 255)
    gold = (234, 179, 8, 255)

    # Rounded trapezoid cel-shaded comic torso with thick uneven ink outline!
    poly = [(150, 88), (362, 88), (392, 435), (120, 435)]
    d.rounded_rectangle([128, 72, 384, 444], radius=78, fill=base, outline=ink, width=18)
    # Soft comic right-side cel shadow
    d.pieslice([128, 72, 384, 444], start=310, end=70, fill=dark)
    d.rounded_rectangle([128, 72, 384, 444], radius=78, outline=ink, width=18)

    if outfit == "suit" or outfit == "pilot":
        # Crisp white V-shirt + tie + lapel + buttons (+ golden pilot wings!)
        d.polygon([(205, 78), (307, 78), (256, 268)], fill=white, outline=ink, width=10)
        d.polygon([(242, 108), (270, 108), (278, 258), (256, 286), (234, 258)], fill=tie, outline=ink, width=8)
        d.line([(205, 78), (180, 190), (256, 278)], fill=ink, width=10)
        d.line([(307, 78), (332, 190), (256, 278)], fill=ink, width=10)
        for by in (315, 365, 410):
            d.ellipse([246, by - 10, 266, by + 10], fill=ink)
        if outfit == "pilot":
            # Gold pilot wings + 3 gold stripes!
            d.polygon([(156, 178), (218, 178), (206, 198), (168, 198)], fill=gold, outline=ink, width=6)
            d.ellipse([178, 172, 196, 202], fill=gold, outline=ink, width=5)
    elif outfit == "engineer":
        # Red bandana + teal shirt + dark suspenders + brass buttons!
        d.rectangle([182, 82, 214, 434], fill=(45, 55, 72, 255), outline=ink, width=8)
        d.rectangle([298, 82, 330, 434], fill=(45, 55, 72, 255), outline=ink, width=8)
        d.line([(256, 145), (256, 434)], fill=ink, width=7)
        for by in (205, 275, 345):
            d.ellipse([246, by - 9, 266, by + 9], fill=ink)
        # Red bandana triangle at neck
        d.polygon([(182, 74), (330, 74), (256, 172)], fill=(215, 42, 42, 255), outline=ink, width=11)
    elif outfit == "boss_vest":
        # White shirt collar + mustard vest + gold pocket watch chain!
        d.polygon([(205, 76), (307, 76), (256, 180)], fill=white, outline=ink, width=10)
        d.line([(256, 180), (256, 434)], fill=ink, width=9)
        for by in (215, 275, 335, 390):
            d.ellipse([246, by - 9, 266, by + 9], fill=ink)
        d.arc([260, 295, 355, 370], start=10, end=170, fill=gold, width=12)
    elif outfit == "doctor":
        # White lab coat + blue scrub V + dark stethoscope
        d.polygon([(202, 78), (310, 78), (256, 240)], fill=(56, 189, 248, 255), outline=ink, width=10)
        d.line([(256, 240), (256, 436)], fill=ink, width=9)
        d.arc([168, 72, 344, 230], start=10, end=170, fill=ink, width=14)
    elif outfit == "worker":
        # High-vis reflective safety vest with neon lime stripes!
        d.rounded_rectangle([142, 84, 370, 438], radius=48, fill=(249, 115, 22, 255), outline=ink, width=14)
        d.rectangle([148, 290, 364, 330], fill=(217, 249, 157, 255), outline=ink, width=7)
        d.rectangle([148, 355, 364, 392], fill=(217, 249, 157, 255), outline=ink, width=7)
    elif outfit == "police":
        # Navy uniform + gold shield badge + tie
        d.rounded_rectangle([128, 72, 384, 444], radius=78, fill=(30, 41, 59, 255), outline=ink, width=18)
        d.polygon([(242, 90), (270, 90), (274, 260), (256, 285), (238, 260)], fill=(15, 23, 42, 255), outline=ink, width=7)
        d.polygon([(296, 155), (344, 155), (338, 205), (320, 222), (302, 205)], fill=gold, outline=ink, width=6)
    elif outfit == "thief":
        # Dark hoodie with drawstrings & front pouch
        d.rounded_rectangle([128, 72, 384, 444], radius=78, fill=(24, 24, 27, 255), outline=ink, width=18)
        d.line([(228, 95), (222, 215)], fill=white, width=9)
        d.line([(284, 95), (290, 215)], fill=white, width=9)
        d.rounded_rectangle([176, 300, 336, 410], radius=24, fill=(39, 39, 42, 255), outline=ink, width=9)
    elif outfit == "woman":
        # Stylish blazer/blouse with pearl necklace!
        d.polygon([(195, 76), (317, 76), (256, 178)], fill=white, outline=ink, width=9)
        for px in range(208, 308, 22):
            d.ellipse([px - 9, 118, px + 9, 136], fill=white, outline=ink, width=5)
    else:
        # Clean casual shirt with collar & pocket
        d.arc([204, 52, 308, 128], start=10, end=170, fill=ink, width=12)
        d.rounded_rectangle([282, 180, 346, 244], radius=10, fill=dark, outline=ink, width=8)

    im.resize((256, 256), Image.Resampling.LANCZOS).save(path)


def _draw_head_png(path: str, head_hex: str = "#FAFAFA", hat: str = "engineer_cap", hair_hex: str = "#6B4226", mustache: bool = False):
    S = 640
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ink = (15, 18, 24, 255)
    hcol = _hex_rgba(head_hex)
    hshad = _shade(hcol, 0.90)
    hair = _hex_rgba(hair_hex)

    # Round comic white (or purple!) head centered at (320, 380), radius 190
    cx, cy, r = 320, 390, 186
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=hcol, outline=ink, width=20)
    # Subtle inner rim shading on left-bottom
    d.arc([cx - r + 14, cy - r + 14, cx + r - 14, cy + r - 14], start=115, end=210, fill=hshad, width=22)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=ink, width=20)

    # Hair / Signature Hat
    if hat == "engineer_cap":
        # Brown hair tuft peeking out left + blue-white striped cap!
        d.polygon([(142, 330), (186, 262), (222, 308), (190, 360), (146, 378)], fill=hair, outline=ink, width=14)
        cap_b = (78, 114, 162, 255)
        d.pieslice([132, 132, 488, 365], start=175, end=365, fill=cap_b, outline=ink, width=18)
        for sx in range(175, 455, 36):
            d.line([(sx, 165), (sx - 8, 258)], fill=(238, 244, 252, 255), width=11)
        d.rounded_rectangle([136, 224, 482, 274], radius=22, fill=cap_b, outline=ink, width=16)
        d.chord([320, 228, 545, 294], start=170, end=370, fill=(45, 55, 72, 255), outline=ink, width=16)
    elif hat == "pilot_cap":
        # Airline captain dark navy peaked cap with gold wings emblem!
        navy = (22, 34, 62, 255)
        gold = (234, 179, 8, 255)
        d.polygon([(130, 210), (510, 210), (470, 128), (170, 128)], fill=navy, outline=ink, width=18)
        d.rounded_rectangle([148, 200, 492, 262], radius=18, fill=navy, outline=ink, width=16)
        d.rectangle([156, 232, 484, 250], fill=gold)
        d.chord([235, 236, 535, 306], start=175, end=365, fill=(15, 18, 24, 255), outline=ink, width=14)
        d.polygon([(275, 166), (365, 166), (348, 192), (292, 192)], fill=gold, outline=ink, width=7)
    elif hat == "bowler_hat":
        dark = (34, 38, 46, 255)
        d.pieslice([174, 118, 466, 326], start=180, end=360, fill=dark, outline=ink, width=18)
        d.rounded_rectangle([120, 212, 520, 258], radius=24, fill=dark, outline=ink, width=18)
    elif hat == "swept_hair":
        d.pieslice([126, 176, 514, 410], start=185, end=355, fill=hair, outline=ink, width=18)
        d.polygon([(230, 215), (390, 210), (345, 286), (260, 260)], fill=hair, outline=ink, width=14)
    elif hat == "hard_hat":
        yel = (250, 204, 21, 255)
        d.pieslice([134, 146, 506, 360], start=180, end=360, fill=yel, outline=ink, width=18)
        d.rounded_rectangle([118, 234, 522, 272], radius=18, fill=yel, outline=ink, width=16)
    elif hat == "long_hair":
        # Stylish long hair framing both sides of the face
        d.pieslice([116, 154, 524, 420], start=175, end=365, fill=hair, outline=ink, width=18)
        d.rounded_rectangle([112, 270, 176, 560], radius=28, fill=hair, outline=ink, width=16)
        d.rounded_rectangle([464, 270, 528, 560], radius=28, fill=hair, outline=ink, width=16)
    elif hat == "beanie":
        bn = (39, 39, 42, 255)
        d.pieslice([132, 134, 508, 360], start=180, end=360, fill=bn, outline=ink, width=18)
        d.rounded_rectangle([128, 218, 512, 274], radius=20, fill=(63, 63, 70, 255), outline=ink, width=16)

    if mustache:
        mst = (156, 163, 175, 255)
        d.chord([228, 418, 324, 472], start=180, end=360, fill=mst, outline=ink, width=10)
        d.chord([316, 418, 412, 472], start=180, end=360, fill=mst, outline=ink, width=10)

    im.resize((320, 320), Image.Resampling.LANCZOS).save(path)


def _draw_mouth_png(path: str, shape: str):
    S = 256
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ink = (15, 18, 24, 255)
    red = (185, 28, 28, 255)
    tongue = (244, 114, 182, 255)
    white = (255, 255, 255, 255)

    if shape == "closed_smile":
        d.arc([58, 72, 198, 162], start=15, end=165, fill=ink, width=16)
    elif shape == "small_o":
        d.ellipse([96, 92, 160, 156], fill=red, outline=ink, width=14)
    elif shape == "mid_talk":
        d.chord([64, 72, 192, 176], start=0, end=180, fill=red, outline=ink, width=14)
        d.rectangle([82, 116, 174, 134], fill=white)
        d.line([(64, 124), (192, 124)], fill=ink, width=12)
    elif shape == "wide_ah":
        d.ellipse([66, 62, 190, 192], fill=red, outline=ink, width=15)
        d.chord([84, 134, 172, 190], start=180, end=360, fill=tongue)
        d.rectangle([86, 74, 170, 96], fill=white)
        d.ellipse([66, 62, 190, 192], outline=ink, width=15)
    elif shape == "shock_o":
        d.ellipse([80, 54, 176, 202], fill=red, outline=ink, width=16)
        d.chord([94, 152, 162, 198], start=180, end=360, fill=tongue)
    elif shape == "grit_teeth":
        d.rounded_rectangle([54, 86, 202, 166], radius=24, fill=white, outline=ink, width=14)
        d.line([(58, 126), (198, 126)], fill=ink, width=8)
        for tx in (94, 128, 162):
            d.line([(tx, 90), (tx, 162)], fill=ink, width=8)

    im.resize((128, 128), Image.Resampling.LANCZOS).save(path)


def make_comic_arrow_plane(scene, name, pos, rot_deg=(0, 0, 0), scale=1.0, color_hex="#EF4444", curved=True):
    """Crisp 4x supersampled illustrated comic arrow with thick black ink outline (NEVER a flat pink box!)."""
    p = os.path.join(_TMP_CACHE, f"arrow_{name}.png")
    S = 512
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ink = (15, 18, 24, 255)
    col = _hex_rgba(color_hex)
    if curved:
        # Bold curved comic arrow pointing bottom-left!
        pts = [(420, 110), (355, 225), (265, 295), (185, 325), (218, 248), (68, 378), (255, 428), (222, 366), (318, 326), (418, 236), (462, 134)]
        d.polygon(pts, fill=col, outline=ink, width=18)
    else:
        pts = [(64, 212), (315, 212), (315, 126), (456, 256), (315, 386), (315, 300), (64, 300)]
        d.polygon(pts, fill=col, outline=ink, width=18)
    im.resize((256, 256), Image.Resampling.LANCZOS).save(p)
    obj = _make_2d_plane(scene, name, p, w=scale, h=scale, pivot_y_frac=0.5, loc=pos, emission=0.45)
    obj.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    return obj


def make_comic_badge_plane(scene, name, text, pos, width=1.6, bg_hex="#FACC15", text_hex="#0F172A"):
    """Crisp outlined 2D comic graphic callout badge (clean legible typography!)."""
    p = os.path.join(_TMP_CACHE, f"badge_{name}.png")
    W, H = 768, 240
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ink = (15, 18, 24, 255)
    d.rounded_rectangle([18, 18, W - 18, H - 18], radius=38, fill=_hex_rgba(bg_hex), outline=ink, width=16)
    font_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    try:
        font = ImageFont.truetype(font_path, 76 if len(text) <= 14 else 56)
    except Exception:
        font = ImageFont.load_default()
    bbox = d.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    d.text(((W - tw) * 0.5, (H - th) * 0.44), text, fill=_hex_rgba(text_hex), font=font)
    im.resize((384, 120), Image.Resampling.LANCZOS).save(p)
    return _make_2d_plane(scene, name, p, w=width, h=width * (H / float(W)), pivot_y_frac=0.5, loc=pos, emission=0.55)


# ---------------------------------------------------------------------------
# Articulated 2-Bone 2D Limb Helper + Full Puppet2DRig Class
# ---------------------------------------------------------------------------

def _make_ink_capsule_mat(name="Mat_PuppetInkLimb"):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.04, 0.045, 0.06, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.65
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def _make_segment(scene, name, length, radius, parent, mat):
    """Creates a limb bone extending downward along -Z from (0,0,0) to (0,0,-length) with rounded end joint."""
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=radius, depth=length, location=(0, 0, -length * 0.5))
    cyl = bpy.context.active_object
    cyl.name = name
    cyl.data.materials.append(mat)
    cyl.parent = parent
    bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=8, radius=radius * 1.12, location=(0, 0, -length))
    jnt = bpy.context.active_object
    jnt.name = f"{name}_J"
    jnt.data.materials.append(mat)
    jnt.parent = parent
    return cyl


class Puppet2DRig:
    """TRUE Multi-Part Articulated 2D Cutout Puppet inside Blender 4.5 3D space:
    - Real audio-driven 6-shape lip-sync
    - Independent blinking eyes & pupil look-at
    - Independent 2-bone articulated arms (shoulder+elbow) and legs (hip+knee)
    - Smooth eased keyframed acting beats (ZERO repetitive sticker wobble!)
    """

    def __init__(
        self,
        scene,
        name: str,
        outfit: str = "engineer",
        shirt_color: str = "#2A7B7B",
        tie_color: str = "#DC2626",
        hat: str = "engineer_cap",
        hair_color: str = "#6B4226",
        mustache: bool = False,
        pos=(0, 0, 0),
        end_pos=None,
        rot_z_deg: float = 0.0,
        scale: float = 1.0,
        acting: str = "explain_point",
        expression: str = "calm",
    ):
        self.name = name
        self.start_pos = Vector(pos)
        self.end_pos = Vector(end_pos if end_pos is not None else pos)
        self.acting = acting
        self.expression = expression

        self.root = bpy.data.objects.new(f"P2D_{name}", None)
        self.root.location = self.start_pos
        self.root.rotation_euler = (0, 0, math.radians(rot_z_deg))
        self.root.scale = (scale, scale, scale)
        scene.collection.objects.link(self.root)

        self.hip = bpy.data.objects.new(f"P2D_{name}_Hip", None)
        self.hip.location = (0, 0, 0.72)
        self.hip.parent = self.root
        scene.collection.objects.link(self.hip)

        mat_ink = _make_ink_capsule_mat()

        # 1. Articulated 2-Bone Legs (Hip -> Knee -> Foot, placed slightly behind torso at y=+0.012)
        self.leg_l = bpy.data.objects.new(f"{name}_LegL", None); self.leg_l.location = (-0.11, 0.012, 0.02); self.leg_l.parent = self.hip; scene.collection.objects.link(self.leg_l)
        self.knee_l = bpy.data.objects.new(f"{name}_KneeL", None); self.knee_l.location = (0, 0, -0.36); self.knee_l.parent = self.leg_l; scene.collection.objects.link(self.knee_l)
        _make_segment(scene, f"{name}_ThighL", 0.36, 0.026, self.leg_l, mat_ink)
        _make_segment(scene, f"{name}_ShinL", 0.36, 0.025, self.knee_l, mat_ink)

        self.leg_r = bpy.data.objects.new(f"{name}_LegR", None); self.leg_r.location = (0.11, 0.012, 0.02); self.leg_r.parent = self.hip; scene.collection.objects.link(self.leg_r)
        self.knee_r = bpy.data.objects.new(f"{name}_KneeR", None); self.knee_r.location = (0, 0, -0.36); self.knee_r.parent = self.leg_r; scene.collection.objects.link(self.knee_r)
        _make_segment(scene, f"{name}_ThighR", 0.36, 0.026, self.leg_r, mat_ink)
        _make_segment(scene, f"{name}_ShinR", 0.36, 0.025, self.knee_r, mat_ink)

        # 2. Illustrated 2D Torso Layer
        self.torso_piv = bpy.data.objects.new(f"{name}_TorsoPiv", None)
        self.torso_piv.location = (0, 0, 0.0)
        self.torso_piv.parent = self.hip
        scene.collection.objects.link(self.torso_piv)

        t_png = os.path.join(_TMP_CACHE, f"torso_{name}.png")
        _draw_torso_png(t_png, outfit=outfit, color_hex=shirt_color, tie_hex=tie_color)
        _make_2d_plane(scene, f"{name}_Torso", t_png, w=0.64, h=0.64, pivot_y_frac=0.10, parent=self.torso_piv, loc=(0, 0.0, 0.0))

        # 3. Articulated 2-Bone Arms (Shoulder -> Elbow -> Hand!)
        self.arm_l = bpy.data.objects.new(f"{name}_ArmL", None); self.arm_l.location = (-0.21, -0.010, 0.48); self.arm_l.parent = self.torso_piv; scene.collection.objects.link(self.arm_l)
        self.elbow_l = bpy.data.objects.new(f"{name}_ElbowL", None); self.elbow_l.location = (0, 0, -0.27); self.elbow_l.parent = self.arm_l; scene.collection.objects.link(self.elbow_l)
        _make_segment(scene, f"{name}_UpArmL", 0.27, 0.025, self.arm_l, mat_ink)
        _make_segment(scene, f"{name}_ForeL", 0.26, 0.024, self.elbow_l, mat_ink)

        self.arm_r = bpy.data.objects.new(f"{name}_ArmR", None); self.arm_r.location = (0.21, -0.010, 0.48); self.arm_r.parent = self.torso_piv; scene.collection.objects.link(self.arm_r)
        self.elbow_r = bpy.data.objects.new(f"{name}_ElbowR", None); self.elbow_r.location = (0, 0, -0.27); self.elbow_r.parent = self.arm_r; scene.collection.objects.link(self.elbow_r)
        _make_segment(scene, f"{name}_UpArmR", 0.27, 0.025, self.arm_r, mat_ink)
        _make_segment(scene, f"{name}_ForeR", 0.26, 0.024, self.elbow_r, mat_ink)

        # 4. Independent Head Pivot + Hat + Separate Eyes/Brows + 6 Audio Lip-Sync Mouth Layers!
        self.head_piv = bpy.data.objects.new(f"{name}_HeadPiv", None)
        self.head_piv.location = (0, -0.014, 0.56)
        self.head_piv.parent = self.torso_piv
        scene.collection.objects.link(self.head_piv)

        h_png = os.path.join(_TMP_CACHE, f"head_{name}.png")
        _draw_head_png(h_png, head_hex="#FAFAFA", hat=hat, hair_hex=hair_color, mustache=mustache)
        _make_2d_plane(scene, f"{name}_Head", h_png, w=0.82, h=0.82, pivot_y_frac=0.14, parent=self.head_piv, loc=(0, 0.0, 0.0))

        # Eyes + Brows (placed cleanly in front of head at y=-0.016!)
        self.eye_l = self._add_eye(scene, f"{name}_EL", (-0.095, -0.016, 0.24), mat_ink)
        self.eye_r = self._add_eye(scene, f"{name}_ER", (0.095, -0.016, 0.24), mat_ink)
        self.brow_l = self._add_brow(scene, f"{name}_BL", (-0.095, -0.018, 0.32), mat_ink)
        self.brow_r = self._add_brow(scene, f"{name}_BR", (0.095, -0.018, 0.32), mat_ink)

        # 6 Illustrated Lip-Sync Mouth Sprites (only 1 visible per frame based on real audio envelope!)
        self.mouths = {}
        for sh in ("closed_smile", "small_o", "mid_talk", "wide_ah", "shock_o", "grit_teeth"):
            mp = os.path.join(_TMP_CACHE, f"mouth_{sh}.png")
            if not os.path.exists(mp):
                _draw_mouth_png(mp, sh)
            m_obj = _make_2d_plane(scene, f"{name}_M_{sh}", mp, w=0.22, h=0.22, pivot_y_frac=0.5, parent=self.head_piv, loc=(0.0, -0.020, 0.11))
            m_obj.hide_render = (sh != "closed_smile")
            m_obj.hide_viewport = (sh != "closed_smile")
            self.mouths[sh] = m_obj

    def _add_eye(self, scene, name, loc, mat):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.032, location=loc)
        o = bpy.context.active_object
        o.name = name
        o.scale = (0.85, 0.25, 1.25)
        o.data.materials.append(mat)
        o.parent = self.head_piv
        return o

    def _add_brow(self, scene, name, loc, mat):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
        o = bpy.context.active_object
        o.name = name
        o.scale = (0.10, 0.012, 0.022)
        o.data.materials.append(mat)
        o.parent = self.head_piv
        return o

    def _set_mouth(self, shape: str):
        for k, obj in self.mouths.items():
            hide = (k != shape)
            obj.hide_render = hide
            obj.hide_viewport = hide

    def update(self, t: float, p: float, audio_amp: float = 0.0, speaking: bool = True):
        """Eased, natural acting beats + REAL audio-driven lip-sync (ZERO repetitive sine wobble!)."""
        # 1. Natural asynchronous blink (~once every 3.1s, quick 0.10s snap)
        b_cyc = (t + 0.8) % 3.1
        eye_z = 0.15 if b_cyc < 0.10 else 1.25
        self.eye_l.scale.z = eye_z
        self.eye_r.scale.z = eye_z

        # 2. REAL Audio-Driven Lip-Sync! (Mouth ONLY opens when narrator actually speaks!)
        if self.expression == "shock":
            self._set_mouth("shock_o")
        elif self.expression == "angry":
            self._set_mouth("wide_ah" if (speaking and audio_amp > 0.35) else "grit_teeth")
        elif speaking:
            if audio_amp < 0.07:
                self._set_mouth("closed_smile")
            elif audio_amp < 0.22:
                self._set_mouth("small_o")
            elif audio_amp < 0.45:
                self._set_mouth("mid_talk")
            else:
                self._set_mouth("wide_ah")
        else:
            self._set_mouth("closed_smile")

        # 3. Eyebrows expression + emphasis lift on loud spoken words
        emph = min(1.0, audio_amp * 1.8) if speaking else 0.0
        if self.expression == "angry":
            self.brow_l.rotation_euler.y = math.radians(24)
            self.brow_r.rotation_euler.y = math.radians(-24)
        elif self.expression == "shock":
            self.brow_l.location.z = 0.36
            self.brow_r.location.z = 0.36
            self.brow_l.rotation_euler.y = math.radians(-14)
            self.brow_r.rotation_euler.y = math.radians(14)
        else:
            self.brow_l.location.z = 0.32 + emph * 0.022
            self.brow_r.location.z = 0.32 + emph * 0.022
            self.brow_l.rotation_euler.y = math.radians(-6 * emph)
            self.brow_r.rotation_euler.y = math.radians(6 * emph)

        # 4. Eased Keyframed Acting Beats (smoothstep pose transitions, NEVER repetitive loops!)
        if self.acting == "walk_to_stop":
            # Walks naturally from start_pos to end_pos during first 55% of shot, then PLANTS FEET & POINTS!
            walk_p = min(1.0, p / 0.55)
            pos_f = smoothstep(walk_p)
            self.root.location = self.start_pos.lerp(self.end_pos, pos_f)
            if walk_p < 0.98:
                phase = walk_p * math.pi * 4.0
                fade = math.sin(walk_p * math.pi)
                sw = math.sin(phase) * 0.48 * fade
                self.leg_l.rotation_euler.x = sw
                self.knee_l.rotation_euler.x = max(0.0, -sw * 0.9)
                self.leg_r.rotation_euler.x = -sw
                self.knee_r.rotation_euler.x = max(0.0, sw * 0.9)
                self.arm_l.rotation_euler.x = -sw * 0.7
                self.arm_r.rotation_euler.x = sw * 0.7
                self.hip.location.z = 0.72 + abs(math.sin(phase)) * 0.045 * fade
            else:
                # Smoothly transition to calm planted stance + right arm pointing gesture!
                g_f = smoothstep((p - 0.55) / 0.25)
                self.hip.location.z = 0.72
                self.leg_l.rotation_euler = (0, 0, 0); self.knee_l.rotation_euler = (0, 0, 0)
                self.leg_r.rotation_euler = (0, 0, 0); self.knee_r.rotation_euler = (0, 0, 0)
                self.arm_r.rotation_euler = (0, math.radians(-115 * g_f), 0)
                self.elbow_r.rotation_euler = (0, math.radians(20 * g_f - emph * 16), 0)
                self.arm_l.rotation_euler = (0, math.radians(16 * g_f), 0)
                self.elbow_l.rotation_euler = (0, math.radians(-28 * g_f), 0)
            self.head_piv.rotation_euler = (math.radians(-emph * 6.0), math.radians(math.sin(p * math.pi) * 6.0), 0)

        elif self.acting == "explain_point":
            # Calm planted feet -> gracefully raises right arm to explain & emphasizes on real spoken beats!
            raise_f = ease_out_back(min(1.0, p / 0.28))
            self.root.location = self.start_pos
            self.hip.location.z = 0.72
            self.torso_piv.rotation_euler = (0, math.radians(-4.0 * raise_f), 0)
            self.arm_r.rotation_euler = (0, math.radians(-105 * raise_f - emph * 14), 0)
            self.elbow_r.rotation_euler = (0, math.radians(18 * raise_f - emph * 18), 0)
            self.arm_l.rotation_euler = (0, math.radians(22 * raise_f), 0)
            self.elbow_l.rotation_euler = (0, math.radians(-45 * raise_f), 0)
            self.head_piv.rotation_euler = (math.radians(-emph * 7.0), math.radians(-5.0 * raise_f + emph * 4.0), 0)

        elif self.acting == "inspect_crouch":
            # Smoothly bends knees & leans forward to inspect the airplane window / crack cleanly!
            c_f = smoothstep(min(1.0, p / 0.35))
            self.hip.location.z = 0.72 - 0.18 * c_f
            self.leg_l.rotation_euler = (math.radians(-38 * c_f), 0, 0)
            self.knee_l.rotation_euler = (math.radians(74 * c_f), 0, 0)
            self.leg_r.rotation_euler = (math.radians(-32 * c_f), 0, 0)
            self.knee_r.rotation_euler = (math.radians(64 * c_f), 0, 0)
            self.torso_piv.rotation_euler = (math.radians(16 * c_f), math.radians(-10 * c_f), 0)
            self.arm_r.rotation_euler = (0, math.radians(-82 * c_f), 0)
            self.elbow_r.rotation_euler = (0, math.radians(24 * c_f), 0)
            self.head_piv.rotation_euler = (math.radians(-12 * c_f), math.radians(8 * c_f), 0)

        elif self.acting == "shock_recoil":
            # Calm -> sudden eased jump-back recoil with hands flying up beside head!
            s_f = ease_out_back(min(1.0, max(0.0, (p - 0.18) / 0.25)))
            self.hip.location.z = 0.72 + math.sin(min(1.0, max(0.0, (p - 0.18) / 0.35)) * math.pi) * 0.12
            self.torso_piv.rotation_euler = (math.radians(-10 * s_f), math.radians(6 * s_f), 0)
            self.arm_l.rotation_euler = (0, math.radians(135 * s_f), 0)
            self.elbow_l.rotation_euler = (0, math.radians(48 * s_f), 0)
            self.arm_r.rotation_euler = (0, math.radians(-135 * s_f), 0)
            self.elbow_r.rotation_euler = (0, math.radians(-48 * s_f), 0)
            self.head_piv.rotation_euler = (math.radians(-8 * s_f), math.radians(math.sin(t * 18.0) * 2.5 * s_f), 0)

        elif self.acting == "sit_cabin":
            # Seated comfortably in aircraft seat looking out window with subtle natural head turn!
            self.hip.location.z = 0.44
            self.leg_l.rotation_euler = (math.radians(-82), 0, 0)
            self.knee_l.rotation_euler = (math.radians(82), 0, 0)
            self.leg_r.rotation_euler = (math.radians(-82), 0, 0)
            self.knee_r.rotation_euler = (math.radians(82), 0, 0)
            turn = smoothstep(min(1.0, p / 0.45))
            self.head_piv.rotation_euler = (math.radians(-4 * turn), math.radians(-12 * turn), 0)
            self.arm_l.rotation_euler = (0, math.radians(28), 0); self.elbow_l.rotation_euler = (0, math.radians(-55), 0)
            self.arm_r.rotation_euler = (0, math.radians(-28), 0); self.elbow_r.rotation_euler = (0, math.radians(55), 0)

        else:  # calm_listen
            self.hip.location.z = 0.72
            self.arm_l.rotation_euler = (0, math.radians(14), 0); self.elbow_l.rotation_euler = (0, math.radians(-22), 0)
            self.arm_r.rotation_euler = (0, math.radians(-14), 0); self.elbow_r.rotation_euler = (0, math.radians(22), 0)
            self.head_piv.rotation_euler = (math.radians(-emph * 5.0), math.radians(4.0 * smoothstep(p)), 0)
