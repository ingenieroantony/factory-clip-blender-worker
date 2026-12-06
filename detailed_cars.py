"""Detailed Mid-Poly Stylized Cars v3 (ZERO-BUG GEOMETRY + AABB ANTI-CLIPPING PHYSICS):
- Windshield oriented mathematically along exact A-pillar vector (NEVER tilted forward!)
- Noise-free clean glass shader (Transparent + Glossy Fresnel mix — crisp in both EEVEE & Cycles!)
- Exposes half_length & half_width for exact frame-by-frame AABB collision solver (ZERO cars passing through!)
- Fine realistic crash debris shards (never giant blocks near lens)
"""

import math
import random
import bpy
from mathutils import Euler, Vector

from mat_utils import add_box, add_cylinder, add_sphere, make_pbr_mat
from stickman_v2 import StickmanV2


def make_clean_windshield_mat(name="Mat_CleanGlass"):
    """Noise-free glossy transparent car glass (looks ultra-crisp in EEVEE Next and Cycles!)."""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nodes, links = nt.nodes, nt.links
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial")
    mix = nodes.new("ShaderNodeMixShader")
    transp = nodes.new("ShaderNodeBsdfTransparent")
    transp.inputs["Color"].default_value = (0.86, 0.94, 1.0, 1.0)
    glossy = nodes.new("ShaderNodeBsdfGlossy")
    glossy.inputs["Color"].default_value = (0.85, 0.94, 1.0, 1.0)
    glossy.inputs["Roughness"].default_value = 0.04
    lw = nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.18
    links.new(lw.outputs["Facing"], mix.inputs["Fac"])
    links.new(transp.outputs["BSDF"], mix.inputs[1])
    links.new(glossy.outputs["BSDF"], mix.inputs[2])
    links.new(mix.outputs["Shader"], out.inputs["Surface"])
    # EEVEE alpha blending support
    try:
        mat.blend_method = "BLEND"
    except Exception:
        pass
    return mat


class DetailedCar:
    def __init__(self, scene, cfg, idx=0):
        self.cfg = cfg
        self.name = cfg.get("name", f"DCar_{idx}")
        self.car_type = cfg.get("car_type", "sedan")
        self.color = cfg.get("color", "#DC2626")
        self.start_pos = Vector(cfg.get("start_pos", [0, -15, 0]))
        self.end_pos = Vector(cfg.get("end_pos", [0, 20, 0]))
        self.rot_z_deg = float(cfg.get("rot_z_deg", 0.0))
        self.drift_x = float(cfg.get("drift_x", 0.0))
        self.drift_start_p = float(cfg.get("drift_start_p", 0.35))
        self.brake_at_p = cfg.get("brake_at_p")
        self.headlights = bool(cfg.get("headlights", False))
        self.siren = (self.car_type == "police") or bool(cfg.get("siren", False))
        self.tire_smoke = bool(cfg.get("tire_smoke", False))
        self.engine_smoke = bool(cfg.get("engine_smoke", False))
        self.crash_debris = bool(cfg.get("crash_debris", False))
        self.crash_at_p = float(cfg.get("crash_at_p", 0.55))
        self.open_door = bool(cfg.get("open_door", False))
        self.scissor_doors = (self.car_type == "supercar") and bool(cfg.get("scissor_doors", True))
        self.collided = False

        self.root = bpy.data.objects.new(self.name, None)
        self.root.location = self.start_pos
        self.root.rotation_euler = Euler((0, 0, math.radians(self.rot_z_deg)), "XYZ")
        scene.collection.objects.link(self.root)

        is_super = self.car_type == "supercar"
        mat_paint = make_pbr_mat(f"Mat_{self.name}_Paint", self.color, metallic=0.35 if is_super else 0.18, roughness=0.14, coat=0.95, coat_roughness=0.04)
        mat_trim = make_pbr_mat(f"Mat_{self.name}_Trim", "#111827", metallic=0.1, roughness=0.45)
        mat_chrome = make_pbr_mat(f"Mat_{self.name}_Chrome", "#E2E8F0", metallic=0.92, roughness=0.15)
        mat_tire = make_pbr_mat(f"Mat_{self.name}_Tire", "#0B0D11", roughness=0.78)
        mat_seat = make_pbr_mat(f"Mat_{self.name}_Seat", "#7F1D1D" if self.color.upper() in ("#DC2626", "#EF4444") else "#1E293B", roughness=0.65)
        mat_glass = make_clean_windshield_mat(f"Mat_{self.name}_Glass")
        mat_hl = make_pbr_mat(f"Mat_{self.name}_HL", "#FFFBEB", emission="#FFF7D6", emission_strength=14.0 if self.headlights else 2.5)
        mat_tl = make_pbr_mat(f"Mat_{self.name}_TL", "#EF4444", emission="#FF1E1E", emission_strength=10.0)
        mat_dash_glow = make_pbr_mat(f"Mat_{self.name}_DashG", "#38BDF8", emission="#38BDF8", emission_strength=5.0)

        if self.car_type == "suv":
            w, l_hood, l_cab, l_trunk, h_body, h_roof = 1.92, 1.35, 2.25, 0.70, 0.94, 1.72
        elif self.car_type == "minivan":
            w, l_hood, l_cab, l_trunk, h_body, h_roof = 1.90, 1.05, 2.55, 0.55, 0.92, 1.74
        elif self.car_type == "pickup":
            w, l_hood, l_cab, l_trunk, h_body, h_roof = 2.02, 1.50, 1.70, 1.60, 1.02, 1.82
        elif self.car_type == "supercar":
            w, l_hood, l_cab, l_trunk, h_body, h_roof = 2.04, 1.55, 1.65, 1.15, 0.76, 1.36
        elif self.car_type == "box_truck":
            w, l_hood, l_cab, l_trunk, h_body, h_roof = 2.15, 0.85, 1.55, 3.20, 1.00, 2.55
        else:
            w, l_hood, l_cab, l_trunk, h_body, h_roof = 1.86, 1.35, 1.75, 1.05, 0.84, 1.52

        total_l = l_hood + l_cab + l_trunk
        self.half_length = total_l * 0.5 + 0.08
        self.half_width = w * 0.5 + 0.06
        y_front = total_l * 0.5
        y_rear = -total_l * 0.5
        y_cab_front = y_front - l_hood
        y_cab_rear = y_rear + l_trunk
        y_cab_mid = (y_cab_front + y_cab_rear) * 0.5

        # 1. Floor, Hood, Trunk/Cargo, Doors
        add_box(scene, f"{self.name}_Floor", (w * 0.96, total_l * 0.94, 0.14), (0, 0, 0.30), (0, 0, 0), mat_trim, self.root)
        add_box(scene, f"{self.name}_Hood", (w, l_hood, h_body - 0.28), (0, y_front - l_hood * 0.5, 0.28 + (h_body - 0.28) * 0.5), (0, 0, 0), mat_paint, self.root, bevel=0.06)

        if self.car_type == "box_truck":
            add_box(scene, f"{self.name}_CargoBox", (w * 1.06, l_trunk, h_roof - 0.36), (0, y_rear + l_trunk * 0.5, 0.36 + (h_roof - 0.36) * 0.5), (0, 0, 0), mat_paint, self.root, bevel=0.04)
        elif self.car_type == "pickup":
            add_box(scene, f"{self.name}_BedL", (0.14, l_trunk, h_body - 0.34), (-w * 0.46, y_rear + l_trunk * 0.5, 0.34 + (h_body - 0.34) * 0.5), (0, 0, 0), mat_paint, self.root)
            add_box(scene, f"{self.name}_BedR", (0.14, l_trunk, h_body - 0.34), (w * 0.46, y_rear + l_trunk * 0.5, 0.34 + (h_body - 0.34) * 0.5), (0, 0, 0), mat_paint, self.root)
            add_box(scene, f"{self.name}_BedBack", (w, 0.14, h_body - 0.34), (0, y_rear + 0.07, 0.34 + (h_body - 0.34) * 0.5), (0, 0, 0), mat_paint, self.root)
        else:
            add_box(scene, f"{self.name}_Trunk", (w, l_trunk, h_body - 0.28), (0, y_rear + l_trunk * 0.5, 0.28 + (h_body - 0.28) * 0.5), (0, 0, 0), mat_paint, self.root, bevel=0.06)

        door_h = h_body - 0.28
        door_z = 0.28 + door_h * 0.5
        if self.scissor_doors:
            add_box(scene, f"{self.name}_DoorL", (0.10, l_cab * 0.88, door_h), (-w * 0.52, y_cab_mid + 0.15, door_z + 0.58), (48, -18, 0), mat_paint, self.root, bevel=0.03)
            add_box(scene, f"{self.name}_DoorR", (0.10, l_cab * 0.88, door_h), (w * 0.52, y_cab_mid + 0.15, door_z + 0.58), (48, 18, 0), mat_paint, self.root, bevel=0.03)
        elif self.open_door:
            add_box(scene, f"{self.name}_DoorLOpen", (0.10, l_cab * 0.55, door_h), (-w * 0.72, y_cab_front - 0.32, door_z), (0, 0, 58), mat_paint, self.root, bevel=0.03)
            add_box(scene, f"{self.name}_DoorR", (0.10, l_cab, door_h), (w * 0.48, y_cab_mid, door_z), (0, 0, 0), mat_paint, self.root, bevel=0.03)
        else:
            add_box(scene, f"{self.name}_DoorL", (0.10, l_cab, door_h), (-w * 0.48, y_cab_mid, door_z), (0, 0, 0), mat_paint, self.root, bevel=0.03)
            add_box(scene, f"{self.name}_DoorR", (0.10, l_cab, door_h), (w * 0.48, y_cab_mid, door_z), (0, 0, 0), mat_paint, self.root, bevel=0.03)

        # 2. Cabin Pillars, Roof & MATHEMATICALLY EXACT SLANTED WINDSHIELD (aligned directly to A-pillar vector!)
        cab_h = h_roof - h_body
        roof_y_f = y_cab_front - 0.30
        roof_y_r = y_cab_rear + (0.06 if self.car_type in ("suv", "minivan", "box_truck") else 0.24)
        roof_len = max(0.75, roof_y_f - roof_y_r)
        roof_mid = (roof_y_f + roof_y_r) * 0.5
        roof_w = w * 0.88

        roof_mat = make_pbr_mat(f"Mat_{self.name}_Roof", "#FFFFFF", roughness=0.18, coat=0.8) if self.car_type == "police" else mat_paint
        add_box(scene, f"{self.name}_Roof", (roof_w, roof_len, 0.08), (0, roof_mid, h_roof - 0.04), (0, 0, 0), roof_mat, self.root, bevel=0.025)

        for side, sx in (("L", -1), ("R", 1)):
            p1 = Vector((sx * w * 0.45, y_cab_front, h_body))
            p2 = Vector((sx * roof_w * 0.47, roof_y_f, h_roof - 0.04))
            self._add_pillar(scene, f"{self.name}_APil_{side}", p1, p2, 0.042, mat_trim)
            p3 = Vector((sx * w * 0.45, y_cab_rear, h_body))
            p4 = Vector((sx * roof_w * 0.47, roof_y_r, h_roof - 0.04))
            self._add_pillar(scene, f"{self.name}_CPil_{side}", p3, p4, 0.048, mat_paint)

        # Exact vector-aligned windshield pane from bottom (y_cab_front, h_body) to top (roof_y_f, h_roof-0.04)!
        ws_bot = Vector((0, y_cab_front, h_body))
        ws_top = Vector((0, roof_y_f, h_roof - 0.04))
        ws_vec = ws_top - ws_bot
        ws_mid = (ws_bot + ws_top) * 0.5
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=ws_mid)
        ws_ob = bpy.context.active_object
        ws_ob.name = f"{self.name}_Windshield"
        ws_ob.scale = (roof_w * 0.94, 0.016, ws_vec.length)
        ws_ob.rotation_mode = "QUATERNION"
        ws_ob.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(ws_vec.normalized())
        ws_ob.data.materials.append(mat_glass)
        ws_ob.parent = self.root

        # Rear windshield also mathematically aligned along C-pillars!
        rw_bot = Vector((0, y_cab_rear, h_body))
        rw_top = Vector((0, roof_y_r, h_roof - 0.04))
        rw_vec = rw_top - rw_bot
        if self.car_type != "box_truck":
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(rw_bot + rw_top) * 0.5)
            rw_ob = bpy.context.active_object
            rw_ob.name = f"{self.name}_RearGlass"
            rw_ob.scale = (roof_w * 0.92, 0.016, rw_vec.length)
            rw_ob.rotation_mode = "QUATERNION"
            rw_ob.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(rw_vec.normalized())
            rw_ob.data.materials.append(mat_glass)
            rw_ob.parent = self.root

        for side, sx in (("L", -1), ("R", 1)):
            add_box(scene, f"{self.name}_Mirror_{side}", (0.18, 0.10, 0.10), (sx * (w * 0.54), y_cab_front - 0.08, h_body + 0.04), (0, 0, 0), mat_paint, self.root, bevel=0.02)

        # 3. Interior Seats, Dashboard, Steering Wheel
        seat_y = y_cab_mid - 0.06
        for side, sx in (("L", -0.44), ("R", 0.44)):
            add_box(scene, f"{self.name}_SeatBase_{side}", (0.50, 0.52, 0.14), (sx, seat_y, 0.44), (0, 0, 0), mat_seat, self.root, bevel=0.03)
            add_box(scene, f"{self.name}_SeatBack_{side}", (0.48, 0.12, 0.56), (sx, seat_y - 0.24, 0.76), (-10, 0, 0), mat_seat, self.root, bevel=0.03)
        add_box(scene, f"{self.name}_Dash", (w * 0.88, 0.36, 0.28), (0, y_cab_front - 0.16, h_body - 0.08), (0, 0, 0), mat_trim, self.root)
        add_box(scene, f"{self.name}_DashScreen", (0.28, 0.04, 0.14), (0.0, y_cab_front - 0.34, h_body + 0.02), (10, 0, 0), mat_dash_glow, self.root)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.16, minor_radius=0.020, location=(-0.44, y_cab_front - 0.34, h_body + 0.02), rotation=(math.radians(72), 0, 0))
        wh = bpy.context.active_object
        wh.data.materials.append(mat_trim)
        wh.parent = self.root

        # 4. Grille, Plates, Headlights, Tail Lights
        add_box(scene, f"{self.name}_Grille", (w * 0.58, 0.08, 0.22), (0, y_front + 0.02, 0.48), (0, 0, 0), mat_trim, self.root)
        add_box(scene, f"{self.name}_PlateF", (0.36, 0.03, 0.14), (0, y_front + 0.04, 0.36), (0, 0, 0), mat_chrome, self.root)
        add_box(scene, f"{self.name}_PlateR", (0.36, 0.03, 0.14), (0, y_rear - 0.04, 0.44), (0, 0, 0), mat_chrome, self.root)
        for side, sx in (("L", -w * 0.34), ("R", w * 0.34)):
            add_box(scene, f"{self.name}_HL_{side}", (0.32, 0.06, 0.14), (sx, y_front + 0.02, 0.58), (0, 0, 0), mat_hl, self.root, bevel=0.02)
            add_box(scene, f"{self.name}_TL_{side}", (0.36, 0.06, 0.14), (sx, y_rear - 0.02, 0.60), (0, 0, 0), mat_tl, self.root, bevel=0.02)

        if self.headlights:
            for side, sx in (("L", -w * 0.34), ("R", w * 0.34)):
                spd = bpy.data.lights.new(f"{self.name}_Spot_{side}", type="SPOT")
                spd.energy = float(cfg.get("headlight_energy", 2000.0))
                spd.color = (1.0, 0.96, 0.85)
                spd.spot_size = math.radians(52)
                spd.spot_blend = 0.45
                sp = bpy.data.objects.new(f"{self.name}_Spot_{side}", spd)
                sp.location = (sx, y_front + 0.10, 0.58)
                sp.rotation_euler = (math.radians(82), 0, 0)
                sp.parent = self.root
                scene.collection.objects.link(sp)

        if self.car_type == "pickup":
            mat_led = make_pbr_mat(f"Mat_{self.name}_LED", "#FFFFFF", emission="#E0F2FE", emission_strength=14.0)
            add_box(scene, f"{self.name}_RoofLED", (roof_w * 0.76, 0.10, 0.08), (0, roof_y_f + 0.05, h_roof + 0.05), (0, 0, 0), mat_led, self.root)

        self.siren_r_light = self.siren_b_light = self.siren_r_mat = self.siren_b_mat = None
        if self.siren:
            self.siren_r_mat = make_pbr_mat(f"Mat_{self.name}_SirR", "#EF4444", emission="#FF1E1E", emission_strength=28.0)
            self.siren_b_mat = make_pbr_mat(f"Mat_{self.name}_SirB", "#3B82F6", emission="#1D7CFF", emission_strength=28.0)
            add_box(scene, f"{self.name}_BarR", (0.34, 0.18, 0.11), (-0.24, roof_mid, h_roof + 0.06), (0, 0, 0), self.siren_r_mat, self.root)
            add_box(scene, f"{self.name}_BarB", (0.34, 0.18, 0.11), (0.24, roof_mid, h_roof + 0.06), (0, 0, 0), self.siren_b_mat, self.root)
            for col, xoff, attr in (((1.0, 0.1, 0.1), -0.26, "siren_r_light"), ((0.1, 0.45, 1.0), 0.26, "siren_b_light")):
                ld = bpy.data.lights.new(f"{self.name}_{attr}", type="POINT")
                ld.color = col
                ld.energy = 1500.0
                lo = bpy.data.objects.new(f"{self.name}_{attr}", ld)
                lo.location = (xoff, roof_mid, h_roof + 0.28)
                lo.parent = self.root
                scene.collection.objects.link(lo)
                setattr(self, attr, lo)

        # 5. Four Wheels touching Z = 0.0
        self.wheels = []
        wr = 0.36 if self.car_type in ("suv", "pickup", "box_truck") else 0.32
        wy_f, wy_r = y_front - 0.68, y_rear + 0.68
        for side, sx in (("L", -w * 0.48), ("R", w * 0.48)):
            for pos_lbl, wy in (("F", wy_f), ("R", wy_r)):
                w_piv = bpy.data.objects.new(f"{self.name}_W_{pos_lbl}_{side}", None)
                w_piv.location = (sx, wy, wr)
                w_piv.parent = self.root
                scene.collection.objects.link(w_piv)
                add_cylinder(scene, f"{self.name}_Tire_{pos_lbl}_{side}", wr, 0.24, (0, 0, 0), (0, 90, 0), mat_tire, w_piv, verts=22)
                add_cylinder(scene, f"{self.name}_Rim_{pos_lbl}_{side}", wr * 0.58, 0.255, (0, 0, 0), (0, 90, 0), mat_chrome, w_piv, verts=14)
                self.wheels.append(w_piv)

        # 6. StickmanV2 Driver Seated INSIDE Cabin
        self.driver = None
        if cfg.get("driver"):
            dcfg = dict(cfg["driver"])
            dcfg["pose"] = "drive"
            dcfg.setdefault("scale", 0.72 if self.car_type == "supercar" else 0.80)
            self.driver = StickmanV2(scene, dcfg, idx=90 + idx)
            self.driver.root.parent = self.root
            dz = 0.14 if self.car_type == "supercar" else (0.28 if self.car_type in ("suv", "pickup") else 0.22)
            self.driver.root.location = Vector((-0.44, seat_y + 0.02, dz))
            self.driver.start_pos = self.driver.root.location.copy()
            self.driver.end_pos = self.driver.root.location.copy()

        # 7. Subtle Tire/Engine Smoke & FINE Crash Debris (never giant blocks near lens!)
        self.smoke_puffs = []
        self.debris_bits = []
        rng = random.Random(500 + idx)
        if self.tire_smoke or self.engine_smoke:
            mat_sm = make_pbr_mat(f"Mat_{self.name}_Smoke", "#E2E8F0" if self.tire_smoke else "#64748B", roughness=0.92, alpha=0.45)
            for k in range(10):
                r_s = rng.uniform(0.18, 0.42)
                base_loc = (rng.uniform(-0.7, 0.7), y_rear - rng.uniform(0.2, 1.8), 0.30 + k * 0.07) if self.tire_smoke else (rng.uniform(-0.3, 0.3), y_front - 0.5, h_body + 0.2 + k * 0.20)
                puff = add_sphere(scene, f"{self.name}_Sm_{k}", r_s, base_loc, mat=mat_sm, parent=self.root, segs=12)
                self.smoke_puffs.append((puff, Vector(base_loc), rng.uniform(0.6, 1.3), k))

        if self.crash_debris:
            for k in range(14):
                sz_b = (rng.uniform(0.05, 0.11), rng.uniform(0.05, 0.12), 0.022)
                bit = add_box(scene, f"{self.name}_Deb_{k}", sz_b, (0, y_rear, 0.55), (0, 0, 0), mat_paint if k % 2 == 0 else mat_trim, self.root)
                vel = Vector((rng.uniform(-1.5, 1.5), rng.uniform(-1.6, 0.6), rng.uniform(1.8, 3.6)))
                self.debris_bits.append((bit, Vector((rng.uniform(-0.5, 0.5), y_rear, 0.52)), vel, Vector(sz_b)))

    def _add_pillar(self, scene, name, p1, p2, r, mat):
        diff = p2 - p1
        mid = (p1 + p2) * 0.5
        bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=r, depth=diff.length, location=mid)
        ob = bpy.context.active_object
        ob.name = name
        ob.rotation_mode = "QUATERNION"
        ob.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(diff.normalized())
        ob.data.materials.append(mat)
        ob.parent = self.root

    def compute_desired_pos(self, progress):
        eff_p = progress
        if self.brake_at_p is not None and progress > float(self.brake_at_p):
            bp = float(self.brake_at_p)
            rem = (progress - bp) / max(0.01, 1.0 - bp)
            eff_p = bp + (1.0 - bp) * (1.0 - (1.0 - rem) ** 3) * 0.25

        pos = self.start_pos.lerp(self.end_pos, eff_p)
        yaw_extra = 0.0
        if abs(self.drift_x) > 0.01 and eff_p > self.drift_start_p:
            u = (eff_p - self.drift_start_p) / max(0.01, 1.0 - self.drift_start_p)
            s = u * u * (3.0 - 2.0 * u)
            pos.x += self.drift_x * s
            yaw_extra = -math.degrees(math.atan2(self.drift_x * 6.0 * u * (1.0 - u), 18.0))
        return pos, yaw_extra, eff_p

    def apply_state(self, t_sec, progress, pos, yaw_extra, eff_p):
        self.root.location = pos
        self.root.rotation_euler = (0, 0, math.radians(self.rot_z_deg + yaw_extra))

        dist = (pos - self.start_pos).length
        for w in self.wheels:
            w.rotation_euler = (-dist / 0.34, 0, 0)

        for puff, base_l, spd, k in self.smoke_puffs:
            cyc = (t_sec * spd + k * 0.21) % 1.0
            if self.tire_smoke:
                puff.location = base_l + Vector((math.sin(k + t_sec * 3) * 0.22, -cyc * 2.4, cyc * 0.9))
            else:
                puff.location = base_l + Vector((math.sin(k + t_sec * 2) * 0.28, -cyc * 0.35, cyc * 2.1))
            sc = 0.45 + cyc * 0.95
            puff.scale = (sc, sc, sc)

        for bit, origin, vel, base_sc in self.debris_bits:
            if progress < self.crash_at_p and not self.collided:
                bit.scale = (0.001, 0.001, 0.001)
            else:
                dt_c = max(0.0, (progress - self.crash_at_p) * 2.2)
                loc = origin + vel * dt_c + Vector((0, 0, -4.9 * dt_c * dt_c))
                loc.z = max(0.03, loc.z)
                bit.location = loc
                bit.rotation_euler = (dt_c * 7.0, dt_c * 5.0, dt_c * 9.0)
                bit.scale = base_sc

        if self.siren and self.siren_r_light and self.siren_b_light:
            ph = int(t_sec * 7.5) % 2
            self.siren_r_light.data.energy = 1800.0 if ph == 0 else 60.0
            self.siren_b_light.data.energy = 1800.0 if ph == 1 else 60.0
            br = next(n for n in self.siren_r_mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
            bb = next(n for n in self.siren_b_mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
            br.inputs["Emission Strength"].default_value = 34.0 if ph == 0 else 2.0
            bb.inputs["Emission Strength"].default_value = 34.0 if ph == 1 else 2.0

        if self.driver:
            self.driver.update(t_sec, progress)
