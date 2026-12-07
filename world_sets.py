"""10 Full 3D Cinema Sets + Plan B Multi-Channel Animated Props (StickLogic, Capital Mindset, Mundo Curioso 3D, Bumpers)."""

import math
import os
import random
import bpy
from mathutils import Euler, Matrix, Vector

from mat_utils import (
    add_box,
    add_cylinder,
    add_limb,
    add_sphere,
    add_text_3d,
    make_asphalt_mat,
    make_dollar_mat,
    make_glass_mat,
    make_grass_mat,
    make_pbr_mat,
    make_water_mat,
    make_wood_mat,
)

ASSETS_DIR = os.environ.get("ASSETS_DIR", "/app/assets/3d_packs")


class AssetLibrary:
    def __init__(self):
        self.templates = {}

    def _resolve_path(self, asset_ref):
        if "/" in asset_ref:
            p = os.path.join(ASSETS_DIR, asset_ref)
            if os.path.exists(p):
                return p
        bn = asset_ref if asset_ref.endswith(".glb") else f"{asset_ref}.glb"
        for kit in (
            "car-kit",
            "nature-kit",
            "city-kit-roads",
            "city-kit-suburban",
            "city-kit-commercial",
            "furniture-kit",
            "city-kit-industrial",
            "space-kit",
            "food-kit",
            "survival-kit",
            "building-kit",
            "retro-urban-kit",
        ):
            p = os.path.join(ASSETS_DIR, kit, bn)
            if os.path.exists(p):
                return p
        return None

    def _load_template(self, asset_ref):
        if asset_ref in self.templates:
            return self.templates[asset_ref]
        path = self._resolve_path(asset_ref)
        if not path:
            self.templates[asset_ref] = []
            return []

        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=path)
        bpy.context.view_layer.update()
        added = [o for o in bpy.data.objects if o not in before]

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
        shift = Matrix.Translation((-cx, -cy, -cz))
        normalized = [(md, shift @ mw) for (md, mw) in mesh_entries]

        for o in added:
            bpy.data.objects.remove(o, do_unlink=True)

        tpl = {"meshes": normalized, "size": size_xyz}
        self.templates[asset_ref] = tpl
        return tpl

    def spawn(self, scene, asset_ref, name, location=(0, 0, 0), rotation_deg=(0, 0, 0), scale=1.0, target_height=None, parent=None):
        tpl = self._load_template(asset_ref)
        if not tpl or not tpl["meshes"]:
            return None
        root = bpy.data.objects.new(name, None)
        root.location = Vector(location)
        root.rotation_euler = Euler(tuple(math.radians(a) for a in rotation_deg), "XYZ")
        if target_height is not None:
            s = target_height / max(0.05, tpl["size"][2])
            root.scale = (s, s, s)
        elif isinstance(scale, (int, float)):
            root.scale = (scale, scale, scale)
        else:
            root.scale = tuple(scale)
        if parent:
            root.parent = parent
        scene.collection.objects.link(root)

        for idx, (md, lmat) in enumerate(tpl["meshes"]):
            obj = bpy.data.objects.new(f"{name}_m{idx}", md)
            obj.parent = root
            obj.matrix_parent_inverse.identity()
            obj.matrix_basis = lmat
            scene.collection.objects.link(obj)
        return root


def setup_world_sky(scene, time_of_day="day", weather="clear"):
    # Upgrade ALL 30 worlds to real 360-degree Photographic Poly Haven HDRIs (falls back safely if missing!)
    try:
        from pbr_library import apply_hdri_sky, HDRI_DIR
        hdri_map = {
            "day": ("kloofendal_48d_partly_cloudy_puresky", 1.15, -0.10, 3.4, (1.0, 0.96, 0.90), (42, 14, -35)),
            "sunset": ("kiara_1_dawn", 1.25, 0.05, 3.2, (1.0, 0.72, 0.42), (72, 10, -45)),
            "golden_hour": ("kiara_1_dawn", 1.25, 0.05, 3.2, (1.0, 0.72, 0.42), (72, 10, -45)),
            "night": ("rogland_clear_night", 1.35, 0.25, 0.85, (0.58, 0.74, 1.0), (48, 10, -42)),
            "rain_night": ("rogland_clear_night", 1.30, 0.25, 0.75, (0.55, 0.72, 1.0), (48, 10, -42)),
        }
        h_name, h_str, h_exp, s_en, s_col, s_rot = hdri_map.get(
            time_of_day, ("studio_small_09", 0.85, 0.05, 0.0, (1, 1, 1), (45, 0, 0))
        )
        if os.path.exists(os.path.join(HDRI_DIR, f"{h_name}.hdr")):
            apply_hdri_sky(
                scene,
                hdri_name=h_name,
                strength=h_str,
                exposure=h_exp,
                add_sun=(s_en > 0),
                sun_energy=s_en,
                sun_color=s_col,
                sun_rot_deg=s_rot,
                mist_color=(0.58, 0.70, 0.92) if weather in ("rain", "fog") else None,
            )
            return
    except Exception:
        pass

    world = bpy.data.worlds.new("World_V2")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nodes, links = nt.nodes, nt.links
    nodes.clear()
    out = nodes.new("ShaderNodeOutputWorld")
    bg = nodes.new("ShaderNodeBackground")

    if time_of_day == "day":
        # Dale-style crisp saturated blue sky gradient + bright crisp Sun!
        tc = nodes.new("ShaderNodeTexCoord")
        sep = nodes.new("ShaderNodeSeparateXYZ")
        ramp = nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.0
        ramp.color_ramp.elements[0].color = (0.36, 0.68, 1.0, 1.0)
        ramp.color_ramp.elements[1].position = 0.55
        ramp.color_ramp.elements[1].color = (0.04, 0.24, 0.85, 1.0)
        links.new(tc.outputs["Generated"], sep.inputs["Vector"])
        links.new(sep.outputs["Z"], ramp.inputs["Fac"])
        links.new(ramp.outputs["Color"], bg.inputs["Color"])
        bg.inputs["Strength"].default_value = 1.15
        links.new(bg.outputs["Background"], out.inputs["Surface"])
        scene.view_settings.exposure = -0.10

        sun = bpy.data.lights.new("DaySun", type="SUN")
        sun.energy = 3.6
        sun.color = (1.0, 0.96, 0.88)
        sun.angle = math.radians(1.8)
        so = bpy.data.objects.new("DaySun", sun)
        so.rotation_euler = (math.radians(42), math.radians(15), math.radians(-35))
        scene.collection.objects.link(so)

    elif time_of_day in ("sunset", "golden_hour"):
        # Vibrant purple-orange dusk sky (exact Dale sunset highway look!)
        tc = nodes.new("ShaderNodeTexCoord")
        sep = nodes.new("ShaderNodeSeparateXYZ")
        ramp = nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.0
        ramp.color_ramp.elements[0].color = (0.85, 0.34, 0.14, 1.0)
        e_mid = ramp.color_ramp.elements.new(0.24)
        e_mid.color = (0.42, 0.20, 0.52, 1.0)
        ramp.color_ramp.elements[2].position = 0.62
        ramp.color_ramp.elements[2].color = (0.07, 0.08, 0.24, 1.0)
        links.new(tc.outputs["Generated"], sep.inputs["Vector"])
        links.new(sep.outputs["Z"], ramp.inputs["Fac"])
        links.new(ramp.outputs["Color"], bg.inputs["Color"])
        bg.inputs["Strength"].default_value = 1.25
        links.new(bg.outputs["Background"], out.inputs["Surface"])
        scene.view_settings.exposure = 0.05

        sun = bpy.data.lights.new("SunsetSun", type="SUN")
        sun.energy = 2.6
        sun.color = (1.0, 0.66, 0.38)
        sun.angle = math.radians(3.5)
        so = bpy.data.objects.new("SunsetSun", sun)
        so.rotation_euler = (math.radians(78), math.radians(8), math.radians(115))
        scene.collection.objects.link(so)

    elif time_of_day in ("night", "rain_night"):
        tc = nodes.new("ShaderNodeTexCoord")
        sep = nodes.new("ShaderNodeSeparateXYZ")
        ramp = nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.0
        ramp.color_ramp.elements[0].color = (0.025, 0.045, 0.115, 1.0)
        ramp.color_ramp.elements[1].position = 0.50
        ramp.color_ramp.elements[1].color = (0.005, 0.012, 0.038, 1.0)
        links.new(tc.outputs["Generated"], sep.inputs["Vector"])
        links.new(sep.outputs["Z"], ramp.inputs["Fac"])
        links.new(ramp.outputs["Color"], bg.inputs["Color"])
        bg.inputs["Strength"].default_value = 1.25
        links.new(bg.outputs["Background"], out.inputs["Surface"])
        scene.view_settings.exposure = 0.25

        moon = bpy.data.lights.new("MoonSun", type="SUN")
        moon.energy = 0.75
        moon.color = (0.55, 0.72, 1.0)
        moon.angle = math.radians(4.0)
        mo = bpy.data.objects.new("MoonSun", moon)
        mo.rotation_euler = (math.radians(48), math.radians(10), math.radians(-42))
        scene.collection.objects.link(mo)
    else:  # studio_dark / science_dark / studio_warm
        bg.inputs["Color"].default_value = (0.018, 0.024, 0.042, 1.0) if "dark" in time_of_day else (0.08, 0.09, 0.11, 1.0)
        bg.inputs["Strength"].default_value = 0.7
        links.new(bg.outputs["Background"], out.inputs["Surface"])
        scene.view_settings.exposure = 0.10

    if weather in ("rain", "fog"):
        vol = nodes.new("ShaderNodeVolumeScatter")
        vol.inputs["Color"].default_value = (0.58, 0.70, 0.92, 1.0)
        vol.inputs["Density"].default_value = 0.0038
        vol.inputs["Anisotropy"].default_value = 0.5
        links.new(vol.outputs["Volume"], out.inputs["Volume"])


def _add_stylized_clouds(scene, rng, z_height=34.0, y_range=(-20, 140)):
    mat_cloud = make_pbr_mat("Mat_Cloud", "#FFFFFF", roughness=0.9, emission="#F8FAFC", emission_strength=0.45)
    for i in range(14):
        cx = rng.uniform(-65, 65)
        cy = rng.uniform(y_range[0], y_range[1])
        cz = z_height + rng.uniform(-5, 8)
        for p in range(3):
            add_sphere(scene, f"Cloud_{i}_{p}", radius=rng.uniform(3.2, 5.8), location=(cx + (p - 1) * 4.2, cy, cz + (1.2 if p == 1 else 0)), scale=(1.6, 0.7, 0.55), mat=mat_cloud, segs=12)


def _add_highway_core(scene, lib, time_of_day, weather, rng):
    is_night = "night" in time_of_day
    is_day = time_of_day == "day"
    is_wet = weather == "rain"

    mat_grass = make_grass_mat(night=is_night, vibrant=is_day)
    bpy.ops.mesh.primitive_plane_add(size=260.0, location=(0, 25, -0.05))
    bpy.context.active_object.data.materials.append(mat_grass)

    mat_road = make_asphalt_mat(wet=is_wet, bright_day=is_day)
    add_box(scene, "HW_Asphalt", (16.0, 260.0, 0.08), (0, 25, -0.02), (0, 0, 0), mat_road)

    mat_yel = make_pbr_mat("Mat_Yel", "#F59E0B", roughness=0.5)
    mat_wht = make_pbr_mat("Mat_Wht", "#F8FAFC", roughness=0.5)
    add_box(scene, "HW_EdgeL", (0.18, 260.0, 0.01), (-7.2, 25, 0.026), (0, 0, 0), mat_yel)
    add_box(scene, "HW_EdgeR", (0.18, 260.0, 0.01), (7.2, 25, 0.026), (0, 0, 0), mat_wht)
    for y in range(-65, 135, 8):
        for lx in (-3.6, 0.0, 3.6):
            add_box(scene, f"HW_Dash_{lx}_{y}", (0.15, 3.4, 0.01), (lx, y, 0.026), (0, 0, 0), mat_wht)

    # Concrete highway barriers + roadside reflectors, speed signs, boulders & bushes!
    mat_conc = make_pbr_mat("Mat_Concrete", "#CBD5E1" if is_day else "#64748B", roughness=0.78)
    add_box(scene, "HW_WallL", (0.45, 250.0, 1.05), (-8.4, 25, 0.50), (0, 0, 0), mat_conc)
    add_box(scene, "HW_WallR", (0.45, 250.0, 1.05), (8.4, 25, 0.50), (0, 0, 0), mat_conc)
    mat_ref = make_pbr_mat("Mat_HWRef", "#FACC15", emission="#FACC15", emission_strength=2.5)
    for ry in range(-20, 110, 14):
        add_box(scene, f"HW_RefL_{ry}", (0.08, 0.22, 0.14), (-8.15, ry, 0.96), (0, 0, 0), mat_ref)
        add_box(scene, f"HW_RefR_{ry}", (0.08, 0.22, 0.14), (8.15, ry, 0.96), (0, 0, 0), mat_ref)
    # Roadside Speed Limit signs & Billboard for lived-in highway feel
    mat_spd_w = make_pbr_mat("Mat_SpdW", "#F8FAFC", roughness=0.35)
    mat_spd_b = make_pbr_mat("Mat_SpdB", "#0F172A", roughness=0.4)
    for sy in (14.0, 62.0):
        add_cylinder(scene, f"SpdPole_{sy}", 0.05, 3.2, (9.4, sy, 1.6), mat=make_pbr_mat(f"Mat_SP_{sy}", "#94A3B8", metallic=0.6))
        add_box(scene, f"SpdSign_{sy}", (1.1, 0.08, 1.35), (9.4, sy - 0.06, 2.75), (0, 0, 0), mat_spd_w)
        add_text_3d(scene, f"SpdTxt_{sy}", "65\nMPH", (9.4, sy - 0.12, 2.75), (90, 0, 0), size=0.34, extrude=0.01, mat=mat_spd_b)
    # Highway Roadside Billboard on left side
    add_cylinder(scene, "HW_BBPole", 0.32, 7.5, (-13.5, 52.0, 3.75), mat=mat_conc)
    add_box(scene, "HW_BBBoard", (6.8, 0.25, 3.2), (-13.5, 51.8, 7.4), (0, 0, 16), make_pbr_mat("Mat_BBBg", "#1E3A8A", emission="#1D4ED8", emission_strength=0.45))
    add_text_3d(scene, "HW_BBTxt", "CITY 12 MI", (-13.4, 51.55, 7.4), (90, 0, 16), size=0.62, extrude=0.02, mat=make_pbr_mat("Mat_BBW", "#FACC15", emission="#FACC15", emission_strength=1.2))
    for i in range(28):
        side = -1 if i % 2 == 0 else 1
        bx, by = side * rng.uniform(9.6, 16.5), rng.uniform(-20.0, 105.0)
        lib.spawn(scene, rng.choice(["nature-kit/plant_bushLarge.glb", "nature-kit/rock_largeA.glb"]), f"HWBrush_{i}", location=(bx, by, -0.02), target_height=rng.uniform(0.8, 1.6))

    # Green Overhead Highway Gantry Sign with real 3D white exit text!
    mat_gantry = make_pbr_mat("Mat_Gantry", "#94A3B8", metallic=0.7, roughness=0.35)
    mat_sign_g = make_pbr_mat("Mat_SignGreen", "#15803D", roughness=0.4)
    mat_txt_w = make_pbr_mat("Mat_SignTxt", "#FFFFFF", emission="#FFFFFF", emission_strength=0.6)
    for gy, label in ((42.0, "EXIT 42  DOWNTOWN"), (96.0, "INTERSTATE 95  NORTH")):
        add_cylinder(scene, f"GPoleL_{gy}", 0.20, 7.6, (-8.8, gy, 3.8), mat=mat_gantry)
        add_cylinder(scene, f"GPoleR_{gy}", 0.20, 7.6, (8.8, gy, 3.8), mat=mat_gantry)
        add_box(scene, f"GBeam_{gy}", (18.2, 0.35, 0.35), (0, gy, 7.4), (0, 0, 0), mat_gantry)
        add_box(scene, f"GSign_{gy}", (7.2, 0.16, 1.85), (0.0, gy - 0.18, 6.7), (0, 0, 0), mat_sign_g)
        add_text_3d(scene, f"GTxt_{gy}", label, location=(0.0, gy - 0.30, 6.7), rotation_deg=(90, 0, 0), size=0.58, extrude=0.02, mat=mat_txt_w)

    # Lush layered forest + suburban backdrop
    trees = [
        "nature-kit/tree_detailed.glb" if not is_night else "nature-kit/tree_detailed_dark.glb",
        "nature-kit/tree_oak.glb" if not is_night else "nature-kit/tree_oak_dark.glb",
        "nature-kit/tree_pineDefaultA.glb",
        "nature-kit/tree_pineRoundA.glb",
        "nature-kit/tree_default.glb",
    ]
    for i in range(88):
        side = -1 if i % 2 == 0 else 1
        x = side * rng.uniform(10.2, 34.0)
        y = rng.uniform(-50.0, 130.0)
        lib.spawn(scene, rng.choice(trees), f"HWTree_{i}", location=(x, y, -0.05), rotation_deg=(0, 0, rng.uniform(0, 360)), target_height=rng.uniform(5.8, 12.0))

    if is_day or time_of_day in ("sunset", "golden_hour"):
        _add_stylized_clouds(scene, rng)

    if is_night:
        mat_bulb = make_pbr_mat("Mat_LampB", "#FFE4B5", emission="#FFCA7A", emission_strength=18.0)
        for y in range(-36, 110, 24):
            for side, sx, rz in (("L", -9.0, 90), ("R", 9.0, -90)):
                lib.spawn(scene, "city-kit-roads/light-curved.glb", f"HWL_{side}_{y}", location=(sx, y, 0), rotation_deg=(0, 0, rz), target_height=7.8)
                add_sphere(scene, f"HWB_{side}_{y}", 0.18, (sx * 0.80, y, 7.3), mat=mat_bulb, segs=8)
                ld = bpy.data.lights.new(f"HWLt_{side}_{y}", type="POINT")
                ld.color = (1.0, 0.82, 0.56)
                ld.energy = 1150.0
                lo = bpy.data.objects.new(f"HWLt_{side}_{y}", ld)
                lo.location = (sx * 0.74, y, 6.8)
                scene.collection.objects.link(lo)


def build_environment_v2(scene, lib, env_type="highway", time_of_day="day", weather="clear", env_opts=None, seed=42):
    """Builds any of our 10 complete 3D cinema worlds. Returns list of animated world effects."""
    rng = random.Random(seed)
    opts = env_opts or {}
    world_anims = []
    is_night = "night" in time_of_day

    if env_type == "highway":
        _add_highway_core(scene, lib, time_of_day, weather, rng)

    elif env_type == "car_interior_pov":
        # Full highway visible through windshield + ultra-crisp car interior right in front of camera!
        _add_highway_core(scene, lib, time_of_day, weather, rng)
        cockpit = bpy.data.objects.new("Cockpit_POV", None)
        cockpit.location = Vector(opts.get("cockpit_pos", [0.0, 0.0, 0.0]))
        scene.collection.objects.link(cockpit)

        mat_dash = make_pbr_mat("Mat_CockpitDash", "#1E293B", roughness=0.48)
        mat_trim = make_pbr_mat("Mat_CockpitTrim", "#0F172A", roughness=0.35)
        mat_hood = make_pbr_mat("Mat_CockpitHood", opts.get("hood_color", "#F8FAFC"), metallic=0.18, roughness=0.15, coat=0.9)
        mat_blue_g = make_pbr_mat("Mat_GaugeBlue", "#38BDF8", emission="#38BDF8", emission_strength=7.0)
        mat_red_g = make_pbr_mat("Mat_GaugeRed", "#EF4444", emission="#EF4444", emission_strength=8.0)
        mat_scr = make_pbr_mat("Mat_InfoScreen", "#0C4A6E", emission="#0284C7", emission_strength=4.5)
        mat_wht_t = make_pbr_mat("Mat_InfoTxt", "#FFFFFF", emission="#FFFFFF", emission_strength=3.0)

        # Hood visible out front + Dashboard + Instrument cluster + Infotainment screen + Steering wheel + Roof frame + Sun visor with dollar bill!
        add_box(scene, "POV_Hood", (1.95, 1.65, 0.25), (0.0, 1.95, 0.86), (0, 0, 0), mat_hood, cockpit, bevel=0.04)
        add_box(scene, "POV_Dash", (2.10, 0.65, 0.42), (0.0, 0.85, 0.92), (0, 0, 0), mat_dash, cockpit, bevel=0.04)
        # Dual glowing gauges (speedometer + RPM)
        for gx, name_g in ((-0.46, "Speedo"), (-0.16, "RPM")):
            add_cylinder(scene, f"POV_{name_g}Rim", 0.13, 0.04, (gx, 0.54, 1.06), (90, 0, 0), mat_trim, cockpit)
            add_cylinder(scene, f"POV_{name_g}Dial", 0.105, 0.045, (gx, 0.535, 1.06), (90, 0, 0), mat_blue_g, cockpit)
            add_box(scene, f"POV_{name_g}Needle", (0.014, 0.052, 0.085), (gx + 0.02, 0.525, 1.07), (0, -38, 0), mat_red_g, cockpit)
        # Center Infotainment Screen with real 3D text!
        add_box(scene, "POV_InfoBezel", (0.48, 0.06, 0.28), (0.36, 0.56, 1.15), (8, 0, 0), mat_trim, cockpit, bevel=0.015)
        add_box(scene, "POV_InfoScr", (0.42, 0.065, 0.22), (0.36, 0.555, 1.15), (8, 0, 0), mat_scr, cockpit)
        add_text_3d(scene, "POV_InfoTxt", opts.get("screen_text", "FM 97.3\nLIVE DRIVE"), location=(0.36, 0.515, 1.16), rotation_deg=(82, 0, 0), size=0.065, extrude=0.004, mat=mat_wht_t, parent=cockpit)
        # Steering wheel in front of left driver seat
        bpy.ops.mesh.primitive_torus_add(major_radius=0.22, minor_radius=0.028, location=(-0.32, 0.36, 0.96), rotation=(math.radians(74), 0, 0))
        sw = bpy.context.active_object
        sw.name = "POV_Wheel"
        sw.data.materials.append(mat_trim)
        sw.parent = cockpit
        add_box(scene, "POV_WheelHub", (0.14, 0.05, 0.10), (-0.32, 0.36, 0.96), (16, 0, 0), mat_trim, cockpit)
        # Upper windshield frame + A-pillars + B-pillars + FULL ENCLOSED CABIN (seats, backrests, doors, roof, console, mirror!)
        mat_seat_in = make_pbr_mat("Mat_POVSeat", "#991B1B" if opts.get("hood_color", "").upper() == "#DC2626" else "#1E293B", roughness=0.62)
        mat_door_in = make_pbr_mat("Mat_POVDoor", "#27303F", roughness=0.55)
        mat_headliner = make_pbr_mat("Mat_POVRoof", "#CBD5E1", roughness=0.75)
        # Cabin floor & center console
        add_box(scene, "POV_Floor", (2.10, 2.40, 0.12), (0.0, -0.10, 0.24), (0, 0, 0), mat_trim, cockpit)
        add_box(scene, "POV_Console", (0.34, 1.45, 0.42), (0.04, 0.05, 0.50), (0, 0, 0), mat_dash, cockpit, bevel=0.03)
        # Driver & Passenger Real Seats (base + tall backrest + headrest so driver NEVER floats!)
        for side, sx in (("L", -0.44), ("R", 0.52)):
            add_box(scene, f"POV_SeatBase_{side}", (0.58, 0.58, 0.16), (sx, -0.18, 0.52), (0, 0, 0), mat_seat_in, cockpit, bevel=0.04)
            add_box(scene, f"POV_SeatBack_{side}", (0.56, 0.14, 0.78), (sx, -0.48, 0.94), (-10, 0, 0), mat_seat_in, cockpit, bevel=0.04)
            add_box(scene, f"POV_Headrest_{side}", (0.32, 0.12, 0.24), (sx, -0.52, 1.44), (-6, 0, 0), mat_seat_in, cockpit, bevel=0.04)
        # Left & Right Enclosed Car Doors + A-pillars + B-pillars + Rear Cabin Wall + Full Roof!
        for side, sx in (("L", -1.02), ("R", 1.02)):
            add_box(scene, f"POV_DoorLow_{side}", (0.14, 2.30, 0.72), (sx, -0.10, 0.62), (0, 0, 0), mat_door_in, cockpit)
            add_box(scene, f"POV_DoorArm_{side}", (0.18, 1.15, 0.08), (sx * 0.94, -0.05, 0.86), (0, 0, 0), mat_trim, cockpit, bevel=0.02)
            # A-pillar (front left/right)
            add_box(scene, f"POV_APil_{side}", (0.10, 0.12, 0.92), (sx * 0.96, 0.72, 1.36), (-18, 0, 0), mat_trim, cockpit)
            # B-pillar (behind front seats so side camera sees real car frame!)
            add_box(scene, f"POV_BPil_{side}", (0.12, 0.18, 0.95), (sx * 0.96, -0.58, 1.36), (0, 0, 0), mat_trim, cockpit)
        # Rear seat / back wall + full overhead roof headliner + rearview mirror
        add_box(scene, "POV_BackWall", (2.10, 0.16, 1.50), (0.0, -1.25, 1.02), (0, 0, 0), mat_door_in, cockpit)
        add_box(scene, "POV_RoofFull", (2.16, 2.10, 0.12), (0.0, -0.25, 1.82), (0, 0, 0), mat_headliner, cockpit)
        add_box(scene, "POV_RoofBar", (2.15, 0.35, 0.12), (0.0, 0.60, 1.78), (0, 0, 0), mat_trim, cockpit)
        add_box(scene, "POV_RearMirror", (0.28, 0.04, 0.08), (0.02, 0.64, 1.62), (0, 0, 0), mat_trim, cockpit)
        add_box(scene, "POV_Visor", (0.58, 0.05, 0.20), (-0.42, 0.56, 1.69), (-22, 0, 0), make_pbr_mat("Mat_Visor", "#D6CFC2", roughness=0.7), cockpit)
        if opts.get("visor_dollar", True):
            add_box(scene, "POV_VisorDollar", (0.12, 0.008, 0.22), (-0.28, 0.52, 1.61), (-22, 0, 14), make_dollar_mat("Mat_VisorDol"), cockpit)
        # Soft interior bounce fill so driver/dashboard are crisply lit
        il = bpy.data.lights.new("POV_IntFill", type="AREA")
        il.energy = 110.0
        il.size = 1.5
        il.color = (0.95, 0.97, 1.0)
        ilo = bpy.data.objects.new("POV_IntFill", il)
        ilo.location = (0.1, 0.15, 1.62)
        ilo.rotation_euler = (math.radians(25), 0, 0)
        ilo.parent = cockpit
        scene.collection.objects.link(ilo)

    elif env_type == "suburban_yard":
        # Lush green lawn + concrete driveway + crisp white 2-story American house + mailbox PAID!
        mat_grass = make_grass_mat(night=is_night, vibrant=True)
        bpy.ops.mesh.primitive_plane_add(size=140.0, location=(0, 10, -0.04))
        bpy.context.active_object.data.materials.append(mat_grass)

        mat_drive = make_pbr_mat("Mat_Driveway", "#CBD5E1" if not is_night else "#475569", roughness=0.75)
        add_box(scene, "Yard_Driveway", (5.2, 22.0, 0.06), (-2.6, 4.0, -0.01), (0, 0, 0), mat_drive)
        add_box(scene, "Yard_Street", (140.0, 8.5, 0.06), (0, -11.0, -0.01), (0, 0, 0), make_asphalt_mat(bright_day=not is_night))

        # Crisp White 2-Story Suburban House behind yard!
        mat_siding = make_pbr_mat("Mat_HouseWhite", "#F8FAFC", roughness=0.55)
        mat_roof = make_pbr_mat("Mat_HouseRoof", "#334155", roughness=0.72)
        mat_win = make_pbr_mat("Mat_HouseWin", "#38BDF8" if not is_night else "#FDE68A", roughness=0.12, emission="#FDE68A" if is_night else "#7DD3FC", emission_strength=2.2 if is_night else 0.15)
        mat_frame = make_pbr_mat("Mat_HouseFrame", "#1E293B", roughness=0.45)
        add_box(scene, "House_Main", (13.0, 7.5, 6.2), (1.0, 14.5, 3.1), (0, 0, 0), mat_siding)
        add_box(scene, "House_Roof", (13.8, 8.2, 1.4), (1.0, 14.5, 6.7), (0, 0, 0), mat_roof, bevel=0.25)
        # Garage door + Front Porch + Red Front Door + Picket Fence + Garden Bushes + Trash Bin + Streetlamp!
        add_box(scene, "House_GarageDoor", (4.4, 0.15, 2.7), (-2.6, 10.72, 1.35), (0, 0, 0), make_pbr_mat("Mat_GarDoor", "#E2E8F0", roughness=0.5))
        add_box(scene, "House_Porch", (3.2, 1.8, 0.35), (1.0, 9.85, 0.175), (0, 0, 0), mat_drive)
        add_box(scene, "House_Door", (1.1, 0.14, 2.25), (1.0, 10.72, 1.48), (0, 0, 0), make_pbr_mat("Mat_RedDoor", "#B91C1C", roughness=0.4))
        add_sphere(scene, "House_PorchLamp", 0.14, (1.85, 10.65, 2.35), mat=make_pbr_mat("Mat_PLamp", "#FEF08A", emission="#FDE047", emission_strength=6.0), segs=10)
        # White picket fence along left/right property edges
        mat_fenc = make_pbr_mat("Mat_FenceW", "#F8FAFC", roughness=0.55)
        for fy in range(-4, 11, 2):
            add_box(scene, f"FenceR_{fy}", (0.12, 1.8, 1.05), (7.6, fy, 0.52), (0, 0, 0), mat_fenc)
            add_box(scene, f"FenceL_{fy}", (0.12, 1.8, 1.05), (-6.8, fy, 0.52), (0, 0, 0), mat_fenc)
        # Landscaped shrubs along house wall + curbside trash bin + park bench + streetlamp
        for bx in (2.4, 3.8, 5.2, 6.4):
            lib.spawn(scene, "nature-kit/plant_bushLarge.glb", f"YardBush_{bx}", location=(bx, 9.8, -0.02), target_height=1.05)
        add_box(scene, "Yard_TrashBin", (0.62, 0.62, 1.05), (-5.6, 4.5, 0.525), (0, 0, 12), make_pbr_mat("Mat_Bin", "#1E293B", roughness=0.5), bevel=0.04)
        lib.spawn(scene, "furniture-kit/bench.glb", "Yard_Bench", location=(4.8, 3.2, 0.0), rotation_deg=(0, 0, -35), target_height=0.85)
        lib.spawn(scene, "city-kit-roads/light-curved.glb", "Yard_Lamp", location=(-6.2, -5.8, 0.0), rotation_deg=(0, 0, 90), target_height=6.2)
        # Windows
        for wx, wz in ((2.6, 2.1), (5.2, 2.1), (-2.6, 4.7), (1.4, 4.7), (5.0, 4.7)):
            add_box(scene, f"WinF_{wx}_{wz}", (1.5, 0.16, 1.5), (wx, 10.72, wz), (0, 0, 0), mat_frame)
            add_box(scene, f"WinG_{wx}_{wz}", (1.3, 0.20, 1.3), (wx, 10.70, wz), (0, 0, 0), mat_win)

        # Dense 3D grass tufts + trees framing house
        for i in range(40):
            gx = rng.uniform(-7.0, 9.0)
            gy = rng.uniform(-5.5, 9.5)
            if -5.5 < gx < 0.3:
                continue  # keep driveway clean
            lib.spawn(scene, rng.choice(["nature-kit/grass_large.glb", "nature-kit/grass.glb"]), f"LawnG_{i}", location=(gx, gy, -0.02), rotation_deg=(0, 0, rng.uniform(0, 360)), target_height=rng.uniform(0.28, 0.48))
        for i, (tx, ty) in enumerate(((-9.5, 10), (9.5, 9), (-11, 2), (11, 4), (8.5, 16), (-9, 17))):
            lib.spawn(scene, "nature-kit/tree_detailed.glb", f"YardTree_{i}", location=(tx, ty, 0), rotation_deg=(0, 0, i * 45), target_height=rng.uniform(6.2, 8.5))

        # Optional Mailbox with bold 3D "PAID" sign!
        if opts.get("mailbox_text"):
            mb = bpy.data.objects.new("Mailbox_Root", None)
            mb.location = Vector(opts.get("mailbox_pos", [3.2, 1.6, 0.0]))
            scene.collection.objects.link(mb)
            add_box(scene, "MB_Post", (0.14, 0.14, 1.25), (0, 0, 0.625), (0, 0, 0), make_wood_mat(), mb)
            add_box(scene, "MB_Box", (0.32, 0.52, 0.32), (0, 0, 1.38), (0, 0, 0), make_pbr_mat("Mat_MBRed", "#DC2626", roughness=0.35), mb, bevel=0.04)
            add_box(scene, "MB_SignBg", (0.85, 0.08, 0.42), (0.0, -0.18, 1.78), (0, 0, 0), make_pbr_mat("Mat_PaidBg", "#FFFFFF", roughness=0.3), mb)
            add_text_3d(scene, "MB_PaidTxt", opts["mailbox_text"], location=(0.0, -0.23, 1.78), rotation_deg=(90, 0, 0), size=0.28, extrude=0.02, mat=make_pbr_mat("Mat_PaidRed", "#DC2626", emission="#EF4444", emission_strength=0.6), parent=mb)

        # Optional Rolling Hospital Bed on lawn!
        if opts.get("hospital_bed"):
            hb = bpy.data.objects.new("HospitalBed", None)
            hb.location = Vector(opts.get("bed_pos", [1.8, 2.0, 0.0]))
            scene.collection.objects.link(hb)
            mat_frame_w = make_pbr_mat("Mat_BedW", "#F8FAFC", roughness=0.3)
            mat_sheet = make_pbr_mat("Mat_SheetB", "#38BDF8", roughness=0.65)
            mat_rail = make_pbr_mat("Mat_BedRail", "#CBD5E1", metallic=0.8, roughness=0.25)
            add_box(scene, "HB_Mattress", (1.05, 2.05, 0.28), (0, 0, 0.72), (0, 0, 0), mat_frame_w, hb, bevel=0.05)
            add_box(scene, "HB_Blanket", (1.08, 1.35, 0.30), (0, 0.30, 0.74), (0, 0, 0), mat_sheet, hb, bevel=0.05)
            add_box(scene, "HB_Headboard", (1.10, 0.10, 0.85), (0, -1.0, 0.95), (0, 0, 0), mat_frame_w, hb)
            for lx in (-0.48, 0.48):
                for ly in (-0.88, 0.88):
                    add_cylinder(scene, f"HB_Leg_{lx}_{ly}", 0.035, 0.62, (lx, ly, 0.31), mat=mat_rail, parent=hb)
            # IV Pole
            add_cylinder(scene, "HB_IVPole", 0.022, 2.05, (-0.62, -0.78, 1.02), mat=mat_rail, parent=hb)
            add_box(scene, "HB_IVBag", (0.14, 0.08, 0.24), (-0.62, -0.78, 1.85), (0, 0, 0), make_pbr_mat("Mat_IV", "#BAE6FD", alpha=0.65), hb)

        if not is_night:
            _add_stylized_clouds(scene, rng, z_height=28.0)

    elif env_type == "garage_cash":
        # Nighttime driveway & open garage overflowing with towering mountains of green dollar bills!
        mat_conc = make_pbr_mat("Mat_GarConc", "#334155", roughness=0.65)
        bpy.ops.mesh.primitive_plane_add(size=120.0, location=(0, 8, -0.02))
        bpy.context.active_object.data.materials.append(mat_conc)
        mat_siding = make_pbr_mat("Mat_GarWall", "#CBD5E1", roughness=0.58)
        mat_dark = make_pbr_mat("Mat_GarIn", "#0F172A", roughness=0.8)
        add_box(scene, "Gar_LeftWall", (4.0, 6.0, 5.2), (-5.0, 8.0, 2.6), (0, 0, 0), mat_siding)
        add_box(scene, "Gar_RightWall", (4.0, 6.0, 5.2), (5.0, 8.0, 2.6), (0, 0, 0), mat_siding)
        add_box(scene, "Gar_Header", (14.0, 6.0, 2.2), (0.0, 8.0, 4.4), (0, 0, 0), mat_siding)
        add_box(scene, "Gar_Back", (6.5, 0.4, 3.6), (0.0, 10.8, 1.8), (0, 0, 0), mat_dark)

        # Massive mountains of stacked dollar bundles overflowing from the garage!
        mat_dol = make_dollar_mat("Mat_CashPile")
        for i in range(165):
            r_dist = rng.uniform(0.0, 5.6)
            ang = rng.uniform(-1.35, 1.35)
            cx = math.sin(ang) * r_dist * 0.85
            cy = 7.4 - math.cos(ang) * r_dist * 0.92
            max_h = max(0.18, 2.55 - r_dist * 0.42)
            cz = rng.uniform(0.08, max_h)
            add_box(scene, f"CashB_{i}", (rng.uniform(0.45, 0.85), rng.uniform(0.25, 0.45), rng.uniform(0.14, 0.30)), (cx, cy, cz), (rng.uniform(-14, 14), rng.uniform(-14, 14), rng.uniform(0, 180)), mat_dol)

        # Warm garage sconce light + RICH GARAGE SET DRESSING (tool chest, shelving, workbench, hanging lamp, shrubs!)
        add_box(scene, "Gar_Bench", (2.2, 0.75, 0.92), (-2.5, 9.6, 0.46), (0, 0, 0), make_wood_mat(dark=True))
        add_box(scene, "Gar_ToolChest", (0.95, 0.55, 1.15), (2.4, 9.4, 0.575), (0, 0, -10), make_pbr_mat("Mat_TChest", "#DC2626", metallic=0.5, roughness=0.3), bevel=0.03)
        lib.spawn(scene, "furniture-kit/bookcaseOpen.glb", "Gar_Shelf", location=(2.6, 7.6, 0.0), rotation_deg=(0, 0, -90), target_height=2.1)
        add_box(scene, "Gar_FlorLamp", (2.4, 0.18, 0.08), (0.0, 7.2, 3.45), (0, 0, 0), make_pbr_mat("Mat_GLmp", "#F8FAFC", emission="#FEF08A", emission_strength=9.0))
        add_box(scene, "Gar_Trash", (0.58, 0.58, 0.95), (-4.2, 4.6, 0.475), (0, 0, 15), make_pbr_mat("Mat_GBin", "#1E293B", roughness=0.5), bevel=0.04)
        for bx in (-6.0, -4.6, 4.6, 6.0):
            lib.spawn(scene, "nature-kit/plant_bushLarge.glb", f"GarBush_{bx}", location=(bx, 4.8, -0.02), target_height=1.15)
        gl = bpy.data.lights.new("GarLight", type="POINT")
        gl.color = (1.0, 0.88, 0.65)
        gl.energy = 1600.0
        glo = bpy.data.objects.new("GarLight", gl)
        glo.location = (0.0, 3.2, 4.2)
        scene.collection.objects.link(glo)

    elif env_type == "office_skyscraper":
        # High-rise NYC executive office with panoramic skyscraper skyline + desk + nameplate + flip calendar!
        mat_wood = make_wood_mat(dark=True)
        mat_wall = make_pbr_mat("Mat_OffWall", "#78350F", roughness=0.55)
        mat_floor = make_pbr_mat("Mat_OffFloor", "#334155", roughness=0.5)
        add_box(scene, "Off_Floor", (10.0, 10.0, 0.1), (0, 0, -0.05), (0, 0, 0), mat_floor)
        add_box(scene, "Off_WallL", (0.2, 10.0, 5.0), (-2.6, 1.0, 2.5), (0, 0, 0), mat_wall)
        add_box(scene, "Off_WallR", (0.2, 10.0, 5.0), (4.2, 1.0, 2.5), (0, 0, 0), mat_wall)
        # Window mullions framing skyscrapers outside!
        mat_mull = make_pbr_mat("Mat_Mullion", "#1E293B", metallic=0.6, roughness=0.3)
        for mx in (-1.2, 1.4, 3.8):
            add_box(scene, f"Off_Mul_{mx}", (0.12, 0.14, 5.0), (mx, 3.8, 2.5), (0, 0, 0), mat_mull)

        # Framed evidence photos on left wall (exact Dale touch!)
        mat_gold_f = make_pbr_mat("Mat_FrameGold", "#D97706", metallic=0.8, roughness=0.25)
        mat_pic = make_pbr_mat("Mat_PicBg", "#38BDF8", roughness=0.4)
        for k in range(3):
            add_box(scene, f"Off_Frame_{k}", (0.06, 0.68, 0.85), (-2.46, 2.1, 1.35 + k * 0.98), (0, 0, 0), mat_gold_f)
            add_box(scene, f"Off_Pic_{k}", (0.07, 0.56, 0.72), (-2.45, 2.1, 1.35 + k * 0.98), (0, 0, 0), mat_pic)

        # Skyscrapers outside panoramic window!
        skyscrapers = ["city-kit-commercial/building-skyscraper-a.glb", "city-kit-commercial/building-skyscraper-b.glb", "city-kit-commercial/building-skyscraper-c.glb", "city-kit-commercial/building-skyscraper-d.glb", "city-kit-commercial/building-skyscraper-e.glb"]
        for i, (bx, by, bh) in enumerate(((-4.0, 22, 34), (1.2, 26, 44), (6.5, 20, 32), (-9.0, 28, 38), (11.5, 27, 36))):
            lib.spawn(scene, skyscrapers[i % len(skyscrapers)], f"NYC_{i}", location=(bx, by, -14.0), rotation_deg=(0, 0, 0), target_height=bh)

        # Executive wooden desk + green blotter + brass nameplate + desk calendar + RICH REAL OFFICE SET DRESSING!
        add_box(scene, "Off_Desk", (3.2, 1.25, 0.86), (0.2, -0.35, 0.43), (0, 0, 0), mat_wood, bevel=0.03)
        add_box(scene, "Off_Blotter", (1.6, 0.78, 0.02), (0.2, -0.35, 0.87), (0, 0, 0), make_pbr_mat("Mat_Blot", "#065F46", roughness=0.7))
        add_box(scene, "Off_Nameplate", (0.76, 0.16, 0.18), (0.75, -0.86, 0.95), (-15, 0, 0), mat_gold_f)
        add_text_3d(scene, "Off_NameTxt", opts.get("desk_name", "INSURANCE HQ"), location=(0.75, -0.95, 0.95), rotation_deg=(75, 0, 0), size=0.075, extrude=0.005, mat=make_pbr_mat("Mat_BlkT", "#0F172A"))
        add_box(scene, "Off_CalBase", (0.36, 0.22, 0.40), (-0.78, -0.42, 1.06), (0, 0, 12), make_pbr_mat("Mat_CalW", "#F8FAFC", roughness=0.4))
        add_text_3d(scene, "Off_CalNum", opts.get("calendar_num", "0"), location=(-0.74, -0.55, 1.12), rotation_deg=(90, 0, 12), size=0.22, extrude=0.015, mat=make_pbr_mat("Mat_CalBlk", "#DC2626"))
        add_box(scene, "Off_Chair", (0.76, 0.18, 1.25), (0.2, 0.72, 0.95), (0, 0, 0), make_pbr_mat("Mat_Leather", "#0F172A", roughness=0.32), bevel=0.04)
        # Real-life office clutter & furniture (monitor, keyboard, coffee mug, books, lamp, bookcase, potted plant, visitor chairs, rug!)
        lib.spawn(scene, "furniture-kit/computerScreen.glb", "Off_Mon", location=(-0.38, -0.18, 0.87), rotation_deg=(0, 0, 155), target_height=0.42)
        lib.spawn(scene, "furniture-kit/computerKeyboard.glb", "Off_Kb", location=(0.15, -0.15, 0.87), rotation_deg=(0, 0, 180), target_height=0.06)
        lib.spawn(scene, "furniture-kit/lampRoundTable.glb", "Off_Lamp", location=(1.32, -0.25, 0.87), rotation_deg=(0, 0, 0), target_height=0.46)
        lib.spawn(scene, "furniture-kit/books.glb", "Off_Books", location=(-1.15, -0.10, 0.87), rotation_deg=(0, 0, 22), target_height=0.22)
        lib.spawn(scene, "food-kit/cup-coffee.glb", "Off_Mug", location=(0.68, -0.28, 0.87), rotation_deg=(0, 0, 0), target_height=0.14)
        lib.spawn(scene, "furniture-kit/bookcaseOpen.glb", "Off_Bookcase", location=(-2.15, 0.55, 0.0), rotation_deg=(0, 0, 90), target_height=2.25)
        lib.spawn(scene, "furniture-kit/lampRoundFloor.glb", "Off_FLamp", location=(2.25, 2.2, 0.0), rotation_deg=(0, 0, 0), target_height=1.95)
        lib.spawn(scene, "furniture-kit/chairModernCushion.glb", "Off_Vis1", location=(-0.65, -1.65, 0.0), rotation_deg=(0, 0, 18), target_height=0.88)
        lib.spawn(scene, "furniture-kit/chairModernCushion.glb", "Off_Vis2", location=(1.05, -1.65, 0.0), rotation_deg=(0, 0, -18), target_height=0.88)
        lib.spawn(scene, "nature-kit/plant_bushDetailed.glb", "Off_Plant", location=(2.05, 0.85, 0.45), rotation_deg=(0, 0, 0), target_height=1.15)
        add_cylinder(scene, "Off_Pot", 0.24, 0.46, (2.05, 0.85, 0.23), mat=make_pbr_mat("Mat_Pot", "#92400E", roughness=0.6))
        add_box(scene, "Off_Rug", (4.2, 3.2, 0.02), (0.2, -0.6, 0.01), (0, 0, 0), make_pbr_mat("Mat_Rug", "#1E3A8A", roughness=0.88))

        kl = bpy.data.lights.new("OffKey", type="AREA")
        kl.energy = 380.0
        kl.size = 2.6
        kl.color = (1.0, 0.95, 0.88)
        ko = bpy.data.objects.new("OffKey", kl)
        ko.location = (0.5, -2.5, 2.8)
        ko.rotation_euler = (math.radians(48), 0, 0)
        scene.collection.objects.link(ko)

    elif env_type == "pool_night":
        # Backyard luxury pool/hot tub at night under glowing warm string lights + yellow rubber duck!
        mat_deck = make_pbr_mat("Mat_Deck", "#475569", roughness=0.68)
        mat_tile = make_pbr_mat("Mat_PoolTile", "#0284C7", roughness=0.25)
        add_box(scene, "Pool_Deck", (24.0, 24.0, 0.1), (0, 0, -0.05), (0, 0, 0), mat_deck)
        # Raised hot tub / pool walls + glowing water surface
        add_box(scene, "Pool_RimF", (4.6, 0.35, 0.82), (0, -2.1, 0.41), (0, 0, 0), mat_deck)
        add_box(scene, "Pool_RimB", (4.6, 0.35, 0.82), (0, 2.1, 0.41), (0, 0, 0), mat_deck)
        add_box(scene, "Pool_RimL", (0.35, 4.4, 0.82), (-2.15, 0, 0.41), (0, 0, 0), mat_deck)
        add_box(scene, "Pool_RimR", (0.35, 4.4, 0.82), (2.15, 0, 0.41), (0, 0, 0), mat_deck)
        add_box(scene, "Pool_Basin", (4.0, 4.0, 0.08), (0, 0, 0.05), (0, 0, 0), mat_tile)
        add_box(scene, "Pool_Water", (4.0, 4.0, 0.06), (0, 0, 0.68), (0, 0, 0), make_water_mat("Mat_PWater"))
        # Underwater turquoise glow light
        pl = bpy.data.lights.new("PoolGlow", type="AREA")
        pl.energy = 260.0
        pl.size = 2.8
        pl.color = (0.15, 0.82, 1.0)
        plo = bpy.data.objects.new("PoolGlow", pl)
        plo.location = (0, 0, 0.55)
        plo.rotation_euler = (math.radians(180), 0, 0)
        scene.collection.objects.link(plo)

        # Cute Yellow Rubber Duck floating beside stickman!
        duck = bpy.data.objects.new("RubberDuck", None)
        duck.location = Vector((0.88, -0.35, 0.72))
        scene.collection.objects.link(duck)
        mat_dy = make_pbr_mat("Mat_DuckY", "#FACC15", roughness=0.22, coat=0.6)
        mat_do = make_pbr_mat("Mat_DuckO", "#F97316", roughness=0.35)
        add_sphere(scene, "Duck_Body", 0.20, (0, 0, 0.06), (1.15, 1.35, 0.85), mat_dy, duck, segs=18)
        add_sphere(scene, "Duck_Head", 0.13, (0, -0.14, 0.25), (1.0, 1.0, 1.0), mat_dy, duck, segs=16)
        add_box(scene, "Duck_Beak", (0.09, 0.10, 0.045), (0, -0.26, 0.23), (0, 0, 0), mat_do, duck, bevel=0.015)
        world_anims.append(("bob", duck, 0.72))

        # Warm glowing backyard string lights overhead + house silhouette!
        mat_bulb = make_pbr_mat("Mat_StrBulb", "#FEF08A", emission="#FDE047", emission_strength=24.0)
        for k in range(9):
            bx = -3.2 + k * 0.80
            bz = 2.65 - abs(k - 4) * 0.07
            add_sphere(scene, f"StrBulb_{k}", 0.065, (bx, 1.6, bz), mat=mat_bulb, segs=10)
        sl = bpy.data.lights.new("StringGlow", type="POINT")
        sl.color = (1.0, 0.82, 0.45)
        sl.energy = 680.0
        slo = bpy.data.objects.new("StringGlow", sl)
        slo.location = (0.0, 0.6, 2.4)
        scene.collection.objects.link(slo)
        # House facade + RICH BACKYARD POOL SET DRESSING (loungers, patio table+umbrella, privacy fence, plants, lanterns!)
        add_box(scene, "Pool_House", (11.0, 4.0, 5.0), (0, 6.5, 2.5), (0, 0, 0), make_pbr_mat("Mat_PHouse", "#334155", roughness=0.6))
        add_box(scene, "Pool_PatioWin", (2.4, 0.15, 2.8), (1.5, 4.45, 1.45), (0, 0, 0), make_pbr_mat("Mat_PWin", "#FDE68A", emission="#FBBF24", emission_strength=3.5))
        lib.spawn(scene, "furniture-kit/loungeChairRelax.glb", "Pool_LngL", location=(-3.6, 0.8, 0.0), rotation_deg=(0, 0, 35), target_height=0.72)
        lib.spawn(scene, "furniture-kit/loungeChairRelax.glb", "Pool_LngR", location=(3.6, 0.6, 0.0), rotation_deg=(0, 0, -35), target_height=0.72)
        lib.spawn(scene, "furniture-kit/tableRound.glb", "Pool_PatTab", location=(-3.4, 3.2, 0.0), target_height=0.76)
        lib.spawn(scene, "food-kit/cup-coffee.glb", "Pool_Drink", location=(-3.4, 3.2, 0.76), target_height=0.18)
        mat_pfence = make_wood_mat(dark=True)
        add_box(scene, "Pool_FenceL", (0.18, 12.0, 2.2), (-5.8, 1.5, 1.1), (0, 0, 0), mat_pfence)
        add_box(scene, "Pool_FenceR", (0.18, 12.0, 2.2), (5.8, 1.5, 1.1), (0, 0, 0), mat_pfence)
        for px, py in ((-4.8, 4.0), (4.8, 4.0), (-4.8, -1.8), (4.8, -1.8)):
            lib.spawn(scene, "nature-kit/plant_bushLarge.glb", f"PoolPl_{px}_{py}", location=(px, py, 0.0), target_height=1.15)
            add_sphere(scene, f"PoolLan_{px}_{py}", 0.12, (px * 0.72, py, 0.42), mat=mat_bulb, segs=10)

    elif env_type == "city_finance":
        # Capital Mindset Flagship 3D Financial District (skyscrapers, glossy floor, gold/emerald aesthetic!)
        mat_road = make_asphalt_mat(wet=True, bright_day=False)
        add_box(scene, "Fin_Ave", (14.0, 180.0, 0.08), (0, 20, -0.02), (0, 0, 0), mat_road)
        mat_walk = make_pbr_mat("Mat_FinWalk", "#1E293B", metallic=0.15, roughness=0.35)
        add_box(scene, "Fin_WalkL", (14.0, 180.0, 0.22), (-14.0, 20, 0.06), (0, 0, 0), mat_walk)
        add_box(scene, "Fin_WalkR", (14.0, 180.0, 0.22), (14.0, 20, 0.06), (0, 0, 0), mat_walk)
        skyscrapers = [f"city-kit-commercial/building-skyscraper-{c}.glb" for c in "abcde"] + ["city-kit-commercial/building-a.glb", "city-kit-commercial/building-g.glb", "city-kit-commercial/building-k.glb"]
        for i, y in enumerate(range(-24, 96, 13)):
            for side, sx, rz in (("L", -13.5, 90), ("R", 13.5, -90)):
                mdl = skyscrapers[(i * 2 + (0 if side == "L" else 1)) % len(skyscrapers)]
                lib.spawn(scene, mdl, f"FinBldg_{side}_{y}", location=(sx, y, 0.16), rotation_deg=(0, 0, rz), target_height=rng.uniform(16.0, 32.0))
        # Street furniture, crosswalk stripes, streetlamps, bollards & glowing Wall Street LED tickers!
        mat_cw = make_pbr_mat("Mat_FinCW", "#E2E8F0", roughness=0.5)
        for cx in (-5.2, -3.4, -1.6, 0.2, 2.0, 3.8, 5.6):
            add_box(scene, f"FinCW_{cx}", (0.85, 3.2, 0.015), (cx, 6.0, 0.028), (0, 0, 0), mat_cw)
        mat_tick_g = make_pbr_mat("Mat_TickG", "#10B981", emission="#10B981", emission_strength=3.5)
        mat_tick_y = make_pbr_mat("Mat_TickY", "#F59E0B", emission="#F59E0B", emission_strength=3.2)
        for ty in (14.0, 36.0):
            add_box(scene, f"FinLED_L_{ty}", (0.3, 6.2, 1.35), (-8.6, ty, 5.8), (0, 0, 0), make_pbr_mat(f"Mat_LB_{ty}", "#020617"))
            add_text_3d(scene, f"FinTxt_L_{ty}", "S&P +4.8%  BTC UP", (-8.35, ty, 5.8), (90, 0, 90), size=0.45, extrude=0.02, mat=mat_tick_g)
            add_box(scene, f"FinLED_R_{ty}", (0.3, 6.2, 1.35), (8.6, ty, 6.4), (0, 0, 0), make_pbr_mat(f"Mat_RB_{ty}", "#020617"))
            add_text_3d(scene, f"FinTxt_R_{ty}", "WALL ST  LIVE", (8.35, ty, 6.4), (90, 0, -90), size=0.48, extrude=0.02, mat=mat_tick_y)
        for ly in (-4, 14, 32, 50):
            lib.spawn(scene, "city-kit-roads/light-curved.glb", f"FinLpL_{ly}", location=(-7.6, ly, 0.16), rotation_deg=(0, 0, 90), target_height=6.8)
            lib.spawn(scene, "city-kit-roads/light-curved.glb", f"FinLpR_{ly}", location=(7.6, ly, 0.16), rotation_deg=(0, 0, -90), target_height=6.8)
            lib.spawn(scene, "furniture-kit/bench.glb", f"FinBnL_{ly}", location=(-8.8, ly + 4.0, 0.16), rotation_deg=(0, 0, 90), target_height=0.82)
            lib.spawn(scene, "furniture-kit/bench.glb", f"FinBnR_{ly}", location=(8.8, ly + 4.0, 0.16), rotation_deg=(0, 0, -90), target_height=0.82)
        # Dramatic gold & emerald financial key lights
        for lname, col, loc, en in (("FinKeyG", (1.0, 0.84, 0.45), (5, -6, 9), 1800), ("FinRimE", (0.10, 0.95, 0.60), (-6, 12, 8), 1400)):
            ld = bpy.data.lights.new(lname, type="POINT")
            ld.color = col
            ld.energy = en
            lo = bpy.data.objects.new(lname, ld)
            lo.location = loc
            scene.collection.objects.link(lo)

    elif env_type == "science_anatomy":
        # Mundo Curioso 3D Flagship Futuristic 3D Medical & Science Hologram Lab (NEVER empty or dark!)
        mat_floor = make_pbr_mat("Mat_SciFloor", "#0F172A", metallic=0.25, roughness=0.22)
        mat_wall = make_pbr_mat("Mat_SciWall", "#1E293B", metallic=0.35, roughness=0.42)
        mat_cyan = make_pbr_mat("Mat_SciCyan", "#38BDF8", emission="#38BDF8", emission_strength=4.5)
        mat_teal = make_pbr_mat("Mat_SciTeal", "#0EA5E9", emission="#0284C7", emission_strength=2.2)
        mat_glass = make_pbr_mat("Mat_SciGlass", "#BAE6FD", roughness=0.1, alpha=0.35)
        bpy.ops.mesh.primitive_plane_add(size=80.0, location=(0, 0, 0))
        bpy.context.active_object.data.materials.append(mat_floor)
        # Curved futuristic lab walls + backlit holographic panels!
        add_box(scene, "Sci_WallB", (14.0, 0.25, 6.0), (0, 5.2, 3.0), (0, 0, 0), mat_wall)
        add_box(scene, "Sci_WallL", (0.25, 14.0, 6.0), (-5.2, 1.0, 3.0), (0, 0, 0), mat_wall)
        add_box(scene, "Sci_WallR", (0.25, 14.0, 6.0), (5.2, 1.0, 3.0), (0, 0, 0), mat_wall)
        # Central Holographic Pedestal + glowing rings!
        add_cylinder(scene, "Sci_PedBase", 1.35, 0.22, (0, 0, 0.11), mat=make_pbr_mat("Mat_Ped", "#334155", metallic=0.75, roughness=0.2), verts=32)
        bpy.ops.mesh.primitive_torus_add(major_radius=1.38, minor_radius=0.04, location=(0, 0, 0.24))
        bpy.context.active_object.data.materials.append(mat_cyan)
        bpy.ops.mesh.primitive_torus_add(major_radius=2.15, minor_radius=0.03, location=(0, 0, 0.04))
        bpy.context.active_object.data.materials.append(mat_teal)
        # Twin glowing lab data monitors + 4 glass bio-specimen pods flanking background!
        for side, sx in (("L", -2.6), ("R", 2.6)):
            add_box(scene, f"Sci_Desk_{side}", (1.75, 0.85, 0.92), (sx, 2.8, 0.46), (0, 0, -25 if side == "L" else 25), mat_wall, bevel=0.03)
            add_box(scene, f"Sci_Scr_{side}", (1.35, 0.08, 0.85), (sx, 3.0, 1.48), (0, 0, -25 if side == "L" else 25), mat_teal)
            add_cylinder(scene, f"Sci_PodBase_{side}", 0.46, 0.35, (sx * 1.35, 4.1, 0.175), mat=mat_wall)
            add_cylinder(scene, f"Sci_PodGlass_{side}", 0.40, 2.4, (sx * 1.35, 4.1, 1.55), mat=mat_glass)
            add_cylinder(scene, f"Sci_PodCore_{side}", 0.14, 2.1, (sx * 1.35, 4.1, 1.55), mat=mat_cyan)
            add_cylinder(scene, f"Sci_PodCap_{side}", 0.48, 0.25, (sx * 1.35, 4.1, 2.85), mat=mat_wall)
        # Overhead circular lab ring light + floating DATA banner
        bpy.ops.mesh.primitive_torus_add(major_radius=2.2, minor_radius=0.06, location=(0, 0, 4.1))
        bpy.context.active_object.data.materials.append(mat_cyan)
        add_text_3d(scene, "Sci_LabHdr", opts.get("lab_title", "BIO-SCAN 3D"), (0, 5.0, 3.85), (90, 0, 0), size=0.45, extrude=0.02, mat=mat_cyan)
        # Auto-spawn hero 3D organ when env_opts['organ'] is requested (heart / brain / dna)!
        organ = (opts.get("organ") or "").lower()
        if organ in ("heart", "brain", "dna"):
            otype = "anatomy_heart" if organ == "heart" else ("anatomy_brain" if organ == "brain" else "dna_helix")
            world_anims.extend(build_props_v2(scene, lib, [{"type": otype, "pos": [0, 0, 1.65]}]))
        for lname, en, col, loc, rot, sz in (
            ("SciKey", 980.0, (0.95, 0.96, 1.0), (4.0, -4.5, 4.8), (52, 0, 38), 2.8),
            ("SciCyan", 750.0, (0.15, 0.78, 1.0), (-4.5, 2.5, 3.5), (58, 0, -115), 2.4),
            ("SciPink", 580.0, (1.0, 0.28, 0.48), (3.5, 4.5, 3.2), (-52, 0, 28), 2.2),
        ):
            ld = bpy.data.lights.new(lname, type="AREA")
            ld.energy = en
            ld.color = col
            ld.size = sz
            lo = bpy.data.objects.new(lname, ld)
            lo.location = loc
            lo.rotation_euler = tuple(math.radians(a) for a in rot)
            scene.collection.objects.link(lo)

    elif env_type == "room_interior":
        mat_wood = make_wood_mat()
        mat_wall = make_pbr_mat("Mat_RmWall", "#1E293B" if is_night else "#F1F5F9", roughness=0.8)
        add_box(scene, "Rm_Floor", (10, 10, 0.1), (0, 0, -0.05), (0, 0, 0), mat_wood)
        add_box(scene, "Rm_WallB", (10, 0.15, 4.2), (0, 4.2, 2.1), (0, 0, 0), mat_wall)
        add_box(scene, "Rm_WallL", (0.15, 10, 4.2), (-4.2, 0, 2.1), (0, 0, 0), mat_wall)
        add_box(scene, "Rm_WallR", (0.15, 10, 4.2), (4.2, 0, 2.1), (0, 0, 0), mat_wall)
        # Cozy real bedroom/study set dressing (window+curtains, rug, wall posters, nightstand+lamp, plant, books, coffee!)
        add_box(scene, "Rm_Rug", (4.2, 3.4, 0.025), (0.0, 0.8, 0.012), (0, 0, 0), make_pbr_mat("Mat_RmRug", "#1D4ED8", roughness=0.88))
        add_box(scene, "Rm_WinGlass", (2.1, 0.08, 1.65), (0.0, 4.08, 2.45), (0, 0, 0), make_pbr_mat("Mat_RmWin", "#7DD3FC" if not is_night else "#0F172A", emission="#7DD3FC" if not is_night else "#1E293B", emission_strength=1.4))
        add_box(scene, "Rm_CurtL", (0.38, 0.14, 2.1), (-1.15, 4.02, 2.40), (0, 0, 0), make_pbr_mat("Mat_Curt", "#475569", roughness=0.85))
        add_box(scene, "Rm_CurtR", (0.38, 0.14, 2.1), (1.15, 4.02, 2.40), (0, 0, 0), make_pbr_mat("Mat_Curt2", "#475569", roughness=0.85))
        add_box(scene, "Rm_Poster1", (0.85, 0.05, 1.15), (-2.4, 4.08, 2.35), (0, 0, 0), make_pbr_mat("Mat_Pst1", "#F59E0B", roughness=0.45))
        add_box(scene, "Rm_Poster2", (0.75, 0.05, 1.00), (2.4, 4.08, 2.35), (0, 0, 0), make_pbr_mat("Mat_Pst2", "#EC4899", roughness=0.45))
        lib.spawn(scene, "furniture-kit/desk.glb", "Rm_Desk", location=(0, 2.6, 0), rotation_deg=(0, 0, 180), target_height=0.82)
        lib.spawn(scene, "furniture-kit/chairDesk.glb", "Rm_Chair", location=(0, 1.85, 0), rotation_deg=(0, 0, 0), target_height=0.95)
        lib.spawn(scene, "furniture-kit/laptop.glb", "Rm_Laptop", location=(-0.15, 2.62, 0.82), rotation_deg=(0, 0, 180), target_height=0.30)
        lib.spawn(scene, "food-kit/cup-coffee.glb", "Rm_Mug", location=(0.45, 2.55, 0.82), target_height=0.14)
        lib.spawn(scene, "furniture-kit/books.glb", "Rm_DeskBooks", location=(-0.62, 2.62, 0.82), target_height=0.20)
        lib.spawn(scene, "furniture-kit/bedDouble.glb", "Rm_Bed", location=(-2.6, 2.1, 0), rotation_deg=(0, 0, 90), target_height=0.85)
        lib.spawn(scene, "furniture-kit/sideTableDrawers.glb", "Rm_NightSt", location=(-2.6, 3.6, 0), rotation_deg=(0, 0, 90), target_height=0.65)
        lib.spawn(scene, "furniture-kit/lampRoundTable.glb", "Rm_Lamp", location=(-2.6, 3.6, 0.65), target_height=0.42)
        lib.spawn(scene, "furniture-kit/bookcaseOpen.glb", "Rm_Book", location=(2.6, 3.5, 0), rotation_deg=(0, 0, 180), target_height=2.1)
        lib.spawn(scene, "nature-kit/plant_bushDetailed.glb", "Rm_Plant", location=(2.8, 1.1, 0.42), target_height=1.1)
        add_cylinder(scene, "Rm_Pot", 0.22, 0.44, (2.8, 1.1, 0.22), mat=make_pbr_mat("Mat_RmPot", "#92400E"))
        kl = bpy.data.lights.new("RmKey", type="AREA")
        kl.energy = 380.0
        kl.size = 2.4
        kl.color = (1.0, 0.90, 0.76)
        ko = bpy.data.objects.new("RmKey", kl)
        ko.location = (1.2, -0.5, 3.2)
        ko.rotation_euler = (math.radians(35), 0, math.radians(15))
        scene.collection.objects.link(ko)

    elif env_type in (
        "police_station",
        "underwater_ocean",
        "living_room",
        "gym_fitness",
        "school_classroom",
        "subway_train",
        "bar_nightclub",
        "forest_camp",
        "mountain_snow",
        "shopping_mall",
    ):
        from world_sets_v5 import build_v5_environment
        world_anims.extend(build_v5_environment(scene, lib, env_type, time_of_day=time_of_day, weather=weather, env_opts=opts, seed=seed))

    elif env_type in (
        "hospital_hallway", "doctor_office", "operating_room", "medical_lab",
        "pharmacy_clinic", "bedroom_home", "apartment_interior", "bank_lobby",
        "hotel_corridor", "airplane_cabin",
    ):
        from world_sets_v81 import build_v81_environment
        world_anims.extend(build_v81_environment(scene, lib, env_type, time_of_day=time_of_day, weather=weather, env_opts=opts, seed=seed))

    elif env_type in (
        "real_estate_neighborhood", "data_center_ai", "luxury_mansion",
        "city_street_crowd", "news_studio_tv", "logistics_warehouse",
    ):
        from world_sets_v8 import build_v8_environment
        world_anims.extend(build_v8_environment(scene, lib, env_type, time_of_day=time_of_day, weather=weather, env_opts=opts, seed=seed))

    elif env_type in (
        "wall_street_floor", "bank_vault", "boardroom_exec", "shipping_port",
        "lonely_highway_night", "mystery_hotel_room", "neon_alley", "stormy_ship_deck",
        "physics_lab", "space_station", "robot_factory", "bridge_construction",
    ):
        from world_sets_v72 import build_v72_environment
        world_anims.extend(build_v72_environment(scene, lib, env_type, time_of_day=time_of_day, weather=weather, env_opts=opts, seed=seed))

    elif env_type in (
        "courtroom",
        "bank_vault",
        "hospital_er",
        "prison_cell",
        "supermarket",
        "cafe_restaurant",
        "airport_runway",
        "beach_tropical",
        "space_station",
        "factory_industrial",
    ):
        from world_sets_extra import build_extra_environment
        world_anims.extend(build_extra_environment(scene, lib, env_type, time_of_day=time_of_day, weather=weather, env_opts=opts, seed=seed))

    else:  # studio_cinema (broadcast stage with truss rig, glowing LED columns & reflective podium!)
        mat_floor = make_pbr_mat("Mat_StFloor", "#0B1120" if "dark" in time_of_day else "#CBD5E1", metallic=0.18, roughness=0.22)
        bpy.ops.mesh.primitive_plane_add(size=80.0, location=(0, 0, 0))
        bpy.context.active_object.data.materials.append(mat_floor)
        mat_truss = make_pbr_mat("Mat_StTruss", "#1E293B", metallic=0.75, roughness=0.3)
        mat_led_c = make_pbr_mat("Mat_StLEDC", "#38BDF8", emission="#38BDF8", emission_strength=4.5)
        mat_led_g = make_pbr_mat("Mat_StLEDG", "#F59E0B", emission="#F59E0B", emission_strength=4.0)
        # Sleek stage podium + curved back wall + overhead lighting truss + vertical LED accent pillars!
        add_cylinder(scene, "St_Podium", 2.2, 0.24, (0, 0, 0.12), mat=make_pbr_mat("Mat_StPod", "#1E293B", metallic=0.4, roughness=0.2), verts=36)
        bpy.ops.mesh.primitive_torus_add(major_radius=2.22, minor_radius=0.04, location=(0, 0, 0.25))
        bpy.context.active_object.data.materials.append(mat_led_g)
        add_box(scene, "St_BackWall", (14.0, 0.2, 6.2), (0, 5.5, 3.1), (0, 0, 0), make_pbr_mat("Mat_StBW", "#0F172A", roughness=0.5))
        add_box(scene, "St_TrussTop", (9.2, 0.28, 0.28), (0, 3.6, 4.4), (0, 0, 0), mat_truss)
        for sx, lmat in ((-3.4, mat_led_c), (-1.8, mat_led_g), (1.8, mat_led_g), (3.4, mat_led_c)):
            add_box(scene, f"St_Pillar_{sx}", (0.14, 0.14, 4.2), (sx, 4.8, 2.1), (0, 0, 0), lmat)
        for lx in (-2.4, 0.0, 2.4):
            add_cylinder(scene, f"St_SpotCan_{lx}", 0.16, 0.35, (lx, 3.5, 4.1), (45, 0, 0), mat_truss)
        for lname, en, col, loc, rot, sz in (
            ("StKey", 920.0, (1.0, 0.94, 0.86), (4.5, -5.0, 5.5), (52, 0, 38), 3.0),
            ("StFill", 350.0, (0.65, 0.82, 1.0), (-5.5, -3.5, 3.8), (62, 0, -52), 4.0),
            ("StRim", 680.0, (0.30, 0.75, 1.0), (0.0, 6.0, 4.5), (-55, 0, 0), 2.5),
        ):
            ld = bpy.data.lights.new(lname, type="AREA")
            ld.energy = en
            ld.color = col
            ld.size = sz
            lo = bpy.data.objects.new(lname, ld)
            lo.location = loc
            lo.rotation_euler = tuple(math.radians(a) for a in rot)
            scene.collection.objects.link(lo)

    # Motor v8.0: Enclose ALL indoor environments with real architectural ceilings + LED lights (ZERO sky indoors!)
    from world_sets_v8 import INDOOR_ENV_NAMES, add_indoor_ceiling
    if env_type in INDOOR_ENV_NAMES:
        is_ind = env_type in ("bank_vault", "robot_factory", "factory_industrial", "logistics_warehouse", "data_center_ai", "news_studio_tv", "space_station")
        is_dk = env_type in ("bar_nightclub", "police_station", "prison_cell", "data_center_ai", "news_studio_tv", "mystery_hotel_room", "space_station")
        c_h = 6.2 if env_type in ("wall_street_floor", "shopping_mall", "logistics_warehouse", "robot_factory") else 5.0
        add_indoor_ceiling(scene, width=28.0, depth=28.0, height=c_h, center_y=6.0, industrial=is_ind, dark=is_dk)

    # 3D Rain streaks if weather == "rain" (only outdoors!)
    if weather == "rain" and env_type not in INDOOR_ENV_NAMES:
        mat_rain = make_pbr_mat("Mat_Rain", "#CBD5E1", roughness=0.1, emission="#94A3B8", emission_strength=0.9, alpha=0.55)
        drops = []
        for r_i in range(95):
            rx, ry, rz = rng.uniform(-11, 11), rng.uniform(-18, 48), rng.uniform(0.5, 11)
            drop = add_cylinder(scene, f"Rain_{r_i}", 0.010, 0.65, (rx, ry, rz), (7, 0, 0), mat_rain, verts=6)
            drops.append((drop, rx, ry, rz, rng.uniform(11, 16)))
        world_anims.append(("rain", drops, 0.0))

    return world_anims


def build_props_v2(scene, lib, props_cfg):
    """Multi-channel animated 3D props: cash_rain, road_arrow, finance_bars, gold_coins,
    3d_text_banner, anatomy_heart, anatomy_brain, dna_helix, glb, spotlight_ring.
    """
    animated = []
    rng = random.Random(777)

    for idx, p in enumerate(props_cfg or []):
        ptype = p.get("type", "glb")
        if ptype == "glb":
            ob = lib.spawn(scene, p["model"], p.get("name", f"Prop_{idx}"), location=p.get("pos", [0, 0, 0]), rotation_deg=p.get("rot_deg", [0, 0, 0]), target_height=p.get("height", 1.5))
            if ob and p.get("spin_dps"):
                animated.append(("spin", ob, float(p["spin_dps"])))

        elif ptype == "cash_rain":
            # Dramatic exploding fountain & falling rain of green dollar bills!
            center = Vector(p.get("pos", [0, 0, 2.5]))
            mat_dol = make_dollar_mat(f"Mat_RainDol_{idx}")
            bills = []
            for b_i in range(int(p.get("count", 85))):
                bx = center.x + rng.uniform(-2.6, 2.6)
                by = center.y + rng.uniform(-2.2, 2.2)
                bz = center.z + rng.uniform(0.0, 5.2)
                bill = add_box(scene, f"BillR_{idx}_{b_i}", (0.24, 0.11, 0.008), (bx, by, bz), (rng.uniform(0, 180), rng.uniform(0, 180), rng.uniform(0, 180)), mat_dol)
                bills.append((bill, bx, by, bz, rng.uniform(1.4, 3.2), rng.uniform(0, 6.28)))
            animated.append(("cash_rain", bills, center.z - 2.2))

        elif ptype == "3d_text":
            col = p.get("color", "#FACC15")
            mat_t = make_pbr_mat(f"Mat_Txt3D_{idx}", col, metallic=0.65, roughness=0.22, emission=col, emission_strength=float(p.get("emission", 1.8)))
            ob = add_text_3d(
                scene,
                f"Text3D_{idx}",
                p.get("text", "FACTORY CLIP"),
                location=p.get("pos", [0, 0, 2.2]),
                rotation_deg=p.get("rot_deg", [90, 0, 0]),
                size=float(p.get("size", 0.85)),
                extrude=float(p.get("extrude", 0.08)),
                mat=mat_t,
            )
            animated.append(("pop_in", ob, 1.0))

        elif ptype == "finance_bars":
            vals = p.get("values", [0.9, 1.6, 2.5, 3.8, 5.4])
            base_pos = Vector(p.get("pos", [0, 0, 0]))
            spacing = float(p.get("spacing", 1.1))
            col = p.get("color", "#10B981")
            mat_bar = make_pbr_mat(f"Mat_FinBar_{idx}", col, metallic=0.72, roughness=0.18, coat=0.6, emission=col, emission_strength=1.35)
            start_x = base_pos.x - (len(vals) - 1) * spacing * 0.5
            bars = []
            for b_i, val in enumerate(vals):
                bar = add_box(scene, f"FinBar_{idx}_{b_i}", (0.72, 0.72, 1.0), (start_x + b_i * spacing, base_pos.y, base_pos.z + 0.5), (0, 0, 0), mat_bar, bevel=0.04)
                bars.append((bar, float(val), base_pos.z))
            animated.append(("grow_bars", bars, 0.0))

        elif ptype == "gold_stack":
            # Gold bullion bars + spinning gold coins for Capital Mindset!
            base = Vector(p.get("pos", [0, 0, 0]))
            mat_gold = make_pbr_mat(f"Mat_Gold_{idx}", "#F59E0B", metallic=0.95, roughness=0.14, coat=0.5, emission="#F59E0B", emission_strength=0.25)
            grp = bpy.data.objects.new(f"GoldGrp_{idx}", None)
            grp.location = base
            scene.collection.objects.link(grp)
            for row, cnt in ((0, 3), (1, 2), (2, 1)):
                for k in range(cnt):
                    gx = (k - (cnt - 1) * 0.5) * 0.62
                    add_box(scene, f"Bar_{idx}_{row}_{k}", (0.54, 1.25, 0.28), (gx, 0, 0.14 + row * 0.28), (0, 0, 0), mat_gold, grp, bevel=0.04)
            animated.append(("spin", grp, 22.0))

        elif ptype == "anatomy_heart":
            # Beating 3D stylized anatomical heart with glowing arteries (Mundo Curioso 3D!)
            base = Vector(p.get("pos", [0, 0, 1.6]))
            root = bpy.data.objects.new(f"Heart_{idx}", None)
            root.location = base
            scene.collection.objects.link(root)
            mat_h = make_pbr_mat(f"Mat_Heart_{idx}", "#DC2626", roughness=0.25, coat=0.75, emission="#991B1B", emission_strength=0.45)
            mat_v = make_pbr_mat(f"Mat_Vein_{idx}", "#2563EB", roughness=0.3, emission="#3B82F6", emission_strength=0.6)
            add_sphere(scene, f"HLobeL_{idx}", 0.52, (-0.24, 0, 0.15), (0.95, 0.85, 1.15), mat_h, root, segs=24)
            add_sphere(scene, f"HLobeR_{idx}", 0.46, (0.24, 0, 0.12), (0.92, 0.85, 1.12), mat_h, root, segs=24)
            add_sphere(scene, f"HApex_{idx}", 0.44, (0.04, 0, -0.35), (0.85, 0.78, 1.25), mat_h, root, segs=24)
            add_cylinder(scene, f"HAorta_{idx}", 0.14, 0.65, (-0.08, 0, 0.65), (0, 16, 0), mat_h, root)
            add_cylinder(scene, f"HVena_{idx}", 0.12, 0.58, (0.26, 0.05, 0.58), (0, -18, 0), mat_v, root)
            animated.append(("heartbeat", root, 1.0))

        elif ptype == "anatomy_brain":
            # Glowing 3D Brain with synaptic electric neon pulses firing!
            base = Vector(p.get("pos", [0, 0, 1.7]))
            root = bpy.data.objects.new(f"Brain_{idx}", None)
            root.location = base
            scene.collection.objects.link(root)
            mat_br = make_pbr_mat(f"Mat_Brain_{idx}", "#F472B6", roughness=0.38, coat=0.55, emission="#EC4899", emission_strength=0.3)
            mat_sp = make_pbr_mat(f"Mat_Synapse_{idx}", "#38BDF8", emission="#38BDF8", emission_strength=14.0)
            for s_i, sx in enumerate((-0.34, 0.34)):
                for k in range(7):
                    ang = k * 0.9
                    add_sphere(scene, f"BrG_{idx}_{s_i}_{k}", 0.32, (sx + math.cos(ang) * 0.10, math.sin(ang) * 0.38, math.cos(ang * 1.3) * 0.20), (0.9, 1.15, 0.88), mat_br, root, segs=16)
            sparks = []
            for k in range(10):
                sp = add_sphere(scene, f"Syn_{idx}_{k}", 0.065, (rng.uniform(-0.55, 0.55), rng.uniform(-0.55, 0.55), rng.uniform(-0.3, 0.45)), mat=mat_sp, parent=root, segs=10)
                sparks.append(sp)
            animated.append(("spin", root, 26.0))
            animated.append(("synapse", sparks, 0.0))

        elif ptype == "dna_helix":
            base = Vector(p.get("pos", [0, 0, 1.6]))
            root = bpy.data.objects.new(f"DNA_{idx}", None)
            root.location = base
            scene.collection.objects.link(root)
            mat_c1 = make_pbr_mat(f"Mat_DNA1_{idx}", "#38BDF8", metallic=0.3, roughness=0.2, emission="#38BDF8", emission_strength=2.2)
            mat_c2 = make_pbr_mat(f"Mat_DNA2_{idx}", "#A855F7", metallic=0.3, roughness=0.2, emission="#A855F7", emission_strength=2.2)
            mat_rg = make_pbr_mat(f"Mat_DNAR_{idx}", "#F8FAFC", roughness=0.3, emission="#E2E8F0", emission_strength=0.8)
            for k in range(14):
                z = (k - 6.5) * 0.24
                a = k * 0.52
                p1 = (math.cos(a) * 0.55, math.sin(a) * 0.55, z)
                p2 = (-math.cos(a) * 0.55, -math.sin(a) * 0.55, z)
                add_sphere(scene, f"D1_{idx}_{k}", 0.095, p1, mat=mat_c1, parent=root, segs=12)
                add_sphere(scene, f"D2_{idx}_{k}", 0.095, p2, mat=mat_c2, parent=root, segs=12)
                add_limb(scene, f"DR_{idx}_{k}", p1, p2, 0.032, mat_rg, root)
            animated.append(("spin", root, 42.0))

        elif ptype == "road_arrow":
            col = p.get("color", "#EF4444")
            mat = make_pbr_mat(f"Mat_Arrow_{idx}", col, roughness=0.2, emission=col, emission_strength=5.5)
            pts = [Vector(pt) for pt in p.get("points", [[0, 0, 0.25], [2.5, 12, 0.25]])]
            for s_i in range(len(pts) - 1):
                add_limb(scene, f"ArrowSeg_{idx}_{s_i}", pts[s_i], pts[s_i + 1], float(p.get("radius", 0.22)), mat, None)
            if len(pts) >= 2:
                d = (pts[-1] - pts[-2]).normalized()
                bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=float(p.get("head_r", 0.58)), depth=1.1, location=pts[-1] + d * 0.45)
                cone = bpy.context.active_object
                cone.rotation_mode = "QUATERNION"
                cone.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d)
                cone.data.materials.append(mat)
            animated.append(("pulse_emissive", mat, 5.5))

        elif ptype == "spotlight_cone":
            col = p.get("color", "#EF4444")
            mat = make_pbr_mat(f"Mat_Ring_{idx}", col, roughness=0.2, emission=col, emission_strength=6.5)
            bpy.ops.mesh.primitive_torus_add(major_radius=float(p.get("radius", 2.4)), minor_radius=0.10, location=p.get("pos", [0, 0, 0.14]))
            ring = bpy.context.active_object
            ring.data.materials.append(mat)
            animated.append(("pulse_scale", ring, 1.0))

    return animated
