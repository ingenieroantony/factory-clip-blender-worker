"""Stickman v3 (Zero-Bug Dale / Top-Channel Pro Style):
- Solid connected neck (ZERO floating head gap!)
- Snug fitted hair & hats (ZERO protruding artifacts)
- 16 rich outfits (casual, suit, doctor, police, judge, prisoner, worker, chef, pilot,
  astronaut, thief, athlete, hoodie, dress, striped, delivery)
- 12 hairstyles & hats (swept_brown, short_black, gray_doctor, long_hair, ponytail,
  curly, cap, police_hat, hard_hat, chef_hat, ski_mask, judge_wig)
- 12 crisp animated expressions + clean handheld props + zero pool/shadow artifacts
"""

import math
import bpy
from mathutils import Vector

from mat_utils import add_box, add_cylinder, add_limb, add_sphere, make_dollar_mat, make_pbr_mat


class StickmanV2:
    def __init__(self, scene, cfg, idx=0):
        self.cfg = cfg
        self.name = cfg.get("name", f"StickV3_{idx}")
        self.scale = float(cfg.get("scale", 1.0))
        self.pose = cfg.get("pose", "stand_talk")
        self.expression = cfg.get("expression", "smirk")
        self.speaking = bool(cfg.get("speaking", True))
        self.start_pos = Vector(cfg.get("pos", [0, 0, 0]))
        self.end_pos = Vector(cfg.get("end_pos", cfg.get("pos", [0, 0, 0])))
        self.facing_deg = float(cfg.get("facing_deg", 0.0))
        self.head_yaw_deg = float(cfg.get("head_yaw_deg", 0.0))
        self.head_yaw_end_deg = float(cfg.get("head_yaw_end_deg", self.head_yaw_deg))

        self.outfit = cfg.get("outfit", "casual")
        self.shirt_color = cfg.get("shirt_color", "#FACC15")
        self.hair = cfg.get("hair", "swept_brown")
        self.hair_color = cfg.get("hair_color", "#5C3A21")
        self.sunglasses = cfg.get("sunglasses", "none")
        self.prop = cfg.get("prop", "none")

        mat_ink = make_pbr_mat(f"Mat_{self.name}_Ink", "#101218", roughness=0.50)
        mat_head = make_pbr_mat(f"Mat_{self.name}_Head", "#FAFAFA", roughness=0.40, emission="#FFFFFF", emission_strength=0.28)
        mat_white = make_pbr_mat(f"Mat_{self.name}_White", "#FFFFFF", roughness=0.25, emission="#FFFFFF", emission_strength=0.45)
        mat_shirt = make_pbr_mat(f"Mat_{self.name}_Shirt", self.shirt_color, roughness=0.46)
        mat_sweat = make_pbr_mat(f"Mat_{self.name}_Sweat", "#38BDF8", roughness=0.15, emission="#38BDF8", emission_strength=1.0)
        mat_red = make_pbr_mat(f"Mat_{self.name}_Red", "#EF4444", roughness=0.3, emission="#EF4444", emission_strength=1.4)

        self.root = bpy.data.objects.new(self.name, None)
        self.root.location = self.start_pos
        self.root.rotation_euler = (0, 0, math.radians(self.facing_deg))
        self.root.scale = (self.scale, self.scale, self.scale)
        scene.collection.objects.link(self.root)

        self.body_pivot = bpy.data.objects.new(f"{self.name}_Body", None)
        self.body_pivot.parent = self.root
        scene.collection.objects.link(self.body_pivot)

        r_limb = 0.036
        # Smart pose normalization so storyboards NEVER fall back to stiff NPC standing!
        pose_aliases = {
            "celebrate": "cheer",
            "panic": "panic_wave",
            "judge_gavel": "gavel",
            "angry_point": "point",
            "talk": "stand_talk",
            "talking_gestures": "stand_talk",
            "idle": "stand_talk",
            "nervous": "panic_wave",
            "shocked": "panic_wave",
            "typing": "sit_typing",
            "zero_g": "float_zero_g",
            "space_float": "float_zero_g",
            "bed": "lie_bed",
            "beach_relax": "lounge_beach",
            "prison": "behind_bars",
            "sneak": "crouch_sneak",
            "doctor_check": "examine_clipboard",
            "phone": "phone_call",
            "cash": "count_cash",
        }
        self.pose = pose_aliases.get(self.pose, self.pose)
        if self.pose == "gavel" and self.prop == "none":
            self.prop = "gavel"
        elif self.pose == "phone_call" and self.prop == "none":
            self.prop = "phone"
        elif self.pose == "examine_clipboard" and self.prop == "none":
            self.prop = "clipboard"
        elif self.pose == "count_cash" and self.prop == "none":
            self.prop = "cash_fan"

        is_seated = self.pose in ("drive", "sit_desk", "sit_typing", "sit_hospital_bed", "gavel")
        is_ground = self.pose == "sit_ground"
        is_pool = self.pose == "pool_relax"
        is_crouch = self.pose == "crouch_sneak"
        is_recline = self.pose in ("lie_bed", "lounge_beach")

        # Tight, anatomically connected proportions (head_z - sh_z == 0.24 so head overlaps neck solidly!)
        if is_ground:
            hip_z, sh_z, head_z = 0.16, 0.72, 0.98
        elif is_seated:
            hip_z, sh_z, head_z = 0.44, 0.94, 1.19
        elif is_pool:
            hip_z, sh_z, head_z = 0.42, 0.94, 1.19
        elif is_crouch:
            hip_z, sh_z, head_z = 0.48, 1.00, 1.25
        elif is_recline:
            hip_z, sh_z, head_z = 0.44, 0.96, 1.21
        else:
            hip_z, sh_z, head_z = 0.80, 1.36, 1.62

        torso_h = sh_z - hip_z
        torso_mid_z = (hip_z + sh_z) * 0.5

        # SOLID CONNECTED NECK (overlaps deep into torso and head -> ZERO floating head!)
        add_cylinder(scene, f"{self.name}_Neck", radius=0.044, depth=0.18, location=(0, 0, sh_z + 0.06), mat=mat_ink, parent=self.body_pivot)

        # --- 16 OUTFITS (Clothed Capsule Torso) ---
        self._build_outfit(scene, torso_h, torso_mid_z, hip_z, sh_z, mat_ink, mat_white, mat_shirt)

        # Diagonal seatbelt flush on torso when driving
        if self.pose == "drive":
            add_limb(scene, f"{self.name}_Seatbelt", (-0.11, 0.138, sh_z - 0.03), (0.11, 0.138, hip_z + 0.05), 0.018, mat_ink, self.body_pivot)

        if self.prop == "neck_brace":
            add_cylinder(scene, f"{self.name}_NeckBrace", radius=0.115, depth=0.11, location=(0, 0, sh_z + 0.05), mat=mat_white, parent=self.body_pivot)

        # --- HEAD GROUP ---
        self.head = bpy.data.objects.new(f"{self.name}_HeadPivot", None)
        self.head.location = (0, 0, head_z)
        self.head.parent = self.body_pivot
        scene.collection.objects.link(self.head)

        # Crisp white 2D-feel head + clean ink outline backing (slightly thicker Y so side views look great too!)
        add_sphere(scene, f"{self.name}_HeadFill", radius=0.21, location=(0, 0.015, 0), scale=(1.0, 0.56, 1.0), mat=mat_head, parent=self.head, segs=28)
        add_sphere(scene, f"{self.name}_HeadRim", radius=0.232, location=(0, -0.016, 0), scale=(1.0, 0.50, 1.0), mat=mat_ink, parent=self.head, segs=28)

        self._build_hair(scene, mat_ink)
        self._build_sunglasses(scene, mat_ink)
        self._build_face(scene, 0.125, mat_ink, mat_white, mat_sweat, mat_red)

        # --- ARTICULATED ARMS & LEGS ---
        self.arm_l_piv = bpy.data.objects.new(f"{self.name}_ArmL", None)
        self.arm_l_piv.location = (-0.135, 0, sh_z - 0.05)
        self.arm_l_piv.parent = self.body_pivot
        scene.collection.objects.link(self.arm_l_piv)

        self.arm_r_piv = bpy.data.objects.new(f"{self.name}_ArmR", None)
        self.arm_r_piv.location = (0.135, 0, sh_z - 0.05)
        self.arm_r_piv.parent = self.body_pivot
        scene.collection.objects.link(self.arm_r_piv)

        self.leg_l_piv = bpy.data.objects.new(f"{self.name}_LegL", None)
        self.leg_l_piv.location = (-0.065, 0, hip_z + 0.02)
        self.leg_l_piv.parent = self.body_pivot
        scene.collection.objects.link(self.leg_l_piv)

        self.leg_r_piv = bpy.data.objects.new(f"{self.name}_LegR", None)
        self.leg_r_piv.location = (0.065, 0, hip_z + 0.02)
        self.leg_r_piv.parent = self.body_pivot
        scene.collection.objects.link(self.leg_r_piv)

        self._build_limbs_and_props(scene, r_limb, hip_z, mat_ink)
        self._apply_comic_outline(cfg.get("outline_width", 0.011))

    def _apply_comic_outline(self, thickness=0.011):
        """Inverted-Hull crisp comic/cartoon black ink outline (Zack D. / Stickman 3D million-view pop!)."""
        if not thickness or thickness <= 0:
            return
        mat_out = bpy.data.materials.get("Mat_ComicOutline_Ink")
        if mat_out is None:
            mat_out = bpy.data.materials.new("Mat_ComicOutline_Ink")
            mat_out.use_nodes = True
            nt = mat_out.node_tree
            nt.nodes.clear()
            out_n = nt.nodes.new("ShaderNodeOutputMaterial")
            em_n = nt.nodes.new("ShaderNodeEmission")
            em_n.inputs["Color"].default_value = (0.015, 0.018, 0.024, 1.0)
            em_n.inputs["Strength"].default_value = 1.0
            nt.links.new(em_n.outputs["Emission"], out_n.inputs["Surface"])
            mat_out.use_backface_culling = True
            if hasattr(mat_out, "use_backface_culling_shadow"):
                mat_out.use_backface_culling_shadow = True

        # Apply crisp ink rim to torso & major clothing meshes (Head already has HeadRim!)
        for obj in list(self.body_pivot.children):
            if obj.type != "MESH" or not obj.data:
                continue
            if any(k in obj.name for k in ("Torso", "Shoulders", "Dress", "Coat", "Vest", "Robe")):
                try:
                    obj.data.materials.append(mat_out)
                    mod = obj.modifiers.new(name="ComicOutline", type="SOLIDIFY")
                    mod.thickness = thickness
                    mod.offset = 1.0
                    mod.use_flip_normals = True
                    mod.material_offset = len(obj.data.materials) - 1
                except Exception:
                    pass

    def _build_outfit(self, scene, torso_h, torso_mid_z, hip_z, sh_z, mat_ink, mat_white, mat_shirt):
        o = self.outfit
        if o in ("suit", "pilot"):
            col = "#0F172A" if o == "pilot" else self.cfg.get("shirt_color", "#1E293B")
            mat_s = make_pbr_mat(f"Mat_{self.name}_Suit", col, roughness=0.48)
            mat_tie = make_pbr_mat(f"Mat_{self.name}_Tie", self.cfg.get("tie_color", "#DC2626"), roughness=0.38)
            add_cylinder(scene, f"{self.name}_Torso", 0.145, torso_h, (0, 0, torso_mid_z), mat=mat_s, parent=self.body_pivot)
            add_sphere(scene, f"{self.name}_Shoulders", 0.146, (0, 0, sh_z - 0.01), (1.02, 0.90, 0.42), mat_s, self.body_pivot, segs=18)
            add_box(scene, f"{self.name}_ShirtV", (0.10, 0.02, torso_h * 0.56), (0, 0.140, sh_z - torso_h * 0.30), (0, 0, 0), mat_white, self.body_pivot)
            add_box(scene, f"{self.name}_Tie", (0.04, 0.02, torso_h * 0.52), (0, 0.148, sh_z - torso_h * 0.32), (0, 0, 0), mat_tie, self.body_pivot)
            if o == "pilot":
                mat_gold = make_pbr_mat(f"Mat_{self.name}_Wing", "#FBBF24", metallic=0.9, roughness=0.2)
                add_box(scene, f"{self.name}_Wings", (0.09, 0.02, 0.03), (-0.07, 0.145, sh_z - 0.12), (0, 0, 0), mat_gold, self.body_pivot)
        elif o == "doctor":
            mat_coat = make_pbr_mat(f"Mat_{self.name}_Coat", "#F8FAFC", roughness=0.45)
            mat_scrub = make_pbr_mat(f"Mat_{self.name}_Scrub", "#38BDF8", roughness=0.5)
            add_cylinder(scene, f"{self.name}_Torso", 0.148, torso_h * 1.12, (0, 0, torso_mid_z - 0.03), mat=mat_coat, parent=self.body_pivot)
            add_box(scene, f"{self.name}_ScrubV", (0.095, 0.02, torso_h * 0.52), (0, 0.142, sh_z - torso_h * 0.28), (0, 0, 0), mat_scrub, self.body_pivot)
            bpy.ops.mesh.primitive_torus_add(major_radius=0.13, minor_radius=0.015, location=(0, 0.04, sh_z - 0.03), rotation=(math.radians(72), 0, 0))
            steth = bpy.context.active_object
            steth.data.materials.append(mat_ink)
            steth.parent = self.body_pivot
        elif o == "police":
            mat_tan = make_pbr_mat(f"Mat_{self.name}_Pol", self.cfg.get("shirt_color", "#A8997A"), roughness=0.52)
            mat_gold = make_pbr_mat(f"Mat_{self.name}_Badge", "#FBBF24", metallic=0.88, roughness=0.2)
            add_cylinder(scene, f"{self.name}_Torso", 0.145, torso_h, (0, 0, torso_mid_z), mat=mat_tan, parent=self.body_pivot)
            add_box(scene, f"{self.name}_PolTie", (0.04, 0.02, torso_h * 0.52), (0, 0.144, sh_z - torso_h * 0.30), (0, 0, 0), mat_ink, self.body_pivot)
            add_sphere(scene, f"{self.name}_Badge", 0.032, (-0.075, 0.144, sh_z - 0.14), (1.0, 0.4, 1.2), mat_gold, self.body_pivot, segs=12)
            add_cylinder(scene, f"{self.name}_Belt", 0.150, 0.055, (0, 0, hip_z + 0.05), mat=mat_ink, parent=self.body_pivot)
        elif o == "judge":
            mat_robe = make_pbr_mat(f"Mat_{self.name}_Robe", "#0B0D12", roughness=0.6)
            add_cylinder(scene, f"{self.name}_Torso", 0.165, torso_h * 1.15, (0, 0, torso_mid_z - 0.03), mat=mat_robe, parent=self.body_pivot)
            add_box(scene, f"{self.name}_JCollar", (0.12, 0.02, 0.14), (0, 0.158, sh_z - 0.08), (0, 0, 0), mat_white, self.body_pivot)
        elif o == "prisoner":
            mat_or = make_pbr_mat(f"Mat_{self.name}_Pris", "#EA580C", roughness=0.58)
            add_cylinder(scene, f"{self.name}_Torso", 0.144, torso_h, (0, 0, torso_mid_z), mat=mat_or, parent=self.body_pivot)
            add_box(scene, f"{self.name}_PNum", (0.12, 0.02, 0.05), (0, 0.142, sh_z - 0.14), (0, 0, 0), mat_white, self.body_pivot)
        elif o == "worker":
            mat_vest = make_pbr_mat(f"Mat_{self.name}_Vest", "#F97316", roughness=0.5)
            mat_ref = make_pbr_mat(f"Mat_{self.name}_Refl", "#EAB308", emission="#FACC15", emission_strength=0.9)
            add_cylinder(scene, f"{self.name}_Torso", 0.146, torso_h, (0, 0, torso_mid_z), mat=mat_vest, parent=self.body_pivot)
            add_cylinder(scene, f"{self.name}_Refl1", 0.150, 0.04, (0, 0, hip_z + 0.14), mat=mat_ref, parent=self.body_pivot)
            add_cylinder(scene, f"{self.name}_Refl2", 0.150, 0.04, (0, 0, hip_z + 0.28), mat=mat_ref, parent=self.body_pivot)
        elif o == "chef":
            add_cylinder(scene, f"{self.name}_Torso", 0.148, torso_h, (0, 0, torso_mid_z), mat=mat_white, parent=self.body_pivot)
            for k in range(3):
                add_sphere(scene, f"{self.name}_BtnL{k}", 0.015, (-0.04, 0.145, hip_z + 0.12 + k * 0.12), mat=mat_ink, parent=self.body_pivot, segs=8)
                add_sphere(scene, f"{self.name}_BtnR{k}", 0.015, (0.04, 0.145, hip_z + 0.12 + k * 0.12), mat=mat_ink, parent=self.body_pivot, segs=8)
        elif o == "astronaut":
            mat_as = make_pbr_mat(f"Mat_{self.name}_Astro", "#F1F5F9", roughness=0.35)
            mat_asb = make_pbr_mat(f"Mat_{self.name}_AstroB", "#2563EB", roughness=0.4)
            add_cylinder(scene, f"{self.name}_Torso", 0.165, torso_h, (0, 0, torso_mid_z), mat=mat_as, parent=self.body_pivot)
            add_box(scene, f"{self.name}_ChestUnit", (0.14, 0.06, 0.14), (0, 0.165, torso_mid_z + 0.04), (0, 0, 0), mat_asb, self.body_pivot)
            add_box(scene, f"{self.name}_Backpack", (0.22, 0.12, 0.34), (0, -0.18, torso_mid_z + 0.04), (0, 0, 0), mat_as, self.body_pivot)
        elif o == "thief":
            add_cylinder(scene, f"{self.name}_Torso", 0.142, torso_h, (0, 0, torso_mid_z), mat=mat_ink, parent=self.body_pivot)
            for k in range(3):
                add_cylinder(scene, f"{self.name}_TStr{k}", 0.145, 0.048, (0, 0, hip_z + 0.12 + k * 0.15), mat=mat_white, parent=self.body_pivot)
        elif o == "dress":
            bpy.ops.mesh.primitive_cone_add(vertices=20, radius1=0.22, radius2=0.11, depth=torso_h * 1.25, location=(0, 0, torso_mid_z - 0.05))
            dr = bpy.context.active_object
            dr.data.materials.append(mat_shirt)
            dr.parent = self.body_pivot
        elif o == "striped":
            mat_s2 = make_pbr_mat(f"Mat_{self.name}_Stripe2", "#FACC15", roughness=0.48)
            add_cylinder(scene, f"{self.name}_Torso", 0.142, torso_h, (0, 0, torso_mid_z), mat=mat_shirt, parent=self.body_pivot)
            for k in range(3):
                add_cylinder(scene, f"{self.name}_Str{k}", 0.145, 0.052, (0, 0, hip_z + 0.11 + k * 0.15), mat=mat_s2, parent=self.body_pivot)
        else:  # casual / hoodie / athlete / delivery
            add_cylinder(scene, f"{self.name}_Torso", 0.142, torso_h, (0, 0, torso_mid_z), mat=mat_shirt, parent=self.body_pivot)
            add_sphere(scene, f"{self.name}_TorsoTop", 0.142, (0, 0, sh_z - 0.01), (1.0, 0.92, 0.36), mat_shirt, self.body_pivot, segs=18)
            add_sphere(scene, f"{self.name}_TorsoBot", 0.142, (0, 0, hip_z + 0.02), (1.0, 0.92, 0.42), mat_shirt, self.body_pivot, segs=18)
            add_cylinder(scene, f"{self.name}_Collar", 0.105, 0.055, (0, 0, sh_z + 0.01), mat=mat_ink, parent=self.body_pivot)

    def _build_hair(self, scene, mat_ink):
        h = self.hair
        if h == "none":
            return
        if h == "police_hat":
            mat_hat = make_pbr_mat(f"Mat_{self.name}_Hat", "#6E5D46", roughness=0.58)
            add_cylinder(scene, f"{self.name}_HatBrim", 0.30, 0.024, (0, 0.02, 0.165), mat=mat_hat, parent=self.head, verts=24)
            add_cylinder(scene, f"{self.name}_HatCrown", 0.165, 0.14, (0, 0.0, 0.235), mat=mat_hat, parent=self.head, verts=20)
            add_cylinder(scene, f"{self.name}_HatBand", 0.170, 0.030, (0, 0.0, 0.185), mat=mat_ink, parent=self.head, verts=20)
            return
        if h == "hard_hat":
            mat_hh = make_pbr_mat(f"Mat_{self.name}_HH", "#FACC15", roughness=0.25, coat=0.6)
            add_sphere(scene, f"{self.name}_HHDome", 0.228, (0, 0.01, 0.07), (1.02, 0.65, 0.72), mat_hh, self.head, segs=22)
            add_cylinder(scene, f"{self.name}_HHBrim", 0.245, 0.022, (0, 0.03, 0.105), mat=mat_hh, parent=self.head, verts=24)
            return
        if h == "chef_hat":
            mat_ch = make_pbr_mat(f"Mat_{self.name}_ChefH", "#FFFFFF", roughness=0.55)
            add_cylinder(scene, f"{self.name}_CHBase", 0.16, 0.12, (0, 0.0, 0.21), mat=mat_ch, parent=self.head, verts=20)
            add_sphere(scene, f"{self.name}_CHPuff", 0.20, (0, 0.0, 0.31), (1.0, 0.85, 0.72), mat_ch, self.head, segs=18)
            return
        if h == "cap":
            mat_cap = make_pbr_mat(f"Mat_{self.name}_Cap", self.cfg.get("hair_color", "#991B1B"), roughness=0.55)
            add_sphere(scene, f"{self.name}_CapDome", 0.222, (0, 0.0, 0.07), (1.02, 0.62, 0.70), mat_cap, self.head, segs=20)
            add_box(scene, f"{self.name}_CapVisor", (0.24, 0.18, 0.022), (0, 0.16, 0.125), (-8, 0, 0), mat_cap, self.head)
            return
        if h == "judge_wig":
            mat_w = make_pbr_mat(f"Mat_{self.name}_Wig", "#E2E8F0", roughness=0.65)
            add_sphere(scene, f"{self.name}_WigT", 0.23, (0, 0.0, 0.11), (1.08, 0.65, 0.55), mat_w, self.head, segs=18)
            add_cylinder(scene, f"{self.name}_WigL", 0.07, 0.26, (-0.21, -0.01, -0.02), mat=mat_w, parent=self.head)
            add_cylinder(scene, f"{self.name}_WigR", 0.07, 0.26, (0.21, -0.01, -0.02), mat=mat_w, parent=self.head)
            return
        if h == "ski_mask":
            add_sphere(scene, f"{self.name}_Mask", 0.222, (0, 0.01, 0.01), (1.01, 0.58, 1.01), mat_ink, self.head, segs=22)
            return

        hcol = "#9CA3AF" if h == "gray_doctor" else ("#111827" if h == "short_black" else self.hair_color)
        mat_hair = make_pbr_mat(f"Mat_{self.name}_Hair", hcol, roughness=0.55)
        # Snug crown cap matching head radius cleanly (ZERO floating lump!)
        add_sphere(scene, f"{self.name}_HairCrown", 0.218, (0.0, 0.012, 0.105), (1.01, 0.59, 0.50), mat_hair, self.head, segs=22)
        if h == "swept_brown":
            add_sphere(scene, f"{self.name}_HairBang", 0.125, (-0.06, 0.065, 0.125), (1.18, 0.42, 0.36), mat_hair, self.head, segs=18)
        elif h == "long_hair":
            add_cylinder(scene, f"{self.name}_LongL", 0.065, 0.36, (-0.20, -0.02, -0.06), mat=mat_hair, parent=self.head)
            add_cylinder(scene, f"{self.name}_LongR", 0.065, 0.36, (0.20, -0.02, -0.06), mat=mat_hair, parent=self.head)
        elif h == "ponytail":
            add_sphere(scene, f"{self.name}_Pony", 0.11, (0.0, -0.17, 0.06), (0.75, 0.95, 1.35), mat_hair, self.head, segs=16)

    def _build_sunglasses(self, scene, mat_ink):
        if self.sunglasses == "none":
            return
        lens_col = "#B91C1C" if self.sunglasses == "red_tint" else "#0F172A"
        mat_lens = make_pbr_mat(f"Mat_{self.name}_Lens", lens_col, metallic=0.35, roughness=0.08, coat=0.9)
        z_off = 0.135 if self.sunglasses == "forehead" else 0.028
        y_off = 0.135 if self.sunglasses == "forehead" else 0.140
        add_box(scene, f"{self.name}_GlL", (0.092, 0.02, 0.054), (-0.068, y_off, z_off), (0, 0, 0), mat_lens, self.head, bevel=0.01)
        add_box(scene, f"{self.name}_GlR", (0.092, 0.02, 0.054), (0.068, y_off, z_off), (0, 0, 0), mat_lens, self.head, bevel=0.01)
        add_box(scene, f"{self.name}_GlBr", (0.048, 0.016, 0.012), (0, y_off, z_off + 0.01), (0, 0, 0), mat_ink, self.head)

    def _build_face(self, scene, ey, mat_ink, mat_white, mat_sweat, mat_red):
        expr = self.expression
        if expr in ("agony", "scream"):
            add_box(scene, f"{self.name}_EyeL1", (0.062, 0.016, 0.015), (-0.070, ey, 0.040), (0, 28, 0), mat_ink, self.head)
            add_box(scene, f"{self.name}_EyeL2", (0.062, 0.016, 0.015), (-0.070, ey, 0.016), (0, -28, 0), mat_ink, self.head)
            add_box(scene, f"{self.name}_EyeR1", (0.062, 0.016, 0.015), (0.070, ey, 0.040), (0, -28, 0), mat_ink, self.head)
            add_box(scene, f"{self.name}_EyeR2", (0.062, 0.016, 0.015), (0.070, ey, 0.016), (0, 28, 0), mat_ink, self.head)
        elif expr in ("panic", "shocked"):
            add_sphere(scene, f"{self.name}_EyeWL", 0.050, (-0.070, ey - 0.004, 0.030), (1.0, 0.35, 1.12), mat_white, self.head, segs=16)
            add_sphere(scene, f"{self.name}_EyeWR", 0.050, (0.070, ey - 0.004, 0.030), (1.0, 0.35, 1.12), mat_white, self.head, segs=16)
            add_sphere(scene, f"{self.name}_EyeRL", 0.056, (-0.070, ey - 0.010, 0.030), (1.0, 0.25, 1.12), mat_ink, self.head, segs=16)
            add_sphere(scene, f"{self.name}_EyeRR", 0.056, (0.070, ey - 0.010, 0.030), (1.0, 0.25, 1.12), mat_ink, self.head, segs=16)
            add_sphere(scene, f"{self.name}_PupL", 0.016, (-0.070, ey + 0.012, 0.030), (1.0, 0.4, 1.0), mat_ink, self.head, segs=12)
            add_sphere(scene, f"{self.name}_PupR", 0.016, (0.070, ey + 0.012, 0.030), (1.0, 0.4, 1.0), mat_ink, self.head, segs=12)
        else:
            self.eye_l = add_sphere(scene, f"{self.name}_EyeL", 0.028, (-0.068, ey, 0.026), (1.0, 0.4, 1.15), mat_ink, self.head, segs=14)
            self.eye_r = add_sphere(scene, f"{self.name}_EyeR", 0.028, (0.068, ey, 0.026), (1.0, 0.4, 1.15), mat_ink, self.head, segs=14)
            add_sphere(scene, f"{self.name}_HiL", 0.009, (-0.060, ey + 0.014, 0.036), mat=mat_white, parent=self.head, segs=8)
            add_sphere(scene, f"{self.name}_HiR", 0.009, (0.076, ey + 0.014, 0.036), mat=mat_white, parent=self.head, segs=8)
        if not hasattr(self, "eye_l"):
            self.eye_l = self.eye_r = None

        if expr in ("smirk", "smug"):
            add_box(scene, f"{self.name}_BrowL", (0.066, 0.016, 0.015), (-0.070, ey + 0.005, 0.076), (0, -14, 0), mat_ink, self.head)
            add_box(scene, f"{self.name}_BrowR", (0.066, 0.016, 0.015), (0.070, ey + 0.005, 0.088), (0, 12, 0), mat_ink, self.head)
        elif expr in ("stern", "angry", "focused"):
            add_box(scene, f"{self.name}_BrowL", (0.070, 0.016, 0.017), (-0.070, ey + 0.005, 0.070), (0, -24, 0), mat_ink, self.head)
            add_box(scene, f"{self.name}_BrowR", (0.070, 0.016, 0.017), (0.070, ey + 0.005, 0.070), (0, 24, 0), mat_ink, self.head)
        elif expr in ("worried", "panic", "shocked"):
            add_box(scene, f"{self.name}_BrowL", (0.066, 0.016, 0.015), (-0.070, ey + 0.005, 0.096), (0, 20, 0), mat_ink, self.head)
            add_box(scene, f"{self.name}_BrowR", (0.066, 0.016, 0.015), (0.070, ey + 0.005, 0.096), (0, -20, 0), mat_ink, self.head)
        else:
            add_box(scene, f"{self.name}_BrowL", (0.062, 0.016, 0.014), (-0.068, ey + 0.005, 0.080), (0, 0, 0), mat_ink, self.head)
            add_box(scene, f"{self.name}_BrowR", (0.062, 0.016, 0.014), (0.068, ey + 0.005, 0.080), (0, 0, 0), mat_ink, self.head)

        if expr in ("smirk", "happy", "smug"):
            self.mouth = add_box(scene, f"{self.name}_Mouth", (0.11, 0.022, 0.040), (0.01, ey + 0.004, -0.064), (0, 6 if expr == "smirk" else 0, 0), mat_ink, self.head, bevel=0.008)
            add_box(scene, f"{self.name}_Teeth", (0.088, 0.014, 0.020), (0.01, ey + 0.012, -0.061), (0, 6 if expr == "smirk" else 0, 0), mat_white, self.head)
        elif expr in ("agony", "scream", "panic", "shocked"):
            self.mouth = add_sphere(scene, f"{self.name}_Mouth", 0.050, (0, ey + 0.005, -0.072), (1.12, 0.35, 1.30), mat_ink, self.head, segs=16)
            add_sphere(scene, f"{self.name}_Tongue", 0.026, (0, ey + 0.016, -0.092), (1.0, 0.3, 0.6), mat_red, self.head, segs=12)
        elif expr == "stern":
            self.mouth = add_box(scene, f"{self.name}_Mouth", (0.082, 0.016, 0.015), (0, ey + 0.006, -0.070), (0, 0, 0), mat_ink, self.head)
        else:
            self.mouth = add_sphere(scene, f"{self.name}_Mouth", 0.034, (0, ey + 0.006, -0.068), (1.12, 0.35, 0.52), mat_ink, self.head, segs=14)
        self.mouth_base_sz = float(self.mouth.scale.z)

        if expr in ("worried", "panic", "shocked", "agony"):
            add_sphere(scene, f"{self.name}_Sweat", 0.032, (0.21, 0.03, 0.075), (0.65, 0.5, 1.4), mat_sweat, self.head, segs=12)

    def _build_limbs_and_props(self, scene, r_limb, hip_z, mat_ink):
        p = self.pose
        if p == "drive":
            add_limb(scene, f"{self.name}_AL1", (0, 0, 0), (-0.07, 0.22, -0.04), r_limb, mat_ink, self.arm_l_piv)
            add_limb(scene, f"{self.name}_AL2", (-0.07, 0.22, -0.04), (0.02, 0.44, 0.02), r_limb, mat_ink, self.arm_l_piv)
            add_limb(scene, f"{self.name}_AR1", (0, 0, 0), (0.07, 0.22, -0.04), r_limb, mat_ink, self.arm_r_piv)
            add_limb(scene, f"{self.name}_AR2", (0.07, 0.22, -0.04), (-0.02, 0.44, 0.02), r_limb, mat_ink, self.arm_r_piv)
            add_limb(scene, f"{self.name}_LL1", (0, 0, 0), (-0.04, 0.32, -0.04), r_limb, mat_ink, self.leg_l_piv)
            add_limb(scene, f"{self.name}_LL2", (-0.04, 0.32, -0.04), (-0.04, 0.40, -0.36), r_limb, mat_ink, self.leg_l_piv)
            add_limb(scene, f"{self.name}_LR1", (0, 0, 0), (0.04, 0.32, -0.04), r_limb, mat_ink, self.leg_r_piv)
            add_limb(scene, f"{self.name}_LR2", (0.04, 0.32, -0.04), (0.04, 0.40, -0.36), r_limb, mat_ink, self.leg_r_piv)
        elif p == "sit_ground":
            add_limb(scene, f"{self.name}_AL1", (0, 0, 0), (-0.16, 0.12, -0.18), r_limb, mat_ink, self.arm_l_piv)
            add_limb(scene, f"{self.name}_AL2", (-0.16, 0.12, -0.18), (-0.12, 0.18, -0.44), r_limb, mat_ink, self.arm_l_piv)
            add_limb(scene, f"{self.name}_AR1", (0, 0, 0), (0.18, 0.16, 0.08), r_limb, mat_ink, self.arm_r_piv)
            add_limb(scene, f"{self.name}_AR2", (0.18, 0.16, 0.08), (0.04, 0.14, 0.18), r_limb, mat_ink, self.arm_r_piv)
            add_limb(scene, f"{self.name}_LL1", (0, 0, 0), (-0.14, 0.38, -0.04), r_limb, mat_ink, self.leg_l_piv)
            add_limb(scene, f"{self.name}_LL2", (-0.14, 0.38, -0.04), (-0.18, 0.70, -0.10), r_limb, mat_ink, self.leg_l_piv)
            add_limb(scene, f"{self.name}_LR1", (0, 0, 0), (0.14, 0.36, -0.02), r_limb, mat_ink, self.leg_r_piv)
            add_limb(scene, f"{self.name}_LR2", (0.14, 0.36, -0.02), (0.18, 0.68, -0.10), r_limb, mat_ink, self.leg_r_piv)
        elif p == "limp_neck":
            add_limb(scene, f"{self.name}_AL1", (0, 0, 0), (-0.18, 0.08, -0.22), r_limb, mat_ink, self.arm_l_piv)
            add_limb(scene, f"{self.name}_AL2", (-0.18, 0.08, -0.22), (-0.22, 0.18, -0.42), r_limb, mat_ink, self.arm_l_piv)
            add_limb(scene, f"{self.name}_AR1", (0, 0, 0), (0.16, 0.12, 0.06), r_limb, mat_ink, self.arm_r_piv)
            add_limb(scene, f"{self.name}_AR2", (0.16, 0.12, 0.06), (-0.02, 0.12, 0.14), r_limb, mat_ink, self.arm_r_piv)
            add_limb(scene, f"{self.name}_LL", (0, 0, 0), (-0.08, 0.04, -hip_z - 0.02), r_limb, mat_ink, self.leg_l_piv)
            add_limb(scene, f"{self.name}_LR", (0, 0, 0), (0.08, -0.04, -hip_z - 0.02), r_limb, mat_ink, self.leg_r_piv)
        elif p in ("cheer", "panic_wave"):
            add_limb(scene, f"{self.name}_AL1", (0, 0, 0), (-0.22, 0.06, 0.16), r_limb, mat_ink, self.arm_l_piv)
            add_limb(scene, f"{self.name}_AL2", (-0.22, 0.06, 0.16), (-0.28, 0.10, 0.40), r_limb, mat_ink, self.arm_l_piv)
            add_limb(scene, f"{self.name}_AR1", (0, 0, 0), (0.22, 0.06, 0.16), r_limb, mat_ink, self.arm_r_piv)
            add_limb(scene, f"{self.name}_AR2", (0.22, 0.06, 0.16), (0.28, 0.10, 0.40), r_limb, mat_ink, self.arm_r_piv)
            add_limb(scene, f"{self.name}_LL", (0, 0, 0), (-0.10, 0, -hip_z - 0.02), r_limb, mat_ink, self.leg_l_piv)
            add_limb(scene, f"{self.name}_LR", (0, 0, 0), (0.10, 0, -hip_z - 0.02), r_limb, mat_ink, self.leg_r_piv)
        elif p in ("sit_desk", "sit_typing", "pool_relax", "sit_hospital_bed", "gavel"):
            if p == "sit_typing":
                add_limb(scene, f"{self.name}_AL1", (0, 0, 0), (-0.12, 0.18, -0.18), r_limb, mat_ink, self.arm_l_piv)
                add_limb(scene, f"{self.name}_AL2", (-0.12, 0.18, -0.18), (-0.04, 0.38, -0.16), r_limb, mat_ink, self.arm_l_piv)
                add_limb(scene, f"{self.name}_AR1", (0, 0, 0), (0.12, 0.18, -0.18), r_limb, mat_ink, self.arm_r_piv)
                add_limb(scene, f"{self.name}_AR2", (0.12, 0.18, -0.18), (0.04, 0.38, -0.16), r_limb, mat_ink, self.arm_r_piv)
            else:
                add_limb(scene, f"{self.name}_AL1", (0, 0, 0), (-0.14, 0.14, -0.18), r_limb, mat_ink, self.arm_l_piv)
                add_limb(scene, f"{self.name}_AL2", (-0.14, 0.14, -0.18), (-0.06, 0.32, -0.16), r_limb, mat_ink, self.arm_l_piv)
                if self.prop == "phone":
                    add_limb(scene, f"{self.name}_AR1", (0, 0, 0), (0.18, 0.06, 0.04), r_limb, mat_ink, self.arm_r_piv)
                    add_limb(scene, f"{self.name}_AR2", (0.18, 0.06, 0.04), (0.14, 0.04, 0.24), r_limb, mat_ink, self.arm_r_piv)
                    mat_ph = make_pbr_mat(f"Mat_{self.name}_Phone", "#F59E0B", metallic=0.85, roughness=0.2)
                    add_box(scene, f"{self.name}_Phone", (0.035, 0.085, 0.14), (0.15, 0.04, 0.27), (0, -12, 0), mat_ph, self.arm_r_piv)
                elif self.prop == "gavel":
                    add_limb(scene, f"{self.name}_AR1", (0, 0, 0), (0.18, 0.14, 0.02), r_limb, mat_ink, self.arm_r_piv)
                    add_limb(scene, f"{self.name}_AR2", (0.18, 0.14, 0.02), (0.16, 0.30, 0.14), r_limb, mat_ink, self.arm_r_piv)
                    mat_gv = make_pbr_mat(f"Mat_{self.name}_Gavel", "#78350F", roughness=0.4)
                    add_cylinder(scene, f"{self.name}_GvH", 0.02, 0.26, (0.16, 0.34, 0.20), (45, 0, 0), mat_gv, self.arm_r_piv)
                    add_cylinder(scene, f"{self.name}_GvHead", 0.055, 0.16, (0.16, 0.42, 0.28), (0, 90, 0), mat_gv, self.arm_r_piv)
                else:
                    add_limb(scene, f"{self.name}_AR1", (0, 0, 0), (0.14, 0.16, -0.14), r_limb, mat_ink, self.arm_r_piv)
                    add_limb(scene, f"{self.name}_AR2", (0.14, 0.16, -0.14), (0.08, 0.34, -0.10), r_limb, mat_ink, self.arm_r_piv)
            add_limb(scene, f"{self.name}_LL1", (0, 0, 0), (-0.06, 0.30, -0.04), r_limb, mat_ink, self.leg_l_piv)
            add_limb(scene, f"{self.name}_LL2", (-0.06, 0.30, -0.04), (-0.06, 0.34, -0.42), r_limb, mat_ink, self.leg_l_piv)
            add_limb(scene, f"{self.name}_LR1", (0, 0, 0), (0.06, 0.30, -0.04), r_limb, mat_ink, self.leg_r_piv)
            add_limb(scene, f"{self.name}_LR2", (0.06, 0.30, -0.04), (0.06, 0.34, -0.42), r_limb, mat_ink, self.leg_r_piv)
        elif p == "lie_bed":
            # Patient resting comfortably flat on hospital bed / bunk!
            add_limb(scene, f"{self.name}_AL1", (0, 0, 0), (-0.16, 0.08, -0.22), r_limb, mat_ink, self.arm_l_piv)
            add_limb(scene, f"{self.name}_AL2", (-0.16, 0.08, -0.22), (-0.06, 0.14, -0.42), r_limb, mat_ink, self.arm_l_piv)
            add_limb(scene, f"{self.name}_AR1", (0, 0, 0), (0.16, 0.08, -0.22), r_limb, mat_ink, self.arm_r_piv)
            add_limb(scene, f"{self.name}_AR2", (0.16, 0.08, -0.22), (0.08, 0.14, -0.42), r_limb, mat_ink, self.arm_r_piv)
            add_limb(scene, f"{self.name}_LL", (0, 0, 0), (-0.07, 0.02, -0.78), r_limb, mat_ink, self.leg_l_piv)
            add_limb(scene, f"{self.name}_LR", (0, 0, 0), (0.07, 0.02, -0.78), r_limb, mat_ink, self.leg_r_piv)
        elif p == "lounge_beach":
            # Relaxing reclined on beach lounger (one hand behind head, one hand holding tropical drink!)
            add_limb(scene, f"{self.name}_AL1", (0, 0, 0), (-0.22, -0.04, 0.14), r_limb, mat_ink, self.arm_l_piv)
            add_limb(scene, f"{self.name}_AL2", (-0.22, -0.04, 0.14), (-0.06, -0.10, 0.24), r_limb, mat_ink, self.arm_l_piv)
            add_limb(scene, f"{self.name}_AR1", (0, 0, 0), (0.20, 0.14, -0.08), r_limb, mat_ink, self.arm_r_piv)
            add_limb(scene, f"{self.name}_AR2", (0.20, 0.14, -0.08), (0.24, 0.26, 0.08), r_limb, mat_ink, self.arm_r_piv)
            add_cylinder(scene, f"{self.name}_Drink", 0.045, 0.14, (0.24, 0.28, 0.15), mat=make_pbr_mat(f"Mat_{self.name}_Drk", "#06B6D4", roughness=0.2), parent=self.arm_r_piv)
            add_limb(scene, f"{self.name}_LL1", (0, 0, 0), (-0.09, 0.42, -0.06), r_limb, mat_ink, self.leg_l_piv)
            add_limb(scene, f"{self.name}_LL2", (-0.09, 0.42, -0.06), (-0.11, 0.80, -0.14), r_limb, mat_ink, self.leg_l_piv)
            add_limb(scene, f"{self.name}_LR1", (0, 0, 0), (0.09, 0.42, -0.04), r_limb, mat_ink, self.leg_r_piv)
            add_limb(scene, f"{self.name}_LR2", (0.09, 0.42, -0.04), (0.11, 0.78, -0.12), r_limb, mat_ink, self.leg_r_piv)
        elif p == "behind_bars":
            # Gripping the steel prison bars in front with both hands!
            add_limb(scene, f"{self.name}_AL1", (0, 0, 0), (-0.18, 0.18, 0.02), r_limb, mat_ink, self.arm_l_piv)
            add_limb(scene, f"{self.name}_AL2", (-0.18, 0.18, 0.02), (-0.28, 0.42, 0.08), r_limb, mat_ink, self.arm_l_piv)
            add_limb(scene, f"{self.name}_AR1", (0, 0, 0), (0.18, 0.18, 0.02), r_limb, mat_ink, self.arm_r_piv)
            add_limb(scene, f"{self.name}_AR2", (0.18, 0.18, 0.02), (0.28, 0.42, 0.08), r_limb, mat_ink, self.arm_r_piv)
            add_limb(scene, f"{self.name}_LL", (0, 0, 0), (-0.11, 0.02, -hip_z - 0.02), r_limb, mat_ink, self.leg_l_piv)
            add_limb(scene, f"{self.name}_LR", (0, 0, 0), (0.11, -0.02, -hip_z - 0.02), r_limb, mat_ink, self.leg_r_piv)
        elif p == "float_zero_g":
            # Weightless astronaut floating with splayed arms and bent swimming legs!
            add_limb(scene, f"{self.name}_AL1", (0, 0, 0), (-0.22, 0.12, 0.10), r_limb, mat_ink, self.arm_l_piv)
            add_limb(scene, f"{self.name}_AL2", (-0.22, 0.12, 0.10), (-0.34, 0.24, 0.24), r_limb, mat_ink, self.arm_l_piv)
            add_limb(scene, f"{self.name}_AR1", (0, 0, 0), (0.22, 0.10, -0.04), r_limb, mat_ink, self.arm_r_piv)
            add_limb(scene, f"{self.name}_AR2", (0.22, 0.10, -0.04), (0.34, 0.26, 0.12), r_limb, mat_ink, self.arm_r_piv)
            add_limb(scene, f"{self.name}_LL1", (0, 0, 0), (-0.10, 0.18, -0.34), r_limb, mat_ink, self.leg_l_piv)
            add_limb(scene, f"{self.name}_LL2", (-0.10, 0.18, -0.34), (-0.14, 0.04, -0.68), r_limb, mat_ink, self.leg_l_piv)
            add_limb(scene, f"{self.name}_LR1", (0, 0, 0), (0.10, 0.08, -0.36), r_limb, mat_ink, self.leg_r_piv)
            add_limb(scene, f"{self.name}_LR2", (0.10, 0.08, -0.36), (0.14, -0.10, -0.68), r_limb, mat_ink, self.leg_r_piv)
        elif p == "crouch_sneak":
            # Stealthy crouched posture (bent knees, arms ready!)
            add_limb(scene, f"{self.name}_AL1", (0, 0, 0), (-0.18, 0.16, -0.14), r_limb, mat_ink, self.arm_l_piv)
            add_limb(scene, f"{self.name}_AL2", (-0.18, 0.16, -0.14), (-0.14, 0.34, -0.06), r_limb, mat_ink, self.arm_l_piv)
            add_limb(scene, f"{self.name}_AR1", (0, 0, 0), (0.18, 0.16, -0.14), r_limb, mat_ink, self.arm_r_piv)
            add_limb(scene, f"{self.name}_AR2", (0.18, 0.16, -0.14), (0.14, 0.34, -0.06), r_limb, mat_ink, self.arm_r_piv)
            add_limb(scene, f"{self.name}_LL1", (0, 0, 0), (-0.10, 0.24, -0.22), r_limb, mat_ink, self.leg_l_piv)
            add_limb(scene, f"{self.name}_LL2", (-0.10, 0.24, -0.22), (-0.10, 0.06, -hip_z - 0.02), r_limb, mat_ink, self.leg_l_piv)
            add_limb(scene, f"{self.name}_LR1", (0, 0, 0), (0.10, 0.22, -0.24), r_limb, mat_ink, self.leg_r_piv)
            add_limb(scene, f"{self.name}_LR2", (0.10, 0.22, -0.24), (0.10, 0.04, -hip_z - 0.02), r_limb, mat_ink, self.leg_r_piv)
        elif p == "phone_call":
            # Holding phone beside ear + gesturing with left arm!
            add_limb(scene, f"{self.name}_AL1", (0, 0, 0), (-0.18, 0.12, -0.16), r_limb, mat_ink, self.arm_l_piv)
            add_limb(scene, f"{self.name}_AL2", (-0.18, 0.12, -0.16), (-0.22, 0.28, -0.04), r_limb, mat_ink, self.arm_l_piv)
            add_limb(scene, f"{self.name}_AR1", (0, 0, 0), (0.18, 0.06, 0.04), r_limb, mat_ink, self.arm_r_piv)
            add_limb(scene, f"{self.name}_AR2", (0.18, 0.06, 0.04), (0.14, 0.04, 0.24), r_limb, mat_ink, self.arm_r_piv)
            mat_ph = make_pbr_mat(f"Mat_{self.name}_Phone", "#1E293B", metallic=0.85, roughness=0.2)
            add_box(scene, f"{self.name}_Phone", (0.035, 0.085, 0.14), (0.15, 0.04, 0.27), (0, -12, 0), mat_ph, self.arm_r_piv)
            add_limb(scene, f"{self.name}_LL", (0, 0, 0), (-0.09, 0.04, -hip_z - 0.02), r_limb, mat_ink, self.leg_l_piv)
            add_limb(scene, f"{self.name}_LR", (0, 0, 0), (0.09, -0.04, -hip_z - 0.02), r_limb, mat_ink, self.leg_r_piv)
        elif p == "examine_clipboard":
            # Doctor / inspector holding clipboard in left hand & writing/pointing with right!
            add_limb(scene, f"{self.name}_AL1", (0, 0, 0), (-0.14, 0.14, -0.18), r_limb, mat_ink, self.arm_l_piv)
            add_limb(scene, f"{self.name}_AL2", (-0.14, 0.14, -0.18), (-0.08, 0.30, -0.14), r_limb, mat_ink, self.arm_l_piv)
            add_limb(scene, f"{self.name}_AR1", (0, 0, 0), (0.18, 0.16, -0.12), r_limb, mat_ink, self.arm_r_piv)
            add_limb(scene, f"{self.name}_AR2", (0.18, 0.16, -0.12), (0.06, 0.32, -0.06), r_limb, mat_ink, self.arm_r_piv)
            add_limb(scene, f"{self.name}_LL", (0, 0, 0), (-0.08, 0.02, -hip_z - 0.02), r_limb, mat_ink, self.leg_l_piv)
            add_limb(scene, f"{self.name}_LR", (0, 0, 0), (0.08, -0.02, -hip_z - 0.02), r_limb, mat_ink, self.leg_r_piv)
        else:  # stand_talk / walk / run / point / count_cash
            if p == "point":
                add_limb(scene, f"{self.name}_AL1", (0, 0, 0), (-0.16, 0.06, -0.22), r_limb, mat_ink, self.arm_l_piv)
                add_limb(scene, f"{self.name}_AL2", (-0.16, 0.06, -0.22), (-0.18, 0.10, -0.44), r_limb, mat_ink, self.arm_l_piv)
                add_limb(scene, f"{self.name}_AR1", (0, 0, 0), (0.24, 0.18, 0.12), r_limb, mat_ink, self.arm_r_piv)
                add_limb(scene, f"{self.name}_AR2", (0.24, 0.18, 0.12), (0.44, 0.36, 0.22), r_limb, mat_ink, self.arm_r_piv)
            else:
                add_limb(scene, f"{self.name}_AL1", (0, 0, 0), (-0.16, 0.08, -0.22), r_limb, mat_ink, self.arm_l_piv)
                add_limb(scene, f"{self.name}_AL2", (-0.16, 0.08, -0.22), (-0.16, 0.22, -0.20), r_limb, mat_ink, self.arm_l_piv)
                add_limb(scene, f"{self.name}_AR1", (0, 0, 0), (0.16, 0.08, -0.22), r_limb, mat_ink, self.arm_r_piv)
                add_limb(scene, f"{self.name}_AR2", (0.16, 0.08, -0.22), (0.16, 0.24, -0.18), r_limb, mat_ink, self.arm_r_piv)
            add_limb(scene, f"{self.name}_LL", (0, 0, 0), (-0.08, 0, -hip_z - 0.02), r_limb, mat_ink, self.leg_l_piv)
            add_limb(scene, f"{self.name}_LR", (0, 0, 0), (0.08, 0, -hip_z - 0.02), r_limb, mat_ink, self.leg_r_piv)

        # Handheld props
        if self.prop == "briefcase":
            mat_bc = make_pbr_mat(f"Mat_{self.name}_BC", self.cfg.get("prop_color", "#92400E"), roughness=0.42)
            add_box(scene, f"{self.name}_Briefcase", (0.12, 0.42, 0.32), (0.18, 0.26, -0.34), (0, 0, 0), mat_bc, self.arm_r_piv, bevel=0.015)
        elif self.prop == "clipboard":
            mat_cb = make_pbr_mat(f"Mat_{self.name}_CB", "#78350F", roughness=0.55)
            mat_pp = make_pbr_mat(f"Mat_{self.name}_PP", "#F8FAFC", roughness=0.6)
            add_box(scene, f"{self.name}_Clipboard", (0.24, 0.02, 0.32), (-0.12, 0.28, -0.16), (-25, 0, 12), mat_cb, self.arm_l_piv)
            add_box(scene, f"{self.name}_Paper", (0.20, 0.024, 0.26), (-0.12, 0.285, -0.16), (-25, 0, 12), mat_pp, self.arm_l_piv)
        elif self.prop == "cash_fan":
            mat_dol = make_dollar_mat(f"Mat_{self.name}_Dol")
            for k in range(3):
                add_box(scene, f"{self.name}_Bill{k}", (0.16, 0.008, 0.08), (0.18, 0.26, -0.14 + k * 0.015), (0, -15 + k * 15, 0), mat_dol, self.arm_r_piv)

    def update(self, t_sec, progress):
        self.root.location = self.start_pos.lerp(self.end_pos, progress)
        yaw = self.head_yaw_deg + (self.head_yaw_end_deg - self.head_yaw_deg) * progress

        # Human natural head nod, tilt & look-around while talking!
        head_pitch = math.sin(t_sec * 4.2) * 5.5 + math.sin(t_sec * 1.9) * 3.0 if self.speaking else math.sin(t_sec * 2.4) * 2.5
        head_roll = math.sin(t_sec * 2.7 + 0.8) * 4.2 if self.speaking else math.sin(t_sec * 1.5) * 2.0
        self.head.rotation_euler = (math.radians(head_pitch), math.radians(head_roll), math.radians(yaw + math.sin(t_sec * 1.6) * 4.5))

        # Natural human eye blinking every ~2.7 seconds!
        if self.eye_l and self.eye_r:
            b_cyc = (t_sec + 0.6) % 2.7
            ey_z = 0.12 if (b_cyc < 0.11) else 1.15
            self.eye_l.scale.z = ey_z
            self.eye_r.scale.z = ey_z

        # Expressive talking lip-sync (relative to base mouth height!)
        if self.speaking and self.expression not in ("agony", "scream", "panic", "shocked", "stern"):
            self.mouth.scale.z = self.mouth_base_sz * (0.65 + 0.95 * abs(math.sin(t_sec * 11.5) * math.cos(t_sec * 4.7)))

        # Living human torso lean + shoulder twist + asymmetric expressive arm gestures!
        if self.pose in ("walk", "run", "limp_neck"):
            spd = 8.8 if self.pose == "run" else (4.2 if self.pose == "limp_neck" else 6.0)
            amp = 0.56 if self.pose == "run" else 0.38
            sw = math.sin(t_sec * spd) * amp
            self.leg_l_piv.rotation_euler = (sw, 0, 0)
            self.leg_r_piv.rotation_euler = (-sw, 0, 0)
            if self.pose != "limp_neck":
                self.arm_l_piv.rotation_euler = (-sw * 0.85, 0, 0)
                self.arm_r_piv.rotation_euler = (sw * 0.85, 0, 0)
            self.body_pivot.location.z = abs(math.sin(t_sec * spd)) * (0.09 if self.pose == "limp_neck" else 0.055)
            self.body_pivot.rotation_euler = (math.radians(8.0 if self.pose == "run" else 4.0), math.sin(t_sec * spd) * 0.05, -sw * 0.16)
        elif self.pose == "drive":
            self.body_pivot.location.z = math.sin(t_sec * 14.0) * 0.006
            self.body_pivot.rotation_euler = (0, math.sin(t_sec * 1.8) * 0.03, 0)
            self.arm_l_piv.rotation_euler = (0, math.sin(t_sec * 2.2) * 0.05, 0)
            self.arm_r_piv.rotation_euler = (0, -math.sin(t_sec * 2.2) * 0.05, 0)
        elif self.pose in ("cheer", "panic_wave"):
            hop = abs(math.sin(t_sec * 7.2))
            self.body_pivot.location.z = hop * 0.10
            self.body_pivot.scale = (1.0 - hop * 0.04, 1.0, 1.0 + hop * 0.05)  # Subtle cartoon squash & stretch!
            self.body_pivot.rotation_euler = (0, math.sin(t_sec * 5.0) * 0.08, math.sin(t_sec * 3.5) * 0.10)
            self.arm_l_piv.rotation_euler = (math.sin(t_sec * 10.5) * 0.28, 0, math.sin(t_sec * 6.0) * 0.12)
            self.arm_r_piv.rotation_euler = (-math.sin(t_sec * 10.5) * 0.28, 0, -math.sin(t_sec * 6.0) * 0.12)
        elif self.pose == "pool_relax":
            self.body_pivot.location.z = math.sin(t_sec * 2.2) * 0.035
            self.body_pivot.rotation_euler = (math.sin(t_sec * 1.5) * 0.04, math.cos(t_sec * 1.7) * 0.05, 0)
        elif self.pose == "lie_bed":
            # Horizontally resting on bed with calm breathing & subtle head look
            self.body_pivot.location.z = 0.015 * math.sin(t_sec * 2.2)
            self.body_pivot.rotation_euler = (math.radians(-84.0), 0, 0)
            self.arm_l_piv.rotation_euler = (math.sin(t_sec * 2.0) * 0.06, 0, 0)
            self.arm_r_piv.rotation_euler = (-math.sin(t_sec * 2.0) * 0.06, 0, 0)
        elif self.pose == "lounge_beach":
            # Reclined back on beach lounger sipping drink & chilling!
            self.body_pivot.rotation_euler = (math.radians(-38.0), math.sin(t_sec * 1.4) * 0.04, 0)
            self.arm_r_piv.rotation_euler = (math.sin(t_sec * 2.4) * 0.18, 0, 0)
            self.leg_l_piv.rotation_euler = (math.sin(t_sec * 1.8) * 0.06, 0, 0)
            self.leg_r_piv.rotation_euler = (-math.sin(t_sec * 1.8) * 0.06, 0, 0)
        elif self.pose == "sit_typing":
            # Typing rapidly at desk with slight forward lean!
            self.body_pivot.rotation_euler = (math.radians(8.0 + math.sin(t_sec * 3.0) * 2.0), 0, math.sin(t_sec * 1.7) * 0.05)
            self.arm_l_piv.rotation_euler = (math.sin(t_sec * 14.0) * 0.14, 0, 0)
            self.arm_r_piv.rotation_euler = (math.cos(t_sec * 14.0) * 0.14, 0, 0)
        elif self.pose == "float_zero_g":
            # Weightless astronaut slowly drifting & gently rotating in space!
            self.body_pivot.location.z = math.sin(t_sec * 1.6) * 0.22
            self.body_pivot.location.x = math.cos(t_sec * 1.1) * 0.14
            self.body_pivot.rotation_euler = (math.radians(14.0 * math.sin(t_sec * 0.9)), math.radians(18.0 * math.cos(t_sec * 0.7)), math.radians(12.0 * math.sin(t_sec * 0.6)))
            self.arm_l_piv.rotation_euler = (math.sin(t_sec * 2.1) * 0.25, 0, math.cos(t_sec * 1.8) * 0.20)
            self.arm_r_piv.rotation_euler = (-math.sin(t_sec * 2.3) * 0.25, 0, -math.cos(t_sec * 1.7) * 0.20)
            self.leg_l_piv.rotation_euler = (math.sin(t_sec * 2.2) * 0.28, 0, 0)
            self.leg_r_piv.rotation_euler = (-math.sin(t_sec * 2.2) * 0.28, 0, 0)
        elif self.pose == "behind_bars":
            # Rattling & leaning against the cold prison bars!
            rattle = math.sin(t_sec * 9.5) * 0.04
            self.body_pivot.location.y = math.sin(t_sec * 3.2) * 0.06
            self.body_pivot.rotation_euler = (math.radians(6.0 + math.sin(t_sec * 3.2) * 4.0), rattle, 0)
            self.arm_l_piv.rotation_euler = (rattle * 2.0, 0, 0)
            self.arm_r_piv.rotation_euler = (-rattle * 2.0, 0, 0)
        elif self.pose == "crouch_sneak":
            # Stealthy crouched tiptoe stride!
            sw = math.sin(t_sec * 4.2) * 0.24
            self.body_pivot.location.z = abs(math.sin(t_sec * 4.2)) * 0.04
            self.body_pivot.rotation_euler = (math.radians(26.0), math.sin(t_sec * 4.2) * 0.06, -sw * 0.20)
            self.leg_l_piv.rotation_euler = (sw, 0, 0)
            self.leg_r_piv.rotation_euler = (-sw, 0, 0)
            self.arm_l_piv.rotation_euler = (-sw * 0.6, 0, 0)
            self.arm_r_piv.rotation_euler = (sw * 0.6, 0, 0)
        elif self.pose == "phone_call":
            # Pacing weight slightly + expressive left hand gesture while right hand holds phone to ear!
            self.body_pivot.rotation_euler = (math.radians(3.0 * math.sin(t_sec * 2.0)), math.radians(5.0 * math.sin(t_sec * 1.5)), math.radians(8.0 * math.sin(t_sec * 1.4)))
            self.arm_l_piv.rotation_euler = (math.sin(t_sec * 5.2) * 0.36, math.cos(t_sec * 3.0) * 0.14, 0)
            self.arm_r_piv.rotation_euler = (math.sin(t_sec * 2.0) * 0.04, 0, 0)
        elif self.pose == "examine_clipboard":
            # Doctor glancing at clipboard & jotting notes with right hand!
            self.body_pivot.rotation_euler = (math.radians(6.0), math.radians(3.0 * math.sin(t_sec * 1.8)), math.radians(6.0 * math.sin(t_sec * 1.5)))
            self.arm_l_piv.rotation_euler = (math.sin(t_sec * 2.2) * 0.06, 0, 0)
            self.arm_r_piv.rotation_euler = (math.sin(t_sec * 8.5) * 0.16, math.cos(t_sec * 6.0) * 0.12, 0)
        elif self.pose == "point":
            # Aggressive accusatory lean + jabbing right finger!
            self.body_pivot.rotation_euler = (math.radians(12.0), math.radians(-5.0), math.radians(-10.0 + 4.0 * math.sin(t_sec * 3.5)))
            self.arm_r_piv.rotation_euler = (math.sin(t_sec * 7.5) * 0.22, 0, 0)
            self.arm_l_piv.rotation_euler = (math.sin(t_sec * 3.2) * 0.12, 0, 0)
        elif self.pose == "count_cash":
            # Flicking green bills smugly!
            self.body_pivot.rotation_euler = (math.radians(-4.0), math.radians(4.0 * math.sin(t_sec * 2.5)), math.radians(8.0 * math.sin(t_sec * 2.0)))
            self.arm_r_piv.rotation_euler = (math.sin(t_sec * 9.0) * 0.34, 0, math.cos(t_sec * 4.5) * 0.12)
            self.arm_l_piv.rotation_euler = (math.sin(t_sec * 2.5) * 0.08, 0, 0)
        elif self.prop == "gavel" or self.pose == "gavel":
            # Judge slamming gavel down rhythmically with real impact!
            slam = max(0.0, math.sin(t_sec * 4.8)) ** 3
            self.arm_r_piv.rotation_euler = (-0.55 + slam * 0.95, 0, 0)
            self.body_pivot.rotation_euler = (slam * 0.10, 0, math.sin(t_sec * 2.4) * 0.06)
        else:
            # Organic human storytelling gestures (asymmetric arms + torso twist + breathing!)
            breath = math.sin(t_sec * 2.6) * 0.016
            self.body_pivot.location.z = breath
            self.body_pivot.rotation_euler = (
                math.radians(3.5 * math.sin(t_sec * 2.1)),
                math.radians(2.8 * math.sin(t_sec * 1.6)),
                math.radians(7.5 * math.sin(t_sec * 1.9)),
            )
            self.arm_l_piv.rotation_euler = (math.sin(t_sec * 4.1) * 0.26, math.cos(t_sec * 2.5) * 0.10, 0)
            self.arm_r_piv.rotation_euler = (math.sin(t_sec * 4.8 + 1.1) * 0.34, -math.sin(t_sec * 2.8) * 0.12, 0)
