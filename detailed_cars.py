"""Detailed Mid-Poly Stylized Cars with Hollow Interior, Transparent Glass Windshield,
Glowing Dashboard, Rotating Wheels, Tire Smoke, Crash Debris & Seated StickmanV2 Driver INSIDE!

Local convention (100% consistent):
  +Y = front of car
  -X = left (driver seat)
   Z = 0.0 exact ground contact under all 4 wheels
"""

import math
import random
import bpy
from mathutils import Euler, Vector

from mat_utils import add_box, add_cylinder, add_sphere, make_glass_mat, make_pbr_mat
from stickman_v2 import StickmanV2


class DetailedCar:
    def __init__(self, scene, cfg, idx=0):
        self.cfg = cfg
        self.name = cfg.get("name", f"DCar_{idx}")
        self.car_type = cfg.get("car_type", "sedan")  # sedan | suv | minivan | pickup | supercar | police | box_truck
        self.color = cfg.get("color", "#DC2626")
        self.start_pos = Vector(cfg.get("start_pos", [0, -15, 0]))
        self.end_pos = Vector(cfg.get("end_pos", [0, 20, 0]))
        self.rot_z_deg = float(cfg.get("rot_z_deg", 0.0))
        self.drift_x = float(cfg.get("drift_x", 0.0))
        self.drift_start_p = float(cfg.get("drift_start_p", 0.35))
        self.brake_at_p = cfg.get("brake_at_p")  # sudden brake stop for rear-end crash!
        self.headlights = bool(cfg.get("headlights", False))
        self.siren = (self.car_type == "police") or bool(cfg.get("siren", False))
        self.tire_smoke = bool(cfg.get("tire_smoke", False))
        self.engine_smoke = bool(cfg.get("engine_smoke", False))
        self.crash_debris = bool(cfg.get("crash_debris", False))
        self.crash_at_p = float(cfg.get("crash_at_p", 0.55))
        self.open_door = bool(cfg.get("open_door", False))
        self.scissor_doors = (self.car_type == "supercar") and bool(cfg.get("scissor_doors", True))

        self.root = bpy.data.objects.new(self.name, None)
        self.root.location = self.start_pos
        self.root.rotation_euler = Euler((0, 0, math.radians(self.rot_z_deg)), "XYZ")
        scene.collection.objects.link(self.root)

        # Materials
        is_super = self.car_type == "supercar"
        mat_paint = make_pbr_mat(f"Mat_{self.name}_Paint", self.color, metallic=0.35 if is_super else 0.18, roughness=0.14, coat=0.95, coat_roughness=0.04)
        mat_trim = make_pbr_mat(f"Mat_{self.name}_Trim", "#111827", metallic=0.1, roughness=0.45)
        mat_chrome = make_pbr_mat(f"Mat_{self.name}_Chrome", "#E2E8F0", metallic=0.92, roughness=0.15)
        mat_tire = make_pbr_mat(f"Mat_{self.name}_Tire", "#0B0D11", roughness=0.78)
        mat_seat = make_pbr_mat(f"Mat_{self.name}_Seat", "#7F1D1D" if self.color.upper() in ("#DC2626", "#EF4444") else "#1E293B", roughness=0.65)
        mat_glass = make_glass_mat(f"Mat_{self.name}_Glass", tint="#DBEAFE", alpha=0.20, roughness=0.04)
        mat_hl = make_pbr_mat(f"Mat_{self.name}_HL", "#FFFBEB", emission="#FFF7D6", emission_strength=14.0 if self.headlights else 2.5)
        mat_tl = make_pbr_mat(f"Mat_{self.name}_TL", "#EF4444", emission="#FF1E1E", emission_strength=10.0)
        mat_dash_glow = make_pbr_mat(f"Mat_{self.name}_DashG", "#38BDF8", emission="#38BDF8", emission_strength=5.0)

        # Proportions per car_type
        if self.car_type == "suv":
            w, l_hood, l_cab, l_trunk, h_body, h_roof = 1.92, 1.35, 2.25, 0.70, 0.94, 1.72
        elif self.car_type == "minivan":
            w, l_hood, l_cab, l_trunk, h_body, h_roof = 1.90, 1.05, 2.55, 0.55, 0.92, 1.74
        elif self.car_type == "pickup":
            w, l_hood, l_cab, l_trunk, h_body, h_roof = 2.02, 1.50, 1.70, 1.60, 1.02, 1.82
        elif self.car_type == "supercar":
            w, l_hood, l_cab, l_trunk, h_body, h_roof = 2.04, 1.55, 1.65, 1.15, 0.76, 1.34
        elif self.car_type == "box_truck":
            w, l_hood, l_cab, l_trunk, h_body, h_roof = 2.15, 0.85, 1.55, 3.20, 1.00, 2.55
        else:  # sedan / police
            w, l_hood, l_cab, l_trunk, h_body, h_roof = 1.86, 1.35, 1.75, 1.05, 0.84, 1.52

        total_l = l_hood + l_cab + l_trunk
        y_front = total_l * 0.5
        y_rear = -total_l * 0.5
        y_cab_front = y_front - l_hood
        y_cab_rear = y_rear + l_trunk
        y_cab_mid = (y_cab_front + y_cab_rear) * 0.5

        # 1. Lower Chassis / Floor Pan + Front Hood + Rear Trunk (HOLLOW in cabin!)
        # Floor pan
        add_box(scene, f"{self.name}_Floor", (w * 0.96, total_l * 0.94, 0.14), (0, 0, 0.30), (0, 0, 0), mat_trim, self.root)
        # Front engine hood
        add_box(scene, f"{self.name}_Hood", (w, l_hood, h_body - 0.28), (0, y_front - l_hood * 0.5, 0.28 + (h_body - 0.28) * 0.5), (0, 0, 0), mat_paint, self.root, bevel=0.06)
        # Rear trunk / bed / cargo box
        if self.car_type == "box_truck":
            add_box(scene, f"{self.name}_CargoBox", (w * 1.06, l_trunk, h_roof - 0.36), (0, y_rear + l_trunk * 0.5, 0.36 + (h_roof - 0.36) * 0.5), (0, 0, 0), mat_paint, self.root, bevel=0.04)
        elif self.car_type == "pickup":
            # Hollow pickup bed walls
            add_box(scene, f"{self.name}_BedL", (0.14, l_trunk, h_body - 0.34), (-w * 0.46, y_rear + l_trunk * 0.5, 0.34 + (h_body - 0.34) * 0.5), (0, 0, 0), mat_paint, self.root)
            add_box(scene, f"{self.name}_BedR", (0.14, l_trunk, h_body - 0.34), (w * 0.46, y_rear + l_trunk * 0.5, 0.34 + (h_body - 0.34) * 0.5), (0, 0, 0), mat_paint, self.root)
            add_box(scene, f"{self.name}_BedBack", (w, 0.14, h_body - 0.34), (0, y_rear + 0.07, 0.34 + (h_body - 0.34) * 0.5), (0, 0, 0), mat_paint, self.root)
        else:
            add_box(scene, f"{self.name}_Trunk", (w, l_trunk, h_body - 0.28), (0, y_rear + l_trunk * 0.5, 0.28 + (h_body - 0.28) * 0.5), (0, 0, 0), mat_paint, self.root, bevel=0.06)

        # Lower side doors (left driver door can open!)
        door_h = h_body - 0.28
        door_z = 0.28 + door_h * 0.5
        if self.scissor_doors:
            # Open gullwing/scissor supercar doors angled up!
            add_box(scene, f"{self.name}_DoorL", (0.10, l_cab * 0.88, door_h), (-w * 0.52, y_cab_mid + 0.15, door_z + 0.58), (48, -18, 0), mat_paint, self.root, bevel=0.03)
            add_box(scene, f"{self.name}_DoorR", (0.10, l_cab * 0.88, door_h), (w * 0.52, y_cab_mid + 0.15, door_z + 0.58), (48, 18, 0), mat_paint, self.root, bevel=0.03)
        elif self.open_door:
            add_box(scene, f"{self.name}_DoorLOpen", (0.10, l_cab * 0.55, door_h), (-w * 0.72, y_cab_front - 0.32, door_z), (0, 0, 58), mat_paint, self.root, bevel=0.03)
            add_box(scene, f"{self.name}_DoorR", (0.10, l_cab, door_h), (w * 0.48, y_cab_mid, door_z), (0, 0, 0), mat_paint, self.root, bevel=0.03)
        else:
            add_box(scene, f"{self.name}_DoorL", (0.10, l_cab, door_h), (-w * 0.48, y_cab_mid, door_z), (0, 0, 0), mat_paint, self.root, bevel=0.03)
            add_box(scene, f"{self.name}_DoorR", (0.10, l_cab, door_h), (w * 0.48, y_cab_mid, door_z), (0, 0, 0), mat_paint, self.root, bevel=0.03)

        # 2. Hollow Cabin Pillars + Roof + Transparent Glass Windshield!
        cab_h = h_roof - h_body
        roof_y_f = y_cab_front - 0.26
        roof_y_r = y_cab_rear + (0.05 if self.car_type in ("suv", "minivan", "box_truck") else 0.22)
        roof_len = max(0.75, roof_y_f - roof_y_r)
        roof_mid = (roof_y_f + roof_y_r) * 0.5
        roof_w = w * 0.86

        # Thin roof panel
        roof_mat = make_pbr_mat(f"Mat_{self.name}_Roof", "#FFFFFF", roughness=0.18, coat=0.8) if self.car_type == "police" else mat_paint
        add_box(scene, f"{self.name}_Roof", (roof_w, roof_len, 0.08), (0, roof_mid, h_roof - 0.04), (0, 0, 0), roof_mat, self.root, bevel=0.025)

        # 4 Thin structural pillars (A-pillars slanted, C-pillars rear)
        for side, sx in (("L", -1), ("R", 1)):
            # Front A-pillar
            p1 = Vector((sx * w * 0.45, y_cab_front, h_body))
            p2 = Vector((sx * roof_w * 0.47, roof_y_f, h_roof - 0.04))
            self._add_pillar(scene, f"{self.name}_APil_{side}", p1, p2, 0.042, mat_trim)
            # Rear C-pillar
            p3 = Vector((sx * w * 0.45, y_cab_rear, h_body))
            p4 = Vector((sx * roof_w * 0.47, roof_y_r, h_roof - 0.04))
            self._add_pillar(scene, f"{self.name}_CPil_{side}", p3, p4, 0.048, mat_paint)

        # Transparent Glass Windshield (slanted clean pane!)
        ws_ang = math.degrees(math.atan2(y_cab_front - roof_y_f, cab_h))
        ws_len = math.hypot(y_cab_front - roof_y_f, cab_h)
        add_box(scene, f"{self.name}_Windshield", (roof_w * 0.96, 0.02, ws_len), (0, (y_cab_front + roof_y_f) * 0.5, h_body + cab_h * 0.5), (-ws_ang, 0, 0), mat_glass, self.root)

        # Side mirrors
        for side, sx in (("L", -1), ("R", 1)):
            add_box(scene, f"{self.name}_Mirror_{side}", (0.18, 0.10, 0.10), (sx * (w * 0.54), y_cab_front - 0.08, h_body + 0.04), (0, 0, 0), mat_paint, self.root, bevel=0.02)

        # 3. Real Interior: Seats, Glowing Dashboard, Steering Wheel!
        seat_y = y_cab_mid - 0.06
        for side, sx in (("L", -0.44), ("R", 0.44)):
            add_box(scene, f"{self.name}_SeatBase_{side}", (0.50, 0.52, 0.14), (sx, seat_y, 0.44), (0, 0, 0), mat_seat, self.root, bevel=0.03)
            add_box(scene, f"{self.name}_SeatBack_{side}", (0.48, 0.12, 0.56), (sx, seat_y - 0.24, 0.76), (-10, 0, 0), mat_seat, self.root, bevel=0.03)
        # Dashboard & glowing gauges
        add_box(scene, f"{self.name}_Dash", (w * 0.88, 0.36, 0.28), (0, y_cab_front - 0.16, h_body - 0.08), (0, 0, 0), mat_trim, self.root)
        add_box(scene, f"{self.name}_DashScreen", (0.28, 0.04, 0.14), (0.0, y_cab_front - 0.34, h_body + 0.02), (10, 0, 0), mat_dash_glow, self.root)
        # Steering wheel
        bpy.ops.mesh.primitive_torus_add(major_radius=0.16, minor_radius=0.020, location=(-0.44, y_cab_front - 0.34, h_body + 0.02), rotation=(math.radians(72), 0, 0))
        wh = bpy.context.active_object
        wh.name = f"{self.name}_Wheel"
        wh.data.materials.append(mat_trim)
        wh.parent = self.root

        # 4. Bumpers, Grille, Headlights, Tail Lights, License Plate
        add_box(scene, f"{self.name}_Grille", (w * 0.58, 0.08, 0.22), (0, y_front + 0.02, 0.48), (0, 0, 0), mat_trim, self.root)
        add_box(scene, f"{self.name}_PlateF", (0.36, 0.03, 0.14), (0, y_front + 0.04, 0.36), (0, 0, 0), mat_chrome, self.root)
        add_box(scene, f"{self.name}_PlateR", (0.36, 0.03, 0.14), (0, y_rear - 0.04, 0.44), (0, 0, 0), mat_chrome, self.root)
        for side, sx in (("L", -w * 0.34), ("R", w * 0.34)):
            add_box(scene, f"{self.name}_HL_{side}", (0.32, 0.06, 0.14), (sx, y_front + 0.02, 0.58), (0, 0, 0), mat_hl, self.root, bevel=0.02)
            add_box(scene, f"{self.name}_TL_{side}", (0.36, 0.06, 0.14), (sx, y_rear - 0.02, 0.60), (0, 0, 0), mat_tl, self.root, bevel=0.02)

        if self.headlights:
            for side, sx in (("L", -w * 0.34), ("R", w * 0.34)):
                spd = bpy.data.lights.new(f"{self.name}_Spot_{side}", type="SPOT")
                spd.energy = float(cfg.get("headlight_energy", 2200.0))
                spd.color = (1.0, 0.96, 0.85)
                spd.spot_size = math.radians(52)
                spd.spot_blend = 0.45
                sp = bpy.data.objects.new(f"{self.name}_Spot_{side}", spd)
                sp.location = (sx, y_front + 0.10, 0.58)
                sp.rotation_euler = (math.radians(82), 0, 0)
                sp.parent = self.root
                scene.collection.objects.link(sp)

        # Pickup LED roof light bar
        if self.car_type == "pickup":
            mat_led = make_pbr_mat(f"Mat_{self.name}_LED", "#FFFFFF", emission="#E0F2FE", emission_strength=16.0)
            add_box(scene, f"{self.name}_RoofLED", (roof_w * 0.76, 0.10, 0.08), (0, roof_y_f + 0.05, h_roof + 0.05), (0, 0, 0), mat_led, self.root)

        # Police siren bar + real flashing lights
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

        # 5. Four Wheels touching Z = 0.0 exactly!
        self.wheels = []
        wr = 0.36 if self.car_type in ("suv", "pickup", "box_truck") else 0.32
        wy_f = y_front - 0.68
        wy_r = y_rear + 0.68
        for side, sx in (("L", -w * 0.48), ("R", w * 0.48)):
            for pos_lbl, wy in (("F", wy_f), ("R", wy_r)):
                w_piv = bpy.data.objects.new(f"{self.name}_W_{pos_lbl}_{side}", None)
                w_piv.location = (sx, wy, wr)
                w_piv.parent = self.root
                scene.collection.objects.link(w_piv)
                add_cylinder(scene, f"{self.name}_Tire_{pos_lbl}_{side}", radius=wr, depth=0.24, location=(0, 0, 0), rotation_deg=(0, 90, 0), mat=mat_tire, parent=w_piv, verts=22)
                add_cylinder(scene, f"{self.name}_Rim_{pos_lbl}_{side}", radius=wr * 0.58, depth=0.255, location=(0, 0, 0), rotation_deg=(0, 90, 0), mat=mat_chrome, parent=w_piv, verts=14)
                self.wheels.append(w_piv)

        # 6. StickmanV2 Driver Seated INSIDE Cabin (NEVER on roof!)
        self.driver = None
        if cfg.get("driver"):
            dcfg = dict(cfg["driver"])
            dcfg["pose"] = "drive"
            dcfg.setdefault("scale", 0.72 if self.car_type == "supercar" else 0.80)
            self.driver = StickmanV2(scene, dcfg, idx=90 + idx)
            self.driver.root.parent = self.root
            # Seated mathematically inside cabin behind windshield & below roof!
            dz = 0.14 if self.car_type == "supercar" else (0.28 if self.car_type in ("suv", "pickup") else 0.20)
            self.driver.root.location = Vector((-0.44, seat_y + 0.02, dz))
            self.driver.start_pos = self.driver.root.location.copy()
            self.driver.end_pos = self.driver.root.location.copy()

        # 7. Tire Smoke, Engine Smoke & Crash Debris Particles
        self.smoke_puffs = []
        self.debris_bits = []
        rng = random.Random(500 + idx)
        if self.tire_smoke or self.engine_smoke:
            mat_sm = make_pbr_mat(f"Mat_{self.name}_Smoke", "#E2E8F0" if self.tire_smoke else "#64748B", roughness=0.92, alpha=0.52)
            count = 14 if self.tire_smoke else 10
            for k in range(count):
                r_s = rng.uniform(0.24, 0.55)
                base_loc = (rng.uniform(-0.75, 0.75), y_rear - rng.uniform(0.2, 2.2), 0.35 + k * 0.08) if self.tire_smoke else (rng.uniform(-0.35, 0.35), y_front - 0.5, h_body + 0.2 + k * 0.22)
                puff = add_sphere(scene, f"{self.name}_Sm_{k}", radius=r_s, location=base_loc, mat=mat_sm, parent=self.root, segs=12)
                self.smoke_puffs.append((puff, Vector(base_loc), rng.uniform(0.6, 1.4), k))

        if self.crash_debris:
            for k in range(18):
                bit = add_box(scene, f"{self.name}_Deb_{k}", (rng.uniform(0.08, 0.20), rng.uniform(0.08, 0.22), 0.04), (0, y_rear, 0.6), (0, 0, 0), mat_paint if k % 2 == 0 else mat_trim, self.root)
                vel = Vector((rng.uniform(-3.8, 3.8), rng.uniform(-3.2, 2.2), rng.uniform(2.5, 5.8)))
                self.debris_bits.append((bit, Vector((rng.uniform(-0.6, 0.6), y_rear, 0.55)), vel))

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

    def update(self, t_sec, progress):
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
        self.root.location = pos
        self.root.rotation_euler = (0, 0, math.radians(self.rot_z_deg + yaw_extra))

        # Spin wheels proportionally to travel distance
        dist = (self.end_pos - self.start_pos).length * eff_p
        for w in self.wheels:
            w.rotation_euler = (-dist / 0.34, 0, 0)

        # Animate smoke billows
        for puff, base_l, spd, k in self.smoke_puffs:
            cyc = (t_sec * spd + k * 0.21) % 1.0
            if self.tire_smoke:
                puff.location = base_l + Vector((math.sin(k + t_sec * 3) * 0.25, -cyc * 2.8, cyc * 1.1))
            else:
                puff.location = base_l + Vector((math.sin(k + t_sec * 2) * 0.35, -cyc * 0.4, cyc * 2.4))
            sc = 0.45 + cyc * 1.15
            puff.scale = (sc, sc, sc)

        # Animate crash debris flying out at crash_at_p
        for bit, origin, vel in self.debris_bits:
            if progress < self.crash_at_p:
                bit.scale = (0.001, 0.001, 0.001)
            else:
                dt_c = (progress - self.crash_at_p) * 2.5
                loc = origin + vel * dt_c + Vector((0, 0, -4.9 * dt_c * dt_c))
                loc.z = max(0.04, loc.z)
                bit.location = loc
                bit.rotation_euler = (dt_c * 7.0, dt_c * 5.0, dt_c * 9.0)
                bit.scale = (1.0, 1.0, 1.0)

        # Flashing police lights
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
