import argparse
import json
import math
import os
import random
import sys
import time
import bpy
from mathutils import Euler, Vector

ASSETS_DIR = os.environ.get("ASSETS_DIR", "/app/assets/3d_packs")


# ---------------------------------------------------------------------------
# Color & Material Helpers (Blender 4.5 LTS Principled BSDF)
# ---------------------------------------------------------------------------

def hex_to_rgba(hex_str, alpha=1.0):
    h = hex_str.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    r = int(h[0:2], 16) / 255.0
    g = int(h[2:4], 16) / 255.0
    b = int(h[4:6], 16) / 255.0
    # sRGB to linear approximation
    def s2l(c):
        return ((c + 0.055) / 1.055) ** 2.4 if c > 0.04045 else c / 12.92
    return (s2l(r), s2l(g), s2l(b), alpha)


def make_pbr_mat(name, color="#808080", metallic=0.0, roughness=0.5, coat=0.0, emission=None, emission_strength=0.0, alpha=1.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = hex_to_rgba(color, 1.0) if isinstance(color, str) else (*color[:3], 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    if emission is not None and emission_strength > 0:
        ec = hex_to_rgba(emission, 1.0) if isinstance(emission, str) else (*emission[:3], 1.0)
        bsdf.inputs["Emission Color"].default_value = ec
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    if alpha < 0.999:
        bsdf.inputs["Alpha"].default_value = alpha
    return mat


def make_asphalt_mat(wet=False):
    mat = bpy.data.materials.new("Mat_Asphalt")
    mat.use_nodes = True
    nt = mat.node_tree
    nodes = nt.nodes
    links = nt.links
    bsdf = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")

    tc = nodes.new("ShaderNodeTexCoord")
    noise_fine = nodes.new("ShaderNodeTexNoise")
    noise_fine.inputs["Scale"].default_value = 48.0
    noise_fine.inputs["Detail"].default_value = 8.0
    noise_fine.inputs["Roughness"].default_value = 0.72

    noise_puddle = nodes.new("ShaderNodeTexNoise")
    noise_puddle.inputs["Scale"].default_value = 0.22
    noise_puddle.inputs["Detail"].default_value = 4.0

    ramp_col = nodes.new("ShaderNodeValToRGB")
    ramp_col.color_ramp.elements[0].position = 0.25
    ramp_col.color_ramp.elements[0].color = (0.015, 0.017, 0.020, 1.0) if wet else (0.032, 0.035, 0.040, 1.0)
    ramp_col.color_ramp.elements[1].position = 0.80
    ramp_col.color_ramp.elements[1].color = (0.042, 0.045, 0.052, 1.0) if wet else (0.068, 0.072, 0.080, 1.0)

    ramp_rough = nodes.new("ShaderNodeValToRGB")
    if wet:
        ramp_rough.color_ramp.elements[0].position = 0.38
        ramp_rough.color_ramp.elements[0].color = (0.06, 0.06, 0.06, 1.0)  # mirror puddles
        ramp_rough.color_ramp.elements[1].position = 0.62
        ramp_rough.color_ramp.elements[1].color = (0.38, 0.38, 0.38, 1.0)  # damp asphalt
    else:
        ramp_rough.color_ramp.elements[0].position = 0.2
        ramp_rough.color_ramp.elements[0].color = (0.58, 0.58, 0.58, 1.0)
        ramp_rough.color_ramp.elements[1].position = 0.85
        ramp_rough.color_ramp.elements[1].color = (0.86, 0.86, 0.86, 1.0)

    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.14 if wet else 0.22
    bump.inputs["Distance"].default_value = 0.02

    links.new(tc.outputs["Object"], noise_fine.inputs["Vector"])
    links.new(tc.outputs["Object"], noise_puddle.inputs["Vector"])
    links.new(noise_fine.outputs["Fac"], ramp_col.inputs["Fac"])
    links.new(ramp_col.outputs["Color"], bsdf.inputs["Base Color"])
    links.new(noise_puddle.outputs["Fac"], ramp_rough.inputs["Fac"])
    links.new(ramp_rough.outputs["Color"], bsdf.inputs["Roughness"])
    links.new(noise_fine.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    if wet and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.45
        bsdf.inputs["Coat Roughness"].default_value = 0.12
    return mat


def make_grass_mat(night=False):
    mat = bpy.data.materials.new("Mat_Grass")
    mat.use_nodes = True
    nt = mat.node_tree
    nodes = nt.nodes
    links = nt.links
    bsdf = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")

    tc = nodes.new("ShaderNodeTexCoord")
    n1 = nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 0.18
    n1.inputs["Detail"].default_value = 6.0

    n2 = nodes.new("ShaderNodeTexNoise")
    n2.inputs["Scale"].default_value = 8.0
    n2.inputs["Detail"].default_value = 5.0

    ramp = nodes.new("ShaderNodeValToRGB")
    if night:
        ramp.color_ramp.elements[0].color = (0.015, 0.042, 0.018, 1.0)
        ramp.color_ramp.elements[1].color = (0.045, 0.095, 0.032, 1.0)
    else:
        ramp.color_ramp.elements[0].color = (0.038, 0.115, 0.025, 1.0)
        ramp.color_ramp.elements[1].color = (0.115, 0.225, 0.048, 1.0)

    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.35
    bump.inputs["Distance"].default_value = 0.08

    links.new(tc.outputs["Object"], n1.inputs["Vector"])
    links.new(tc.outputs["Object"], n2.inputs["Vector"])
    links.new(n1.outputs["Fac"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    links.new(n2.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.88
    return mat


def make_wood_mat():
    mat = bpy.data.materials.new("Mat_Wood")
    mat.use_nodes = True
    nt = mat.node_tree
    nodes = nt.nodes
    links = nt.links
    bsdf = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    tc = nodes.new("ShaderNodeTexCoord")
    wave = nodes.new("ShaderNodeTexWave")
    wave.inputs["Scale"].default_value = 3.0
    wave.inputs["Distortion"].default_value = 4.5
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.08, 0.042, 0.020, 1.0)
    ramp.color_ramp.elements[1].color = (0.18, 0.105, 0.052, 1.0)
    links.new(tc.outputs["Object"], wave.inputs["Vector"])
    links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.42
    return mat


# ---------------------------------------------------------------------------
# GPU & Render Engine Setup
# ---------------------------------------------------------------------------

def configure_render(scene, width, height, fps, samples=28, engine_pref="CYCLES"):
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 100
    scene.render.fps = fps
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 95
    scene.render.image_settings.color_mode = "RGB"
    scene.render.use_persistent_data = True

    # Color management: AgX Punchy cinema look
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Punchy"
    except Exception:
        try:
            scene.view_settings.look = "AgX - Medium High Contrast"
        except Exception:
            scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0

    scene.render.engine = "CYCLES"
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.03
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 3
    scene.cycles.transmission_bounces = 4
    scene.cycles.volume_bounces = 1
    scene.cycles.transparent_max_bounces = 4
    scene.cycles.sample_clamp_direct = 12.0
    scene.cycles.sample_clamp_indirect = 8.0
    scene.cycles.use_denoising = True

    active_backend = "CPU"
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        for backend in ("OPTIX", "CUDA"):
            try:
                prefs.compute_device_type = backend
                prefs.get_devices()
                gpus = [d for d in prefs.devices if d.type == backend]
                if gpus:
                    for d in prefs.devices:
                        d.use = (d.type == backend)
                    scene.cycles.device = "GPU"
                    active_backend = backend
                    break
            except Exception:
                continue
    except Exception:
        pass

    if active_backend == "OPTIX":
        try:
            scene.cycles.denoiser = "OPTIX"
        except Exception:
            scene.cycles.denoiser = "OPENIMAGEDENOISE"
    else:
        try:
            scene.cycles.denoiser = "OPENIMAGEDENOISE"
        except Exception:
            pass

    print(f"[RENDER] Engine=CYCLES backend={active_backend} samples={samples} res={width}x{height}@{fps}", flush=True)
    return active_backend


# ---------------------------------------------------------------------------
# World / Time of Day / Atmosphere
# ---------------------------------------------------------------------------

def setup_world(scene, time_of_day="night", weather="clear"):
    world = bpy.data.worlds.new("World_Cinema")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nodes = nt.nodes
    links = nt.links
    nodes.clear()

    out = nodes.new("ShaderNodeOutputWorld")
    bg = nodes.new("ShaderNodeBackground")

    # Remove old sun lights if any
    if time_of_day in ("day", "morning", "sunset", "golden_hour"):
        sky = nodes.new("ShaderNodeTexSky")
        sky.sky_type = "NISHITA"
        sky.sun_disc = True
        if time_of_day == "day":
            sky.sun_elevation = math.radians(38)
            sky.sun_rotation = math.radians(135)
            sky.air_density = 1.2
            sky.dust_density = 1.0
            bg.inputs["Strength"].default_value = 0.55
            scene.view_settings.exposure = -1.65
        elif time_of_day in ("sunset", "golden_hour"):
            sky.sun_elevation = math.radians(7.5)
            sky.sun_rotation = math.radians(115)
            sky.air_density = 1.8
            sky.dust_density = 2.6
            bg.inputs["Strength"].default_value = 0.55
            scene.view_settings.exposure = -1.25
        else:
            sky.sun_elevation = math.radians(22)
            sky.sun_rotation = math.radians(70)
            bg.inputs["Strength"].default_value = 0.55
            scene.view_settings.exposure = -1.45
        links.new(sky.outputs["Color"], bg.inputs["Color"])
        links.new(bg.outputs["Background"], out.inputs["Surface"])

    elif time_of_day in ("night", "rain_night", "midnight"):
        # Deep cinematic moonlit blue-indigo sky gradient (never flat pitch black)
        tc = nodes.new("ShaderNodeTexCoord")
        sep = nodes.new("ShaderNodeSeparateXYZ")
        ramp = nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.0
        ramp.color_ramp.elements[0].color = (0.018, 0.032, 0.068, 1.0)  # horizon glow
        ramp.color_ramp.elements[1].position = 0.45
        ramp.color_ramp.elements[1].color = (0.004, 0.008, 0.022, 1.0)  # zenith night
        links.new(tc.outputs["Generated"], sep.inputs["Vector"])
        links.new(sep.outputs["Z"], ramp.inputs["Fac"])
        links.new(ramp.outputs["Color"], bg.inputs["Color"])
        bg.inputs["Strength"].default_value = 1.35 if weather != "rain" else 1.1
        links.new(bg.outputs["Background"], out.inputs["Surface"])
        scene.view_settings.exposure = 0.35

        # Cool moonlight Sun for soft rim & readable silhouettes
        sun_data = bpy.data.lights.new("MoonLight", type="SUN")
        sun_data.energy = 0.55 if weather != "rain" else 0.38
        sun_data.color = (0.58, 0.74, 1.0)
        sun_data.angle = math.radians(4.5)
        sun_obj = bpy.data.objects.new("MoonLight", sun_data)
        sun_obj.rotation_euler = (math.radians(52), math.radians(12), math.radians(-38))
        scene.collection.objects.link(sun_obj)

    else:  # studio
        bg.inputs["Color"].default_value = (0.025, 0.030, 0.045, 1.0) if time_of_day == "studio_dark" else (0.08, 0.09, 0.11, 1.0)
        bg.inputs["Strength"].default_value = 0.75
        links.new(bg.outputs["Background"], out.inputs["Surface"])
        scene.view_settings.exposure = 0.15

    # Subtle atmospheric haze/fog (fast volume scatter clamped to distance via subtle density)
    if weather in ("rain", "fog") or time_of_day in ("night", "rain_night"):
        vol = nodes.new("ShaderNodeVolumeScatter")
        vol.inputs["Color"].default_value = (0.55, 0.68, 0.90, 1.0) if "night" in time_of_day else (0.85, 0.88, 0.92, 1.0)
        vol.inputs["Density"].default_value = 0.0045 if weather in ("rain", "fog") else 0.0022
        vol.inputs["Anisotropy"].default_value = 0.55
        links.new(vol.outputs["Volume"], out.inputs["Volume"])


# ---------------------------------------------------------------------------
# Cached GLB Importer & Instancer (695 Kenney CC0 Models)
# ---------------------------------------------------------------------------

class AssetLibrary:
    def __init__(self):
        self.templates = {}  # key -> list of (mesh_data, local_matrix)

    def _resolve_path(self, asset_ref):
        # Accept "car-kit/police.glb" or "police.glb"
        if "/" in asset_ref:
            p = os.path.join(ASSETS_DIR, asset_ref)
            if os.path.exists(p):
                return p
        bn = asset_ref if asset_ref.endswith(".glb") else f"{asset_ref}.glb"
        for kit in ("car-kit", "nature-kit", "city-kit-roads", "city-kit-suburban", "city-kit-commercial", "furniture-kit"):
            p = os.path.join(ASSETS_DIR, kit, bn)
            if os.path.exists(p):
                return p
        return None

    def _load_template(self, asset_ref):
        if asset_ref in self.templates:
            return self.templates[asset_ref]
        path = self._resolve_path(asset_ref)
        if not path:
            print(f"[ASSET] Missing GLB: {asset_ref}", flush=True)
            self.templates[asset_ref] = []
            return []

        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=path)
        bpy.context.view_layer.update()
        added = [o for o in bpy.data.objects if o not in before]

        # Compute global bounds across mesh objects
        min_x = min_y = min_z = 1e9
        max_x = max_y = max_z = -1e9
        mesh_entries = []
        for o in added:
            if o.type == "MESH" and o.data:
                mw = o.matrix_world.copy()
                for corner in o.bound_box:
                    wc = mw @ Vector(corner)
                    min_x = min(min_x, wc.x); max_x = max(max_x, wc.x)
                    min_y = min(min_y, wc.y); max_y = max(max_y, wc.y)
                    min_z = min(min_z, wc.z); max_z = max(max_z, wc.z)
                mesh_entries.append((o.data, mw))

        cx = (min_x + max_x) * 0.5 if mesh_entries else 0.0
        cy = (min_y + max_y) * 0.5 if mesh_entries else 0.0
        cz = min_z if mesh_entries else 0.0
        size_xyz = (max(0.01, max_x - min_x), max(0.01, max_y - min_y), max(0.01, max_z - min_z))

        # Normalize local matrices so origin is centered X/Y and min_z == 0
        from mathutils import Matrix
        shift = Matrix.Translation((-cx, -cy, -cz))
        normalized = [(md, shift @ mw) for (md, mw) in mesh_entries]

        # Remove imported temporary scene objects (meshes stay alive via users / template ref)
        for o in added:
            bpy.data.objects.remove(o, do_unlink=True)

        # Improve material PBR feel slightly (automotive clearcoat / crispness)
        is_car = "car-kit" in path
        for md, _ in normalized:
            for mat in md.materials:
                if mat and mat.use_nodes:
                    bsdf = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
                    if bsdf:
                        if is_car:
                            bsdf.inputs["Roughness"].default_value = min(bsdf.inputs["Roughness"].default_value, 0.28)
                            if "Coat Weight" in bsdf.inputs:
                                bsdf.inputs["Coat Weight"].default_value = 0.65
                                bsdf.inputs["Coat Roughness"].default_value = 0.08
                        else:
                            bsdf.inputs["Roughness"].default_value = max(bsdf.inputs["Roughness"].default_value, 0.62)

        tpl = {"meshes": normalized, "size": size_xyz}
        self.templates[asset_ref] = tpl
        return tpl

    def spawn(self, scene, asset_ref, name, location=(0, 0, 0), rotation_deg=(0, 0, 0), scale=1.0, target_height=None):
        tpl = self._load_template(asset_ref)
        if not tpl or not tpl["meshes"]:
            return None
        root = bpy.data.objects.new(name, None)
        root.empty_display_type = "PLAIN_AXES"
        root.location = Vector(location)
        root.rotation_euler = Euler((math.radians(rotation_deg[0]), math.radians(rotation_deg[1]), math.radians(rotation_deg[2])), "XYZ")
        if target_height is not None:
            s = target_height / max(0.05, tpl["size"][2])
            root.scale = (s, s, s)
        elif isinstance(scale, (int, float)):
            root.scale = (scale, scale, scale)
        else:
            root.scale = tuple(scale)
        scene.collection.objects.link(root)

        for idx, (md, lmat) in enumerate(tpl["meshes"]):
            obj = bpy.data.objects.new(f"{name}_m{idx}", md)
            obj.parent = root
            obj.matrix_parent_inverse.identity()
            obj.matrix_basis = lmat
            scene.collection.objects.link(obj)
        return root


# ---------------------------------------------------------------------------
# Procedural Primitives Helpers
# ---------------------------------------------------------------------------

def add_box(scene, name, size=(1, 1, 1), location=(0, 0, 0), rotation_deg=(0, 0, 0), mat=None, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=location)
    ob = bpy.context.active_object
    ob.name = name
    ob.scale = (size[0], size[1], size[2])
    ob.rotation_euler = tuple(math.radians(a) for a in rotation_deg)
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


def add_sphere(scene, name, radius=0.1, location=(0, 0, 0), scale=(1, 1, 1), mat=None, parent=None, segs=28):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segs, ring_count=segs // 2, radius=radius, location=location)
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


# ---------------------------------------------------------------------------
# 2D-Style Expressive Stickman Integrated into 3D World (With Real Shadows!)
# ---------------------------------------------------------------------------

class Stickman3D:
    """
    Ricks-Clips / Target-Fixation style 2D crisp stickman living natively inside 3D space:
    - Crisp white circular head with thick black outline rim
    - Expressive animated eyes, eyebrows, mouth, sweat drop / shock marks
    - Articulated charcoal-black cylindrical limbs casting real soft 3D shadows
    """

    def __init__(self, scene, cfg, idx=0):
        self.cfg = cfg
        self.name = cfg.get("name", f"Stickman_{idx}")
        self.scale = float(cfg.get("scale", 1.0))
        self.pose = cfg.get("pose", "talk")
        self.expression = cfg.get("expression", "neutral")
        self.speaking = bool(cfg.get("speaking", True))
        self.start_pos = Vector(cfg.get("pos", [0, 0, 0]))
        self.end_pos = Vector(cfg.get("end_pos", cfg.get("pos", [0, 0, 0])))
        self.facing_deg = float(cfg.get("facing_deg", 0.0))
        self.head_yaw_deg = float(cfg.get("head_yaw_deg", 0.0))
        self.head_yaw_end_deg = float(cfg.get("head_yaw_end_deg", self.head_yaw_deg))
        self.accent_color = cfg.get("accent_color", None)  # optional tie/hat/shirt tint

        mat_ink = make_pbr_mat(f"Mat_{self.name}_Ink", "#101218", metallic=0.0, roughness=0.55)
        mat_head = make_pbr_mat(f"Mat_{self.name}_Head", "#F8FAFC", metallic=0.0, roughness=0.45, emission="#F8FAFC", emission_strength=0.18)
        mat_white = make_pbr_mat(f"Mat_{self.name}_EyeHi", "#FFFFFF", roughness=0.2, emission="#FFFFFF", emission_strength=0.5)
        mat_red = make_pbr_mat(f"Mat_{self.name}_Alert", "#EF4444", roughness=0.25, emission="#EF4444", emission_strength=2.2)
        mat_sweat = make_pbr_mat(f"Mat_{self.name}_Sweat", "#38BDF8", roughness=0.15, emission="#38BDF8", emission_strength=0.8)

        self.root = bpy.data.objects.new(self.name, None)
        self.root.location = self.start_pos
        self.root.rotation_euler = (0, 0, math.radians(self.facing_deg))
        self.root.scale = (self.scale, self.scale, self.scale)
        scene.collection.objects.link(self.root)

        # Pelvis & torso pivot
        self.body_pivot = bpy.data.objects.new(f"{self.name}_Body", None)
        self.body_pivot.parent = self.root
        scene.collection.objects.link(self.body_pivot)

        r_limb = 0.046
        # Head pivot (local +Y is forward? Let's define local -Y as facing viewer / forward = +Y)
        # Convention: Stickman faces +Y locally.
        is_seated = self.pose in ("drive", "sit_desk")
        hip_z = 0.56 if is_seated else 0.86
        sh_z = 1.12 if is_seated else 1.42
        head_z = 1.44 if is_seated else 1.74

        # Spine
        add_limb(scene, f"{self.name}_Spine", (0, 0, hip_z), (0, 0, sh_z), r_limb * 1.18, mat_ink, self.body_pivot)
        # Optional colored tie/scarf accent to differentiate 2 characters cleanly
        if self.accent_color:
            mat_acc = make_pbr_mat(f"Mat_{self.name}_Acc", self.accent_color, roughness=0.35, emission=self.accent_color, emission_strength=0.35)
            add_box(scene, f"{self.name}_Tie", (0.09, 0.05, 0.24), (0, 0.04, sh_z - 0.14), (0, 0, 0), mat_acc, self.body_pivot)

        # Head group
        self.head = bpy.data.objects.new(f"{self.name}_HeadPivot", None)
        self.head.location = (0, 0, head_z)
        self.head.parent = self.body_pivot
        scene.collection.objects.link(self.head)

        # Crisp 2D-feel flattened white sphere + black silhouette rim behind it
        add_sphere(scene, f"{self.name}_HeadFill", radius=0.22, location=(0, 0.01, 0), scale=(1.0, 0.42, 1.0), mat=mat_head, parent=self.head, segs=24)
        add_sphere(scene, f"{self.name}_HeadRim", radius=0.255, location=(0, -0.025, 0), scale=(1.0, 0.36, 1.0), mat=mat_ink, parent=self.head, segs=24)

        # Face features (placed on +Y side of head)
        ey = 0.105
        eye_scale = (1.0, 0.4, 1.35) if self.expression == "shocked" else (1.0, 0.4, 1.15)
        eye_r = 0.036 if self.expression == "shocked" else 0.029
        self.eye_l = add_sphere(scene, f"{self.name}_EyeL", radius=eye_r, location=(-0.072, ey, 0.035), scale=eye_scale, mat=mat_ink, parent=self.head, segs=14)
        self.eye_r = add_sphere(scene, f"{self.name}_EyeR", radius=eye_r, location=(0.072, ey, 0.035), scale=eye_scale, mat=mat_ink, parent=self.head, segs=14)
        # Eye specular highlight dots
        add_sphere(scene, f"{self.name}_HiL", radius=0.010, location=(-0.062, ey + 0.016, 0.048), mat=mat_white, parent=self.head, segs=8)
        add_sphere(scene, f"{self.name}_HiR", radius=0.010, location=(0.082, ey + 0.016, 0.048), mat=mat_white, parent=self.head, segs=8)

        # Eyebrows
        brow_rot = 0
        brow_z = 0.095
        if self.expression in ("focused", "angry"):
            brow_rot = -22
            brow_z = 0.082
        elif self.expression in ("worried", "shocked", "panicked"):
            brow_rot = 18
            brow_z = 0.112
        add_box(scene, f"{self.name}_BrowL", (0.068, 0.018, 0.016), (-0.072, ey + 0.008, brow_z), (0, brow_rot, 0), mat_ink, self.head)
        add_box(scene, f"{self.name}_BrowR", (0.068, 0.018, 0.016), (0.072, ey + 0.008, brow_z), (0, -brow_rot, 0), mat_ink, self.head)

        # Mouth (animated via scale_z when speaking)
        mouth_r = 0.046 if self.expression == "shocked" else 0.034
        mouth_sx = 1.25 if self.expression in ("happy", "neutral", "talk") else 0.85
        mouth_sz = 1.35 if self.expression == "shocked" else 0.45
        self.mouth = add_sphere(scene, f"{self.name}_Mouth", radius=mouth_r, location=(0, ey + 0.006, -0.068), scale=(mouth_sx, 0.32, mouth_sz), mat=mat_ink, parent=self.head, segs=14)

        # Emotion badges (sweat drop or shock spikes)
        if self.expression in ("worried", "panicked"):
            add_sphere(scene, f"{self.name}_Sweat", radius=0.038, location=(0.24, 0.02, 0.12), scale=(0.7, 0.5, 1.45), mat=mat_sweat, parent=self.head, segs=12)
        if self.expression == "shocked":
            for k, ang in enumerate((-38, 0, 38)):
                rad = math.radians(ang)
                add_box(scene, f"{self.name}_Shock{k}", (0.024, 0.024, 0.13), (math.sin(rad) * 0.34, 0.0, 0.25 + math.cos(rad) * 0.14), (0, ang, 0), mat_red, self.head)

        # Articulated Arms (shoulders -> elbows -> hands)
        self.arm_l_piv = bpy.data.objects.new(f"{self.name}_ArmL", None)
        self.arm_l_piv.location = (-0.04, 0, sh_z)
        self.arm_l_piv.parent = self.body_pivot
        scene.collection.objects.link(self.arm_l_piv)

        self.arm_r_piv = bpy.data.objects.new(f"{self.name}_ArmR", None)
        self.arm_r_piv.location = (0.04, 0, sh_z)
        self.arm_r_piv.parent = self.body_pivot
        scene.collection.objects.link(self.arm_r_piv)

        # Articulated Legs
        self.leg_l_piv = bpy.data.objects.new(f"{self.name}_LegL", None)
        self.leg_l_piv.location = (-0.04, 0, hip_z)
        self.leg_l_piv.parent = self.body_pivot
        scene.collection.objects.link(self.leg_l_piv)

        self.leg_r_piv = bpy.data.objects.new(f"{self.name}_LegR", None)
        self.leg_r_piv.location = (0.04, 0, hip_z)
        self.leg_r_piv.parent = self.body_pivot
        scene.collection.objects.link(self.leg_r_piv)

        # Build limb geometry according to pose
        if self.pose == "drive":
            # Hands forward gripping steering wheel!
            add_limb(scene, f"{self.name}_AL1", (0, 0, 0), (-0.18, 0.24, -0.06), r_limb, mat_ink, self.arm_l_piv)
            add_limb(scene, f"{self.name}_AL2", (-0.18, 0.24, -0.06), (-0.14, 0.44, 0.02), r_limb, mat_ink, self.arm_l_piv)
            add_limb(scene, f"{self.name}_AR1", (0, 0, 0), (0.18, 0.24, -0.06), r_limb, mat_ink, self.arm_r_piv)
            add_limb(scene, f"{self.name}_AR2", (0.18, 0.24, -0.06), (0.14, 0.44, 0.02), r_limb, mat_ink, self.arm_r_piv)
            # Steering wheel in front of hands
            bpy.ops.mesh.primitive_torus_add(major_radius=0.16, minor_radius=0.022, location=(0, 0.45, sh_z + 0.02), rotation=(math.radians(68), 0, 0))
            wheel = bpy.context.active_object
            wheel.name = f"{self.name}_Wheel"
            wheel.data.materials.append(make_pbr_mat(f"Mat_{self.name}_Wheel", "#1E293B", metallic=0.3, roughness=0.4))
            wheel.parent = self.body_pivot
            # Seated legs
            add_limb(scene, f"{self.name}_LL1", (0, 0, 0), (-0.09, 0.34, -0.06), r_limb, mat_ink, self.leg_l_piv)
            add_limb(scene, f"{self.name}_LL2", (-0.09, 0.34, -0.06), (-0.09, 0.42, -0.44), r_limb, mat_ink, self.leg_l_piv)
            add_limb(scene, f"{self.name}_LR1", (0, 0, 0), (0.09, 0.34, -0.06), r_limb, mat_ink, self.leg_r_piv)
            add_limb(scene, f"{self.name}_LR2", (0.09, 0.34, -0.06), (0.09, 0.42, -0.44), r_limb, mat_ink, self.leg_r_piv)
        elif self.pose == "sit_desk":
            add_limb(scene, f"{self.name}_AL1", (0, 0, 0), (-0.16, 0.16, -0.18), r_limb, mat_ink, self.arm_l_piv)
            add_limb(scene, f"{self.name}_AL2", (-0.16, 0.16, -0.18), (-0.10, 0.38, -0.16), r_limb, mat_ink, self.arm_l_piv)
            add_limb(scene, f"{self.name}_AR1", (0, 0, 0), (0.16, 0.16, -0.18), r_limb, mat_ink, self.arm_r_piv)
            add_limb(scene, f"{self.name}_AR2", (0.16, 0.16, -0.18), (0.10, 0.38, -0.16), r_limb, mat_ink, self.arm_r_piv)
            add_limb(scene, f"{self.name}_LL1", (0, 0, 0), (-0.10, 0.34, -0.04), r_limb, mat_ink, self.leg_l_piv)
            add_limb(scene, f"{self.name}_LL2", (-0.10, 0.34, -0.04), (-0.10, 0.36, -0.52), r_limb, mat_ink, self.leg_l_piv)
            add_limb(scene, f"{self.name}_LR1", (0, 0, 0), (0.10, 0.34, -0.04), r_limb, mat_ink, self.leg_r_piv)
            add_limb(scene, f"{self.name}_LR2", (0.10, 0.34, -0.04), (0.10, 0.36, -0.52), r_limb, mat_ink, self.leg_r_piv)
        else:
            # Standing / Walking / Pointing / Shocked / Thinking
            if self.pose == "point":
                add_limb(scene, f"{self.name}_AL1", (0, 0, 0), (-0.22, 0.04, -0.24), r_limb, mat_ink, self.arm_l_piv)
                add_limb(scene, f"{self.name}_AL2", (-0.22, 0.04, -0.24), (-0.24, 0.08, -0.46), r_limb, mat_ink, self.arm_l_piv)
                add_limb(scene, f"{self.name}_AR1", (0, 0, 0), (0.28, 0.22, 0.14), r_limb, mat_ink, self.arm_r_piv)
                add_limb(scene, f"{self.name}_AR2", (0.28, 0.22, 0.14), (0.50, 0.42, 0.26), r_limb, mat_ink, self.arm_r_piv)
            elif self.pose in ("shock", "panicked", "celebrate"):
                add_limb(scene, f"{self.name}_AL1", (0, 0, 0), (-0.26, 0.06, 0.12), r_limb, mat_ink, self.arm_l_piv)
                add_limb(scene, f"{self.name}_AL2", (-0.26, 0.06, 0.12), (-0.32, 0.12, 0.38), r_limb, mat_ink, self.arm_l_piv)
                add_limb(scene, f"{self.name}_AR1", (0, 0, 0), (0.26, 0.06, 0.12), r_limb, mat_ink, self.arm_r_piv)
                add_limb(scene, f"{self.name}_AR2", (0.26, 0.06, 0.12), (0.32, 0.12, 0.38), r_limb, mat_ink, self.arm_r_piv)
            elif self.pose == "think":
                add_limb(scene, f"{self.name}_AL1", (0, 0, 0), (-0.20, 0.12, -0.22), r_limb, mat_ink, self.arm_l_piv)
                add_limb(scene, f"{self.name}_AL2", (-0.20, 0.12, -0.22), (0.06, 0.18, -0.22), r_limb, mat_ink, self.arm_l_piv)
                add_limb(scene, f"{self.name}_AR1", (0, 0, 0), (0.22, 0.16, -0.10), r_limb, mat_ink, self.arm_r_piv)
                add_limb(scene, f"{self.name}_AR2", (0.22, 0.16, -0.10), (0.06, 0.14, 0.16), r_limb, mat_ink, self.arm_r_piv)
            else:  # talk / walk / run / idle
                add_limb(scene, f"{self.name}_AL1", (0, 0, 0), (-0.20, 0.08, -0.22), r_limb, mat_ink, self.arm_l_piv)
                add_limb(scene, f"{self.name}_AL2", (-0.20, 0.08, -0.22), (-0.22, 0.24, -0.16), r_limb, mat_ink, self.arm_l_piv)
                add_limb(scene, f"{self.name}_AR1", (0, 0, 0), (0.20, 0.08, -0.22), r_limb, mat_ink, self.arm_r_piv)
                add_limb(scene, f"{self.name}_AR2", (0.20, 0.08, -0.22), (0.22, 0.24, -0.16), r_limb, mat_ink, self.arm_r_piv)

            # Standing legs (feet touch z=0 cleanly)
            add_limb(scene, f"{self.name}_LL", (0, 0, 0), (-0.11, 0, -hip_z), r_limb, mat_ink, self.leg_l_piv)
            add_limb(scene, f"{self.name}_LR", (0, 0, 0), (0.11, 0, -hip_z), r_limb, mat_ink, self.leg_r_piv)

        # Optional Gaze Laser / Target Fixation Beam (3D dotted emissive line + target ring!)
        self.gaze_target = cfg.get("gaze_target")
        self.gaze_dots = []
        if self.gaze_target:
            gcol = cfg.get("gaze_color", "#EF4444")
            mat_gaze = make_pbr_mat(f"Mat_{self.name}_Gaze", gcol, roughness=0.2, emission=gcol, emission_strength=6.0)
            for d_i in range(14):
                dot = add_sphere(scene, f"{self.name}_GazeDot{d_i}", radius=0.055, location=(0, 0, 0), mat=mat_gaze, segs=10)
                self.gaze_dots.append(dot)
            # Target reticle ring at gaze destination
            gt = Vector(self.gaze_target)
            bpy.ops.mesh.primitive_torus_add(major_radius=0.55, minor_radius=0.045, location=gt)
            self.gaze_ring = bpy.context.active_object
            self.gaze_ring.name = f"{self.name}_GazeRing"
            self.gaze_ring.data.materials.append(mat_gaze)
        else:
            self.gaze_ring = None

    def update(self, t_sec, progress):
        # Move root smoothly from start_pos -> end_pos
        pos = self.start_pos.lerp(self.end_pos, progress)
        self.root.location = pos

        # Head yaw interpolation (e.g. turning head toward police car on shoulder!)
        yaw = self.head_yaw_deg + (self.head_yaw_end_deg - self.head_yaw_deg) * progress
        self.head.rotation_euler = (math.radians(math.sin(t_sec * 2.5) * 3.0), 0, math.radians(yaw))

        # Lip-sync mouth modulation when speaking
        if self.speaking and self.expression != "shocked":
            open_amt = 0.28 + 0.55 * abs(math.sin(t_sec * 11.5) * math.cos(t_sec * 4.3))
            self.mouth.scale.z = open_amt

        # Pose-specific organic animation
        if self.pose in ("walk", "run"):
            spd = 9.0 if self.pose == "run" else 5.5
            amp = 0.58 if self.pose == "run" else 0.38
            sw = math.sin(t_sec * spd) * amp
            self.leg_l_piv.rotation_euler = (sw, 0, 0)
            self.leg_r_piv.rotation_euler = (-sw, 0, 0)
            self.arm_l_piv.rotation_euler = (-sw * 0.8, 0, 0)
            self.arm_r_piv.rotation_euler = (sw * 0.8, 0, 0)
            self.body_pivot.location.z = abs(math.sin(t_sec * spd)) * 0.06
        elif self.pose == "drive":
            # Subtle road vibration + steering micro-turns
            self.body_pivot.location.z = math.sin(t_sec * 16.0) * 0.008
            self.arm_l_piv.rotation_euler = (0, math.sin(t_sec * 2.2) * 0.05, 0)
            self.arm_r_piv.rotation_euler = (0, -math.sin(t_sec * 2.2) * 0.05, 0)
        elif self.pose in ("shock", "panicked"):
            self.body_pivot.location.z = abs(math.sin(t_sec * 9.0)) * 0.09
            self.arm_l_piv.rotation_euler = (math.sin(t_sec * 12.0) * 0.22, 0, 0)
            self.arm_r_piv.rotation_euler = (-math.sin(t_sec * 12.0) * 0.22, 0, 0)
        else:
            # Talk / Point / Think subtle gesture & breathing
            self.body_pivot.location.z = math.sin(t_sec * 2.4) * 0.015
            self.arm_l_piv.rotation_euler = (math.sin(t_sec * 3.8) * 0.14, 0, 0)
            self.arm_r_piv.rotation_euler = (math.cos(t_sec * 4.4) * 0.18, 0, 0)

        # Update 3D dotted gaze laser beam
        if self.gaze_dots and self.gaze_target:
            bpy.context.view_layer.update()
            eye_world = self.head.matrix_world @ Vector((0, 0.12, 0.03))
            gt = Vector(self.gaze_target)
            n = len(self.gaze_dots)
            scroll = (t_sec * 1.4) % 1.0
            for idx, dot in enumerate(self.gaze_dots):
                u = ((idx + scroll) / n)
                dot.location = eye_world.lerp(gt, u)
            if self.gaze_ring:
                pulse = 1.0 + 0.16 * math.sin(t_sec * 7.0)
                self.gaze_ring.scale = (pulse, pulse, pulse)
                self.gaze_ring.rotation_euler = (math.radians(90), 0, t_sec * 1.5)


# ---------------------------------------------------------------------------
# Animated 3D Vehicles (Kenney GLB + Real Volumetric Headlights + Police Siren)
# ---------------------------------------------------------------------------

class AnimatedCar:
    def __init__(self, scene, lib, cfg, idx=0):
        self.cfg = cfg
        model = cfg.get("model", "suv-luxury.glb")
        self.name = cfg.get("name", f"Car_{idx}")
        self.start_pos = Vector(cfg.get("start_pos", [0, -15, 0]))
        self.end_pos = Vector(cfg.get("end_pos", [0, 25, 0]))
        self.drift_x = float(cfg.get("drift_x", 0.0))  # lateral target-fixation drift!
        self.drift_start_p = float(cfg.get("drift_start_p", 0.35))
        self.rot_z_deg = float(cfg.get("rot_z_deg", 0.0))
        self.is_police = ("police" in model.lower()) or bool(cfg.get("siren", False))
        self.headlights = bool(cfg.get("headlights", True))

        self.root = bpy.data.objects.new(self.name, None)
        self.root.empty_display_type = "PLAIN_AXES"
        self.root.location = Vector(self.start_pos)
        self.root.rotation_euler = Euler((0, 0, math.radians(self.rot_z_deg)), "XYZ")
        scene.collection.objects.link(self.root)

        # Spawn Kenney car-kit model rotated 180 deg in Z inside self.root so local +Y is car front!
        car_mesh_root = lib.spawn(scene, f"car-kit/{model}", f"{self.name}_Mesh", location=(0, 0, 0), rotation_deg=(0, 0, 180), target_height=float(cfg.get("height", 1.72)))
        if car_mesh_root:
            car_mesh_root.parent = self.root

        fwd = float(cfg.get("forward_sign", 1.0))

        # Real Spotlights for headlights + flush emissive lenses
        if self.headlights:
            mat_hl = make_pbr_mat(f"Mat_{self.name}_HL", "#FFF7D6", emission="#FFF7D6", emission_strength=18.0)
            for side, lx in (("L", -0.44), ("R", 0.44)):
                add_sphere(scene, f"{self.name}_HLLens_{side}", radius=0.075, location=(lx, 1.38 * fwd, 0.52), mat=mat_hl, parent=self.root, segs=12)
                sp_data = bpy.data.lights.new(f"{self.name}_Spot_{side}", type="SPOT")
                sp_data.energy = float(cfg.get("headlight_energy", 2600.0))
                sp_data.color = (1.0, 0.96, 0.86)
                sp_data.spot_size = math.radians(52)
                sp_data.spot_blend = 0.48
                sp_data.shadow_soft_size = 0.16
                sp = bpy.data.objects.new(f"{self.name}_Spot_{side}", sp_data)
                sp.location = (lx, 1.52 * fwd, 0.58)
                sp.rotation_euler = (math.radians(82 if fwd > 0 else -82), 0, 0)
                sp.parent = self.root
                scene.collection.objects.link(sp)

            # Red tail lights flush at rear (-Y)
            mat_tl = make_pbr_mat(f"Mat_{self.name}_TL", "#EF4444", emission="#FF1E1E", emission_strength=12.0)
            for side, lx in (("L", -0.44), ("R", 0.44)):
                add_sphere(scene, f"{self.name}_TLLens_{side}", radius=0.070, location=(lx, -1.38 * fwd, 0.54), mat=mat_tl, parent=self.root, segs=12)

        # Flashing Police Siren (Red + Blue emissive beacons + real Point Lights!)
        self.siren_r_light = None
        self.siren_b_light = None
        self.siren_r_mat = None
        self.siren_b_mat = None
        if self.is_police:
            self.siren_r_mat = make_pbr_mat(f"Mat_{self.name}_SirR", "#EF4444", emission="#FF1E1E", emission_strength=28.0)
            self.siren_b_mat = make_pbr_mat(f"Mat_{self.name}_SirB", "#3B82F6", emission="#1D7CFF", emission_strength=28.0)
            add_box(scene, f"{self.name}_BarR", (0.28, 0.16, 0.10), (-0.22, 0.0, 1.72), (0, 0, 0), self.siren_r_mat, self.root)
            add_box(scene, f"{self.name}_BarB", (0.28, 0.16, 0.10), (0.22, 0.0, 1.72), (0, 0, 0), self.siren_b_mat, self.root)

            lr = bpy.data.lights.new(f"{self.name}_PtR", type="POINT")
            lr.color = (1.0, 0.10, 0.10)
            lr.energy = 1400.0
            lr.shadow_soft_size = 0.25
            self.siren_r_light = bpy.data.objects.new(f"{self.name}_PtR", lr)
            self.siren_r_light.location = (-0.24, 0.0, 1.95)
            self.siren_r_light.parent = self.root
            scene.collection.objects.link(self.siren_r_light)

            lb = bpy.data.lights.new(f"{self.name}_PtB", type="POINT")
            lb.color = (0.10, 0.45, 1.0)
            lb.energy = 1400.0
            lb.shadow_soft_size = 0.25
            self.siren_b_light = bpy.data.objects.new(f"{self.name}_PtB", lb)
            self.siren_b_light.location = (0.24, 0.0, 1.95)
            self.siren_b_light.parent = self.root
            scene.collection.objects.link(self.siren_b_light)

        # Optional Stickman driver seated visibly right above/inside cabin!
        self.driver = None
        if cfg.get("driver"):
            dcfg = dict(cfg["driver"])
            dcfg.setdefault("pose", "drive")
            dcfg.setdefault("pos", [0, 0, 0])
            dcfg.setdefault("scale", 0.78)
            self.driver = Stickman3D(scene, dcfg, idx=90 + idx)
            self.driver.root.parent = self.root
            # Sit slightly raised so expressive 2D stickman head & wheel read crystal-clear!
            self.driver.root.location = Vector(dcfg.get("local_offset", [-0.30, 0.08, 0.62]))
            self.driver.start_pos = self.driver.root.location.copy()
            self.driver.end_pos = self.driver.root.location.copy()

    def update(self, t_sec, progress):
        pos = self.start_pos.lerp(self.end_pos, progress)
        yaw_extra = 0.0
        if abs(self.drift_x) > 0.01 and progress > self.drift_start_p:
            u = (progress - self.drift_start_p) / max(0.01, 1.0 - self.drift_start_p)
            # Smooth ease-in-out S-curve lateral drift
            s = u * u * (3.0 - 2.0 * u)
            pos.x += self.drift_x * s
            # Slight yaw angle during lateral drift
            ds = 6.0 * u * (1.0 - u)
            yaw_extra = -math.degrees(math.atan2(self.drift_x * ds, 22.0))
        self.root.location = pos
        self.root.rotation_euler = (0, 0, math.radians(self.rot_z_deg + yaw_extra))

        if self.is_police and self.siren_r_light and self.siren_b_light:
            phase = int(t_sec * 7.5) % 2
            self.siren_r_light.data.energy = 1800.0 if phase == 0 else 80.0
            self.siren_b_light.data.energy = 1800.0 if phase == 1 else 80.0
            bsdf_r = next(n for n in self.siren_r_mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
            bsdf_b = next(n for n in self.siren_b_mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
            bsdf_r.inputs["Emission Strength"].default_value = 34.0 if phase == 0 else 2.0
            bsdf_b.inputs["Emission Strength"].default_value = 34.0 if phase == 1 else 2.0

        if self.driver:
            self.driver.update(t_sec, progress)


# ---------------------------------------------------------------------------
# 5 Full 3D Environments (Highway, Suburban, City Finance, Room, Studio)
# ---------------------------------------------------------------------------

def build_environment(scene, lib, env_type="highway", time_of_day="night", weather="clear", seed=42):
    rng = random.Random(seed)
    is_night = "night" in time_of_day
    is_wet = weather == "rain"
    rain_drops = []

    if env_type == "highway":
        # Lush grass terrain flanking highway
        mat_grass = make_grass_mat(night=is_night)
        bpy.ops.mesh.primitive_plane_add(size=240.0, location=(0, 20, -0.04))
        ground = bpy.context.active_object
        ground.name = "Ground_Terrain"
        ground.data.materials.append(mat_grass)

        # Asphalt 3-lane highway + shoulders (14m wide x 240m long)
        mat_road = make_asphalt_mat(wet=is_wet)
        add_box(scene, "Highway_Asphalt", (14.5, 240.0, 0.08), (0, 20, -0.02), (0, 0, 0), mat_road)

        # Road markings (double yellow center + white dashed lanes + solid edges)
        mat_yel = make_pbr_mat("Mat_LineYellow", "#F59E0B", roughness=0.55, emission="#F59E0B", emission_strength=0.15 if is_night else 0.0)
        mat_wht = make_pbr_mat("Mat_LineWhite", "#E2E8F0", roughness=0.55, emission="#E2E8F0", emission_strength=0.12 if is_night else 0.0)
        add_box(scene, "Line_CenterL", (0.14, 240.0, 0.01), (-0.18, 20, 0.026), (0, 0, 0), mat_yel)
        add_box(scene, "Line_CenterR", (0.14, 240.0, 0.01), (0.18, 20, 0.026), (0, 0, 0), mat_yel)
        add_box(scene, "Line_EdgeL", (0.16, 240.0, 0.01), (-6.6, 20, 0.026), (0, 0, 0), mat_wht)
        add_box(scene, "Line_EdgeR", (0.16, 240.0, 0.01), (6.6, 20, 0.026), (0, 0, 0), mat_wht)
        for y in range(-70, 125, 8):
            add_box(scene, f"Dash_L_{y}", (0.14, 3.2, 0.01), (-3.3, y, 0.026), (0, 0, 0), mat_wht)
            add_box(scene, f"Dash_R_{y}", (0.14, 3.2, 0.01), (3.3, y, 0.026), (0, 0, 0), mat_wht)

        # Metallic guardrails on both shoulders
        mat_rail = make_pbr_mat("Mat_Guardrail", "#94A3B8", metallic=0.75, roughness=0.35)
        add_box(scene, "Rail_L", (0.14, 220.0, 0.32), (-7.7, 20, 0.62), (0, 0, 0), mat_rail)
        add_box(scene, "Rail_R", (0.14, 220.0, 0.32), (7.7, 20, 0.62), (0, 0, 0), mat_rail)

        # Highway streetlamps every 22m with warm emissive glow + real Point lights
        mat_bulb = make_pbr_mat("Mat_LampBulb", "#FFE4B5", emission="#FFCA7A", emission_strength=18.0 if is_night else 0.5)
        for y in range(-44, 110, 22):
            for side, sx, rotz in (("L", -8.2, 90), ("R", 8.2, -90)):
                lib.spawn(scene, "city-kit-roads/light-curved.glb", f"Lamp_{side}_{y}", location=(sx, y, 0), rotation_deg=(0, 0, rotz), target_height=7.5)
                if is_night:
                    add_sphere(scene, f"Bulb_{side}_{y}", radius=0.18, location=(sx * 0.78, y, 7.1), mat=mat_bulb, segs=8)
                    lt = bpy.data.lights.new(f"StreetLt_{side}_{y}", type="POINT")
                    lt.color = (1.0, 0.80, 0.52)
                    lt.energy = 1100.0
                    lt.shadow_soft_size = 0.6
                    lo = bpy.data.objects.new(f"StreetLt_{side}_{y}", lt)
                    lo.location = (sx * 0.72, y, 6.7)
                    scene.collection.objects.link(lo)

        # Overhead highway gantry sign in mid-distance
        lib.spawn(scene, "city-kit-roads/sign-highway-wide.glb", "HighwaySign", location=(0, 48, 0), rotation_deg=(0, 0, 0), target_height=8.2)

        # Dense layered pine/oak forest + rocks + grass tufts flanking both sides!
        tree_models = [
            "nature-kit/tree_pineDefaultA.glb",
            "nature-kit/tree_pineDefaultB.glb",
            "nature-kit/tree_pineRoundA.glb",
            "nature-kit/tree_pineRoundB.glb",
            "nature-kit/tree_detailed_dark.glb" if is_night else "nature-kit/tree_detailed.glb",
            "nature-kit/tree_oak_dark.glb" if is_night else "nature-kit/tree_oak.glb",
        ]
        for i in range(95):
            side = -1 if (i % 2 == 0) else 1
            x = side * rng.uniform(10.5, 36.0)
            y = rng.uniform(-55.0, 120.0)
            h = rng.uniform(5.5, 11.5)
            lib.spawn(scene, rng.choice(tree_models), f"Tree_{i}", location=(x, y, -0.05), rotation_deg=(0, 0, rng.uniform(0, 360)), target_height=h)

        for i in range(42):
            side = -1 if (i % 2 == 0) else 1
            x = side * rng.uniform(8.8, 20.0)
            y = rng.uniform(-35.0, 95.0)
            mdl = rng.choice(["nature-kit/plant_bushLarge.glb", "nature-kit/plant_bushDetailed.glb", "nature-kit/rock_largeA.glb", "nature-kit/rock_largeC.glb", "nature-kit/grass_large.glb"])
            lib.spawn(scene, mdl, f"Foliage_{i}", location=(x, y, -0.03), rotation_deg=(0, 0, rng.uniform(0, 360)), target_height=rng.uniform(0.8, 2.1))

    elif env_type == "city_finance":
        mat_road = make_asphalt_mat(wet=is_wet or is_night)
        add_box(scene, "Ave_Asphalt", (12.0, 180.0, 0.08), (0, 20, -0.02), (0, 0, 0), mat_road)
        mat_walk = make_pbr_mat("Mat_Sidewalk", "#64748B", roughness=0.72)
        add_box(scene, "Walk_L", (14.0, 180.0, 0.22), (-13.0, 20, 0.06), (0, 0, 0), mat_walk)
        add_box(scene, "Walk_R", (14.0, 180.0, 0.22), (13.0, 20, 0.06), (0, 0, 0), mat_walk)
        mat_wht = make_pbr_mat("Mat_Dash", "#E2E8F0", roughness=0.5)
        for y in range(-40, 100, 7):
            add_box(scene, f"CityDash_{y}", (0.16, 3.0, 0.01), (0, y, 0.026), (0, 0, 0), mat_wht)

        skyscrapers = [
            "city-kit-commercial/building-skyscraper-a.glb",
            "city-kit-commercial/building-skyscraper-b.glb",
            "city-kit-commercial/building-skyscraper-c.glb",
            "city-kit-commercial/building-skyscraper-d.glb",
            "city-kit-commercial/building-skyscraper-e.glb",
            "city-kit-commercial/building-a.glb",
            "city-kit-commercial/building-d.glb",
            "city-kit-commercial/building-g.glb",
            "city-kit-commercial/building-k.glb",
        ]
        for idx, y in enumerate(range(-30, 96, 13)):
            for side, sx, rotz in (("L", -13.5, 90), ("R", 13.5, -90)):
                mdl = skyscrapers[(idx * 2 + (0 if side == "L" else 1)) % len(skyscrapers)]
                h = rng.uniform(14.0, 28.0) if "skyscraper" in mdl else rng.uniform(9.0, 15.0)
                lib.spawn(scene, mdl, f"Bldg_{side}_{y}", location=(sx, y, 0.16), rotation_deg=(0, 0, rotz), target_height=h)

        # Warm urban streetlights
        for y in range(-25, 85, 20):
            for side, sx, rotz in (("L", -6.5, 90), ("R", 6.5, -90)):
                lib.spawn(scene, "city-kit-roads/light-square.glb", f"CLamp_{side}_{y}", location=(sx, y, 0.16), rotation_deg=(0, 0, rotz), target_height=6.2)
                if is_night:
                    lt = bpy.data.lights.new(f"CityLt_{side}_{y}", type="POINT")
                    lt.color = (1.0, 0.84, 0.58)
                    lt.energy = 1200.0
                    lo = bpy.data.objects.new(f"CityLt_{side}_{y}", lt)
                    lo.location = (sx * 0.85, y, 5.8)
                    scene.collection.objects.link(lo)

    elif env_type == "suburban":
        mat_grass = make_grass_mat(night=is_night)
        bpy.ops.mesh.primitive_plane_add(size=180.0, location=(0, 15, -0.04))
        bpy.context.active_object.data.materials.append(mat_grass)
        mat_road = make_asphalt_mat(wet=is_wet)
        add_box(scene, "Sub_Road", (9.0, 160.0, 0.08), (0, 15, -0.02), (0, 0, 0), mat_road)
        houses = [f"city-kit-suburban/building-type-{c}.glb" for c in "abcdefghijklm"]
        for i, y in enumerate(range(-30, 85, 14)):
            for side, sx, rotz in (("L", -12.5, 90), ("R", 12.5, -90)):
                lib.spawn(scene, houses[(i * 3 + (0 if side == "L" else 1)) % len(houses)], f"House_{side}_{y}", location=(sx, y, 0), rotation_deg=(0, 0, rotz), target_height=rng.uniform(5.2, 6.8))
                lib.spawn(scene, "city-kit-suburban/tree-large.glb", f"SubTree_{side}_{y}", location=(sx * 0.68, y + 5.0, 0), rotation_deg=(0, 0, rng.uniform(0, 360)), target_height=rng.uniform(4.2, 5.8))

    elif env_type == "room_interior":
        mat_wood = make_wood_mat()
        mat_wall = make_pbr_mat("Mat_Wall", "#1E293B" if is_night else "#E2E8F0", roughness=0.82)
        add_box(scene, "Floor", (10.0, 10.0, 0.1), (0, 0, -0.05), (0, 0, 0), mat_wood)
        add_box(scene, "Wall_Back", (10.0, 0.15, 4.2), (0, 4.5, 2.1), (0, 0, 0), mat_wall)
        add_box(scene, "Wall_Left", (0.15, 10.0, 4.2), (-4.5, 0, 2.1), (0, 0, 0), mat_wall)
        add_box(scene, "Wall_Right", (0.15, 10.0, 4.2), (4.5, 0, 2.1), (0, 0, 0), mat_wall)

        # Cozy room furniture from furniture-kit
        lib.spawn(scene, "furniture-kit/desk.glb", "Desk", location=(0.0, 2.6, 0), rotation_deg=(0, 0, 180), target_height=0.82)
        lib.spawn(scene, "furniture-kit/chairDesk.glb", "Chair", location=(0.0, 1.85, 0), rotation_deg=(0, 0, 0), target_height=0.95)
        lib.spawn(scene, "furniture-kit/laptop.glb", "Laptop", location=(0.0, 2.65, 0.82), rotation_deg=(0, 0, 180), target_height=0.30)
        lib.spawn(scene, "furniture-kit/bedDouble.glb", "Bed", location=(-2.7, 2.4, 0), rotation_deg=(0, 0, 90), target_height=0.85)
        lib.spawn(scene, "furniture-kit/bookcaseOpen.glb", "Bookcase", location=(2.8, 3.7, 0), rotation_deg=(0, 0, 180), target_height=2.1)
        lib.spawn(scene, "furniture-kit/lampRoundFloor.glb", "FloorLamp", location=(2.2, 2.6, 0), rotation_deg=(0, 0, 0), target_height=1.75)

        # Warm key lamp light + cool window fill
        kl = bpy.data.lights.new("RoomKey", type="AREA")
        kl.energy = 260.0
        kl.size = 1.6
        kl.color = (1.0, 0.86, 0.68)
        ko = bpy.data.objects.new("RoomKey", kl)
        ko.location = (1.8, 1.2, 2.6)
        ko.rotation_euler = (math.radians(38), 0, math.radians(28))
        scene.collection.objects.link(ko)

        fl = bpy.data.lights.new("RoomFill", type="AREA")
        fl.energy = 110.0
        fl.size = 2.4
        fl.color = (0.55, 0.75, 1.0)
        fo = bpy.data.objects.new("RoomFill", fl)
        fo.location = (-2.6, -1.5, 2.2)
        fo.rotation_euler = (math.radians(52), 0, math.radians(-42))
        scene.collection.objects.link(fo)

    else:  # studio
        mat_floor = make_pbr_mat("Mat_StudioFloor", "#0F172A" if time_of_day == "studio_dark" else "#E2E8F0", metallic=0.05, roughness=0.28)
        bpy.ops.mesh.primitive_plane_add(size=80.0, location=(0, 0, 0))
        bpy.context.active_object.data.materials.append(mat_floor)

        # Professional 3-point studio lighting
        for lname, energy, col, loc, rot, sz in (
            ("KeyLight", 900.0, (1.0, 0.94, 0.86), (4.5, -5.0, 5.5), (52, 0, 38), 3.0),
            ("FillLight", 320.0, (0.68, 0.82, 1.0), (-5.5, -3.5, 3.8), (62, 0, -52), 4.0),
            ("RimLight", 650.0, (0.35, 0.72, 1.0), (0.0, 6.0, 4.5), (-55, 0, 0), 2.5),
        ):
            ld = bpy.data.lights.new(lname, type="AREA")
            ld.energy = energy
            ld.color = col
            ld.size = sz
            lo = bpy.data.objects.new(lname, ld)
            lo.location = loc
            lo.rotation_euler = tuple(math.radians(a) for a in rot)
            scene.collection.objects.link(lo)

    # 3D Rain streaks if weather == "rain"
    if weather == "rain":
        mat_rain = make_pbr_mat("Mat_Rain", "#CBD5E1", roughness=0.1, emission="#94A3B8", emission_strength=0.9, alpha=0.55)
        for r_i in range(110):
            rx = rng.uniform(-11.0, 11.0)
            ry = rng.uniform(-18.0, 48.0)
            rz = rng.uniform(0.5, 11.0)
            drop = add_cylinder(scene, f"Rain_{r_i}", radius=0.010, depth=0.65, location=(rx, ry, rz), rotation_deg=(7, 0, 0), mat=mat_rain, verts=6)
            rain_drops.append((drop, rx, ry, rz, rng.uniform(11.0, 16.0)))

    return rain_drops


# ---------------------------------------------------------------------------
# Special 3D Motion Props (Arrows, Finance Bars, Custom GLBs, Emissive Signs)
# ---------------------------------------------------------------------------

def build_custom_props(scene, lib, props_cfg):
    animated = []
    for idx, p in enumerate(props_cfg or []):
        ptype = p.get("type", "glb")
        if ptype == "glb":
            ob = lib.spawn(
                scene,
                p["model"],
                p.get("name", f"Prop_{idx}"),
                location=p.get("pos", [0, 0, 0]),
                rotation_deg=p.get("rot_deg", [0, 0, 0]),
                target_height=p.get("height", 1.5),
            )
            if ob and p.get("spin_dps"):
                animated.append(("spin", ob, float(p["spin_dps"])))
        elif ptype == "road_arrow":
            # Glowing 3D curved/straight arrow floating slightly above asphalt
            col = p.get("color", "#EF4444")
            mat = make_pbr_mat(f"Mat_Arrow_{idx}", col, roughness=0.2, emission=col, emission_strength=5.5)
            pts = [Vector(pt) for pt in p.get("points", [[0, 0, 0.25], [2.5, 12, 0.25]])]
            segs = []
            for s_i in range(len(pts) - 1):
                seg = add_limb(scene, f"ArrowSeg_{idx}_{s_i}", pts[s_i], pts[s_i + 1], float(p.get("radius", 0.22)), mat, None)
                if seg:
                    segs.append(seg)
            # Arrowhead cone at last point
            if len(pts) >= 2:
                d = (pts[-1] - pts[-2]).normalized()
                bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=float(p.get("head_r", 0.58)), depth=1.1, location=pts[-1] + d * 0.45)
                cone = bpy.context.active_object
                cone.rotation_mode = "QUATERNION"
                cone.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d)
                cone.data.materials.append(mat)
                segs.append(cone)
            animated.append(("pulse_emissive", mat, 5.5))
        elif ptype == "finance_bars":
            # Animated rising/falling 3D metallic financial bars (Capital Mindset / StickLogic)
            vals = p.get("values", [0.8, 1.4, 2.2, 3.6, 5.2])
            base_pos = Vector(p.get("pos", [0, 0, 0]))
            spacing = float(p.get("spacing", 1.15))
            col = p.get("color", "#10B981")
            mat_bar = make_pbr_mat(f"Mat_FinBar_{idx}", col, metallic=0.65, roughness=0.22, coat=0.5, emission=col, emission_strength=1.2)
            start_x = base_pos.x - (len(vals) - 1) * spacing * 0.5
            bars = []
            for b_i, val in enumerate(vals):
                bar = add_box(scene, f"FinBar_{idx}_{b_i}", (0.72, 0.72, 1.0), (start_x + b_i * spacing, base_pos.y, base_pos.z + 0.5), (0, 0, 0), mat_bar)
                bars.append((bar, float(val), base_pos.z))
            animated.append(("grow_bars", bars, 0.0))
        elif ptype == "spotlight_cone":
            # Soft glowing ring highlight around an object/car on the ground
            col = p.get("color", "#EF4444")
            mat = make_pbr_mat(f"Mat_Ring_{idx}", col, roughness=0.2, emission=col, emission_strength=6.5)
            bpy.ops.mesh.primitive_torus_add(major_radius=float(p.get("radius", 2.4)), minor_radius=0.10, location=p.get("pos", [0, 0, 0.14]))
            ring = bpy.context.active_object
            ring.data.materials.append(mat)
            animated.append(("pulse_scale", ring, 1.0))
    return animated


# ---------------------------------------------------------------------------
# Camera Rig (Smooth Tracking + Keyframes + Real DOF)
# ---------------------------------------------------------------------------

def setup_camera(scene, cam_cfg):
    cam_data = bpy.data.cameras.new("MainCamera")
    cam_data.lens = float(cam_cfg.get("lens_mm", 32.0))
    cam_data.clip_start = 0.1
    cam_data.clip_end = 450.0
    if cam_cfg.get("dof_fstop"):
        cam_data.dof.use_dof = True
        cam_data.dof.aperture_fstop = float(cam_cfg["dof_fstop"])
        cam_data.dof.focus_distance = float(cam_cfg.get("focus_distance", 10.0))

    cam_obj = bpy.data.objects.new("MainCamera", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj
    return cam_obj


def point_camera_at(cam_obj, pos, target, roll_deg=0.0):
    cam_obj.location = Vector(pos)
    direction = Vector(target) - Vector(pos)
    if direction.length < 1e-4:
        direction = Vector((0, 1, 0))
    rot_quat = direction.to_track_quat("-Z", "Y")
    eul = rot_quat.to_euler("XYZ")
    if abs(roll_deg) > 1e-3:
        eul.rotate_axis("Z", math.radians(roll_deg))
    cam_obj.rotation_euler = eul


# ---------------------------------------------------------------------------
# Main Multi-Shot Director Loop
# ---------------------------------------------------------------------------

def render_storyboard(spec, out_dir):
    t_start = time.time()
    aspect = spec.get("aspect", "9:16")
    if aspect == "16:9":
        w, h = int(spec.get("width", 1280)), int(spec.get("height", 720))
    else:
        w, h = int(spec.get("width", 720)), int(spec.get("height", 1280))
    fps = int(spec.get("fps", 24))
    samples = int(spec.get("samples", 24))
    preview_only = bool(spec.get("preview_only", False))
    shots = spec.get("shots", [])

    frames_dir = os.path.join(out_dir, "frames")
    os.makedirs(frames_dir, exist_ok=True)

    global_frame = 1
    backend_used = "UNKNOWN"
    shot_stats = []

    for s_idx, shot in enumerate(shots):
        s_t0 = time.time()
        bpy.ops.wm.read_factory_settings(use_empty=True)
        scene = bpy.context.scene
        backend_used = configure_render(scene, w, h, fps, samples=samples)

        env_type = shot.get("environment", "highway")
        tod = shot.get("time_of_day", "night")
        weather = shot.get("weather", "clear")
        setup_world(scene, time_of_day=tod, weather=weather)

        lib = AssetLibrary()
        rain_drops = build_environment(scene, lib, env_type=env_type, time_of_day=tod, weather=weather, seed=100 + s_idx)

        cars = [AnimatedCar(scene, lib, c, idx=i) for i, c in enumerate(shot.get("cars", []))]
        stickmen = [Stickman3D(scene, st, idx=i) for i, st in enumerate(shot.get("stickmen", []))]
        anim_props = build_custom_props(scene, lib, shot.get("props", []))

        cam_cfg = shot.get("camera", {})
        cam = setup_camera(scene, cam_cfg)
        c_start = Vector(cam_cfg.get("start_pos", [0, -10, 3.2]))
        c_end = Vector(cam_cfg.get("end_pos", cam_cfg.get("start_pos", [0, -6, 3.2])))
        t_start_v = Vector(cam_cfg.get("start_target", [0, 8, 1.4]))
        t_end_v = Vector(cam_cfg.get("end_target", cam_cfg.get("start_target", [0, 12, 1.4])))
        follow_car_idx = cam_cfg.get("follow_car")
        follow_offset = Vector(cam_cfg.get("follow_offset", [0, -7.5, 3.0]))
        follow_look_offset = Vector(cam_cfg.get("follow_look_offset", [0, 6.0, 1.0]))
        shake_amt = float(cam_cfg.get("shake", 0.0))

        dur_s = float(shot.get("duration_s", 4.0))
        n_frames = max(1, int(round(dur_s * fps)))

        if preview_only:
            # Render 1 crisp keyframe at 55% of the shot for instant visual QA
            frame_indices = [max(0, int(n_frames * 0.55))]
        else:
            frame_indices = list(range(n_frames))

        for f_i in frame_indices:
            p = f_i / max(1, n_frames - 1) if n_frames > 1 else 0.5
            t_sec = f_i / float(fps)

            for car in cars:
                car.update(t_sec, p)
            for st in stickmen:
                st.update(t_sec, p)

            # Update rain drop fall
            for drop, rx, ry, rz0, spd in rain_drops:
                z = (rz0 - t_sec * spd) % 11.0
                drop.location = (rx, ry, z + 0.3)

            # Update animated props
            for kind, obj, val in anim_props:
                if kind == "spin":
                    obj.rotation_euler.z = math.radians(t_sec * val)
                elif kind == "pulse_scale":
                    sc = 1.0 + 0.14 * math.sin(t_sec * 6.5)
                    obj.scale = (sc, sc, 1.0)
                elif kind == "pulse_emissive":
                    bsdf = next(n for n in obj.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
                    bsdf.inputs["Emission Strength"].default_value = val * (0.75 + 0.35 * math.sin(t_sec * 6.0))
                elif kind == "grow_bars":
                    for b_i, (bar, target_h, bz) in enumerate(obj):
                        delay = b_i * 0.12
                        u = min(1.0, max(0.02, (p - delay) / max(0.25, 0.55)))
                        eased = 1.0 - (1.0 - u) ** 3
                        h_cur = max(0.08, target_h * eased)
                        bar.scale.z = h_cur
                        bar.location.z = bz + h_cur * 0.5

            # Update camera position & target
            if follow_car_idx is not None and 0 <= int(follow_car_idx) < len(cars):
                car_pos = cars[int(follow_car_idx)].root.location
                cpos = car_pos + follow_offset
                ctgt = car_pos + follow_look_offset
            else:
                # Smoothstep ease for cinematic camera glide
                ep = p * p * (3.0 - 2.0 * p) if cam_cfg.get("ease", True) else p
                cpos = c_start.lerp(c_end, ep)
                ctgt = t_start_v.lerp(t_end_v, ep)

            if shake_amt > 0:
                cpos = cpos + Vector((
                    math.sin(t_sec * 17.3) * shake_amt,
                    math.cos(t_sec * 13.7) * shake_amt * 0.5,
                    math.sin(t_sec * 21.1) * shake_amt,
                ))

            point_camera_at(cam, cpos, ctgt, roll_deg=float(cam_cfg.get("roll_deg", 0.0)))
            if cam.data.dof.use_dof:
                cam.data.dof.focus_distance = max(1.0, (ctgt - cpos).length)

            if preview_only:
                scene.render.image_settings.file_format = "PNG"
                scene.render.filepath = os.path.join(out_dir, f"shot_{s_idx:02d}_preview.png")
            else:
                scene.render.filepath = os.path.join(frames_dir, f"frame_{global_frame:05d}.jpg")
                global_frame += 1

            bpy.ops.render.render(write_still=True)

        shot_stats.append({
            "shot": s_idx,
            "env": env_type,
            "frames_rendered": len(frame_indices),
            "elapsed_s": round(time.time() - s_t0, 2),
        })
        print(f"[SHOT {s_idx}] env={env_type} frames={len(frame_indices)} time={shot_stats[-1]['elapsed_s']}s", flush=True)

    meta = {
        "backend": backend_used,
        "width": w,
        "height": h,
        "fps": fps,
        "samples": samples,
        "total_frames": global_frame - 1 if not preview_only else len(shots),
        "total_render_s": round(time.time() - t_start, 2),
        "shots": shot_stats,
    }
    with open(os.path.join(out_dir, "result.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)
    print(f"[DONE] {json.dumps(meta)}", flush=True)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    with open(args.spec, "r", encoding="utf-8") as f:
        spec = json.load(f)
    render_storyboard(spec, args.out)


if __name__ == "__main__":
    main()
