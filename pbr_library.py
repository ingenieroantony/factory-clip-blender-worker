"""Photorealistic Poly Haven HDRI + Box-Projected 2K PBR Material Library for Blender 4.5+."""
import math
import os
import bpy

PBR_DIR = os.environ.get("PBR_DIR", "/app/assets/pbr_packs")
HDRI_DIR = os.path.join(PBR_DIR, "hdri")
TEX_DIR = os.path.join(PBR_DIR, "textures")


def apply_hdri_sky(
    scene,
    hdri_name: str = "kloofendal_48d_partly_cloudy_puresky",
    strength: float = 1.15,
    rot_z_deg: float = 0.0,
    exposure: float = -0.15,
    add_sun: bool = True,
    sun_energy: float = 3.2,
    sun_color=(1.0, 0.96, 0.90),
    sun_rot_deg=(42.0, 14.0, -35.0),
    mist_color=None,
):
    """Apply real 360-degree photographic Poly Haven HDRI lighting + clouds + matched directional Sun."""
    world = bpy.data.worlds.new(f"World_HDRI_{hdri_name}")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nodes, links = nt.nodes, nt.links
    nodes.clear()

    out = nodes.new("ShaderNodeOutputWorld")
    bg = nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = strength

    hdr_path = os.path.join(HDRI_DIR, f"{hdri_name}.hdr")
    if os.path.exists(hdr_path):
        tc = nodes.new("ShaderNodeTexCoord")
        mp = nodes.new("ShaderNodeMapping")
        mp.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(rot_z_deg))
        env = nodes.new("ShaderNodeTexEnvironment")
        env.image = bpy.data.images.load(hdr_path, check_existing=True)
        links.new(tc.outputs["Generated"], mp.inputs["Vector"])
        links.new(mp.outputs["Vector"], env.inputs["Vector"])
        links.new(env.outputs["Color"], bg.inputs["Color"])
    else:
        bg.inputs["Color"].default_value = (0.28, 0.56, 0.92, 1.0)

    links.new(bg.outputs["Background"], out.inputs["Surface"])

    if mist_color is not None:
        vol = nodes.new("ShaderNodeVolumeScatter")
        vol.inputs["Color"].default_value = (*mist_color, 1.0)
        vol.inputs["Density"].default_value = 0.0022
        vol.inputs["Anisotropy"].default_value = 0.55
        links.new(vol.outputs["Volume"], out.inputs["Volume"])

    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = exposure

    if add_sun:
        sun = bpy.data.lights.new("HDRI_KeySun", type="SUN")
        sun.energy = sun_energy
        sun.color = sun_color
        sun.angle = math.radians(1.6)
        so = bpy.data.objects.new("HDRI_KeySun", sun)
        so.rotation_euler = tuple(math.radians(a) for a in sun_rot_deg)
        scene.collection.objects.link(so)


def get_photo_pbr(
    tex_name: str,
    mat_name: str | None = None,
    tile: float | tuple = 0.35,
    tint_rgb=None,
    tint_fac: float = 0.0,
    metallic: float = 0.0,
    roughness_mult: float = 1.0,
    normal_strength: float = 1.25,
    coat: float = 0.0,
):
    """Build a seamless Triplanar (Box-projected) real photographic PBR material from baked Poly Haven maps."""
    name = mat_name or f"PBR_{tex_name}_{tile}"
    existing = bpy.data.materials.get(name)
    if existing:
        return existing

    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nodes, links = nt.nodes, nt.links
    nodes.clear()

    out = nodes.new("ShaderNodeOutputMaterial")
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = metallic
    if coat > 0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.12

    tc = nodes.new("ShaderNodeTexCoord")
    mp = nodes.new("ShaderNodeMapping")
    if isinstance(tile, (int, float)):
        mp.inputs["Scale"].default_value = (tile, tile, tile)
    else:
        mp.inputs["Scale"].default_value = (tile[0], tile[1], tile[2] if len(tile) > 2 else tile[0])
    links.new(tc.outputs["Object"], mp.inputs["Vector"])

    tdir = os.path.join(TEX_DIR, tex_name)

    def _load_map(fname: str, colorspace: str = "sRGB"):
        p = os.path.join(tdir, fname)
        if not os.path.exists(p):
            return None
        node = nodes.new("ShaderNodeTexImage")
        img = bpy.data.images.load(p, check_existing=True)
        img.colorspace_settings.name = colorspace
        node.image = img
        node.projection = "BOX"
        node.projection_blend = 0.25
        links.new(mp.outputs["Vector"], node.inputs["Vector"])
        return node

    diff_n = _load_map("diff.jpg", "sRGB")
    if diff_n:
        if tint_rgb and tint_fac > 0:
            mix = nodes.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            mix.blend_type = "MULTIPLY"
            mix.inputs["Factor"].default_value = tint_fac
            mix.inputs["B"].default_value = (*tint_rgb, 1.0)
            links.new(diff_n.outputs["Color"], mix.inputs["A"])
            links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
        else:
            links.new(diff_n.outputs["Color"], bsdf.inputs["Base Color"])

    rough_n = _load_map("rough.jpg", "Non-Color")
    if rough_n:
        if abs(roughness_mult - 1.0) > 0.01:
            math_n = nodes.new("ShaderNodeMath")
            math_n.operation = "MULTIPLY"
            math_n.use_clamp = True
            math_n.inputs[1].default_value = roughness_mult
            links.new(rough_n.outputs["Color"], math_n.inputs[0])
            links.new(math_n.outputs["Value"], bsdf.inputs["Roughness"])
        else:
            links.new(rough_n.outputs["Color"], bsdf.inputs["Roughness"])

    nor_n = _load_map("nor_gl.jpg", "Non-Color")
    if nor_n:
        nmap = nodes.new("ShaderNodeNormalMap")
        nmap.inputs["Strength"].default_value = normal_strength
        links.new(nor_n.outputs["Color"], nmap.inputs["Color"])
        links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])

    links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m
