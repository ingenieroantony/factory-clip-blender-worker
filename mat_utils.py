"""Shared PBR Materials, Glass, Cash/Water/Asphalt Shaders & Clean Primitives for Blender 4.5 LTS."""

import math
import bpy
from mathutils import Euler, Vector


def hex_to_rgba(hex_str, alpha=1.0):
    if not isinstance(hex_str, str):
        return (hex_str[0], hex_str[1], hex_str[2], alpha)
    h = hex_str.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    r = int(h[0:2], 16) / 255.0
    g = int(h[2:4], 16) / 255.0
    b = int(h[4:6], 16) / 255.0

    def s2l(c):
        return ((c + 0.055) / 1.055) ** 2.4 if c > 0.04045 else c / 12.92

    return (s2l(r), s2l(g), s2l(b), alpha)


def make_pbr_mat(
    name,
    color="#808080",
    metallic=0.0,
    roughness=0.5,
    coat=0.0,
    coat_roughness=0.08,
    emission=None,
    emission_strength=0.0,
    alpha=1.0,
):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = hex_to_rgba(color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = coat_roughness
    if emission is not None and emission_strength > 0:
        bsdf.inputs["Emission Color"].default_value = hex_to_rgba(emission, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    if alpha < 0.999:
        bsdf.inputs["Alpha"].default_value = alpha
    # Motor v8.0: subtle procedural micro-surface bump + roughness breakup so ZERO objects look like flat plastic!
    if emission_strength <= 0.0 and alpha >= 0.999:
        try:
            tc = nt.nodes.new("ShaderNodeTexCoord")
            ns = nt.nodes.new("ShaderNodeTexNoise")
            ns.inputs["Scale"].default_value = 34.0
            ns.inputs["Detail"].default_value = 6.0
            ns.inputs["Roughness"].default_value = 0.62
            nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
            bmp = nt.nodes.new("ShaderNodeBump")
            bmp.inputs["Strength"].default_value = 0.055 if metallic < 0.5 else 0.03
            bmp.inputs["Distance"].default_value = 0.012
            nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
            nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
        except Exception:
            pass
    return mat


def make_glass_mat(name="Mat_CarGlass", tint="#CBE8FF", alpha=0.22, roughness=0.05):
    """Crisp architectural/automotive transparent glass so stickmen inside cars read crystal-clear!"""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = hex_to_rgba(tint, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Alpha"].default_value = alpha
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.85
        bsdf.inputs["Coat Roughness"].default_value = 0.04
    if "IOR" in bsdf.inputs:
        bsdf.inputs["IOR"].default_value = 1.45
    return mat


def make_asphalt_mat(wet=False, bright_day=False):
    mat = bpy.data.materials.new("Mat_Asphalt")
    mat.use_nodes = True
    nt = mat.node_tree
    nodes, links = nt.nodes, nt.links
    bsdf = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")

    tc = nodes.new("ShaderNodeTexCoord")
    nf = nodes.new("ShaderNodeTexNoise")
    nf.inputs["Scale"].default_value = 42.0
    nf.inputs["Detail"].default_value = 8.0
    nf.inputs["Roughness"].default_value = 0.72

    npud = nodes.new("ShaderNodeTexNoise")
    npud.inputs["Scale"].default_value = 0.24
    npud.inputs["Detail"].default_value = 4.0

    rc = nodes.new("ShaderNodeValToRGB")
    if wet:
        rc.color_ramp.elements[0].color = (0.016, 0.018, 0.022, 1.0)
        rc.color_ramp.elements[1].color = (0.044, 0.048, 0.056, 1.0)
    elif bright_day:
        rc.color_ramp.elements[0].color = (0.095, 0.102, 0.115, 1.0)
        rc.color_ramp.elements[1].color = (0.165, 0.175, 0.192, 1.0)
    else:
        rc.color_ramp.elements[0].color = (0.036, 0.040, 0.048, 1.0)
        rc.color_ramp.elements[1].color = (0.075, 0.082, 0.095, 1.0)

    rr = nodes.new("ShaderNodeValToRGB")
    if wet:
        rr.color_ramp.elements[0].position = 0.36
        rr.color_ramp.elements[0].color = (0.06, 0.06, 0.06, 1.0)
        rr.color_ramp.elements[1].position = 0.64
        rr.color_ramp.elements[1].color = (0.36, 0.36, 0.36, 1.0)
    else:
        rr.color_ramp.elements[0].color = (0.62, 0.62, 0.62, 1.0)
        rr.color_ramp.elements[1].color = (0.88, 0.88, 0.88, 1.0)

    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.16 if wet else 0.25
    bump.inputs["Distance"].default_value = 0.02

    links.new(tc.outputs["Object"], nf.inputs["Vector"])
    links.new(tc.outputs["Object"], npud.inputs["Vector"])
    links.new(nf.outputs["Fac"], rc.inputs["Fac"])
    links.new(rc.outputs["Color"], bsdf.inputs["Base Color"])
    links.new(npud.outputs["Fac"], rr.inputs["Fac"])
    links.new(rr.outputs["Color"], bsdf.inputs["Roughness"])
    links.new(nf.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    if wet and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.5
        bsdf.inputs["Coat Roughness"].default_value = 0.10
    return mat


def make_grass_mat(night=False, vibrant=True):
    mat = bpy.data.materials.new("Mat_Grass")
    mat.use_nodes = True
    nt = mat.node_tree
    nodes, links = nt.nodes, nt.links
    bsdf = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")

    tc = nodes.new("ShaderNodeTexCoord")
    n1 = nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 0.35
    n1.inputs["Detail"].default_value = 6.0

    n2 = nodes.new("ShaderNodeTexNoise")
    n2.inputs["Scale"].default_value = 18.0
    n2.inputs["Detail"].default_value = 6.0

    ramp = nodes.new("ShaderNodeValToRGB")
    if night:
        ramp.color_ramp.elements[0].color = (0.015, 0.048, 0.020, 1.0)
        ramp.color_ramp.elements[1].color = (0.048, 0.112, 0.036, 1.0)
    elif vibrant:
        # Dale-style rich lush vibrant suburban lawn green
        ramp.color_ramp.elements[0].color = (0.042, 0.185, 0.026, 1.0)
        ramp.color_ramp.elements[1].color = (0.145, 0.355, 0.048, 1.0)
    else:
        ramp.color_ramp.elements[0].color = (0.038, 0.125, 0.028, 1.0)
        ramp.color_ramp.elements[1].color = (0.115, 0.240, 0.052, 1.0)

    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.45
    bump.inputs["Distance"].default_value = 0.08

    links.new(tc.outputs["Object"], n1.inputs["Vector"])
    links.new(tc.outputs["Object"], n2.inputs["Vector"])
    links.new(n1.outputs["Fac"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    links.new(n2.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.85
    return mat


def make_wood_mat(dark=False):
    mat = bpy.data.materials.new("Mat_Wood")
    mat.use_nodes = True
    nt = mat.node_tree
    nodes, links = nt.nodes, nt.links
    bsdf = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    tc = nodes.new("ShaderNodeTexCoord")
    wave = nodes.new("ShaderNodeTexWave")
    wave.inputs["Scale"].default_value = 3.5
    wave.inputs["Distortion"].default_value = 5.0
    ramp = nodes.new("ShaderNodeValToRGB")
    if dark:
        ramp.color_ramp.elements[0].color = (0.055, 0.026, 0.012, 1.0)
        ramp.color_ramp.elements[1].color = (0.135, 0.072, 0.032, 1.0)
    else:
        ramp.color_ramp.elements[0].color = (0.10, 0.052, 0.024, 1.0)
        ramp.color_ramp.elements[1].color = (0.24, 0.135, 0.062, 1.0)
    links.new(tc.outputs["Object"], wave.inputs["Vector"])
    links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.35
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.25
    return mat


def make_water_mat(name="Mat_PoolWater"):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nodes, links = nt.nodes, nt.links
    bsdf = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = hex_to_rgba("#0EA5E9", 1.0)
    bsdf.inputs["Roughness"].default_value = 0.06
    bsdf.inputs["Alpha"].default_value = 0.72
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.9
    tc = nodes.new("ShaderNodeTexCoord")
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 8.5
    noise.inputs["Detail"].default_value = 5.0
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.12
    links.new(tc.outputs["Object"], noise.inputs["Vector"])
    links.new(noise.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_dollar_mat(name="Mat_DollarBill"):
    """Crisp green US dollar bill procedural material for cash piles and money rain."""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nodes, links = nt.nodes, nt.links
    bsdf = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    tc = nodes.new("ShaderNodeTexCoord")
    checker = nodes.new("ShaderNodeTexChecker")
    checker.inputs["Scale"].default_value = 6.0
    checker.inputs["Color1"].default_value = hex_to_rgba("#16A34A", 1.0)
    checker.inputs["Color2"].default_value = hex_to_rgba("#4ADE80", 1.0)
    links.new(tc.outputs["Object"], checker.inputs["Vector"])
    links.new(checker.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.65
    bsdf.inputs["Emission Color"].default_value = hex_to_rgba("#22C55E", 1.0)
    bsdf.inputs["Emission Strength"].default_value = 0.14
    return mat


def add_box(scene, name, size=(1, 1, 1), location=(0, 0, 0), rotation_deg=(0, 0, 0), mat=None, parent=None, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=location)
    ob = bpy.context.active_object
    ob.name = name
    ob.scale = (size[0], size[1], size[2])
    ob.rotation_euler = tuple(math.radians(a) for a in rotation_deg)
    if bevel > 0:
        mod = ob.modifiers.new("Bevel", "BEVEL")
        mod.width = bevel
        mod.segments = 2
        bpy.ops.object.shade_smooth()
    if mat:
        ob.data.materials.append(mat)
    if parent:
        ob.parent = parent
    return ob


def add_cylinder(scene, name, radius=0.05, depth=1.0, location=(0, 0, 0), rotation_deg=(0, 0, 0), mat=None, parent=None, verts=20):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=location)
    ob = bpy.context.active_object
    ob.name = name
    ob.rotation_euler = tuple(math.radians(a) for a in rotation_deg)
    bpy.ops.object.shade_smooth()
    if mat:
        ob.data.materials.append(mat)
    if parent:
        ob.parent = parent
    return ob


def add_sphere(scene, name, radius=0.1, location=(0, 0, 0), scale=(1, 1, 1), mat=None, parent=None, segs=24):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segs, ring_count=max(8, segs // 2), radius=radius, location=location)
    ob = bpy.context.active_object
    ob.name = name
    ob.scale = scale
    bpy.ops.object.shade_smooth()
    if mat:
        ob.data.materials.append(mat)
    if parent:
        ob.parent = parent
    return ob


def add_limb(scene, name, p1, p2, radius, mat, parent):
    v1, v2 = Vector(p1), Vector(p2)
    diff = v2 - v1
    length = diff.length
    if length < 1e-4:
        return None
    mid = (v1 + v2) * 0.5
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=radius, depth=length, location=mid)
    ob = bpy.context.active_object
    ob.name = name
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(diff.normalized())
    bpy.ops.object.shade_smooth()
    ob.data.materials.append(mat)
    ob.parent = parent
    return ob


def add_text_3d(scene, name, text, location=(0, 0, 0), rotation_deg=(90, 0, 0), size=0.5, extrude=0.04, mat=None, parent=None, align="CENTER"):
    """Real crisp 3D extruded typography for signs (PAID, EXIT 42, COBBLERIDGE, $100K, etc.)."""
    font_curve = bpy.data.curves.new(type="FONT", name=f"{name}_Curve")
    font_curve.body = str(text)
    font_curve.size = size
    font_curve.extrude = extrude
    font_curve.align_x = align
    font_curve.align_y = "CENTER"
    ob = bpy.data.objects.new(name, font_curve)
    ob.location = Vector(location)
    ob.rotation_euler = Euler(tuple(math.radians(a) for a in rotation_deg), "XYZ")
    if mat:
        ob.data.materials.append(mat)
    if parent:
        ob.parent = parent
    scene.collection.objects.link(ob)
    return ob
