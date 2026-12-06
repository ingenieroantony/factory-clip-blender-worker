"""Stickman v2 (Dale / Ricks-Clips Pro Style):
- Crisp white 2D-feel head with thick black ink outline
- Styled hair (swept_brown, short_black, gray_doctor, cap, police_hat) & sunglasses
- Real clothed torso (casual shirt+collar, suit+tie, doctor coat+stethoscope, police uniform+badge, striped)
- 12 animated facial expressions (smirk, panic, agony/scream, stern, worried, happy, talking, etc.)
- Handheld props (phone, briefcase, clipboard, cash_fan, neck_brace) & seatbelt when driving!
"""

import math
import bpy
from mathutils import Vector

from mat_utils import add_box, add_cylinder, add_limb, add_sphere, make_dollar_mat, make_pbr_mat


class StickmanV2:
    def __init__(self, scene, cfg, idx=0):
        self.cfg = cfg
        self.name = cfg.get("name", f"StickV2_{idx}")
        self.scale = float(cfg.get("scale", 1.0))
        self.pose = cfg.get("pose", "stand_talk")
        self.expression = cfg.get("expression", "smirk")
        self.expression_end = cfg.get("expression_end", self.expression)
        self.speaking = bool(cfg.get("speaking", True))
        self.start_pos = Vector(cfg.get("pos", [0, 0, 0]))
        self.end_pos = Vector(cfg.get("end_pos", cfg.get("pos", [0, 0, 0])))
        self.facing_deg = float(cfg.get("facing_deg", 0.0))
        self.head_yaw_deg = float(cfg.get("head_yaw_deg", 0.0))
        self.head_yaw_end_deg = float(cfg.get("head_yaw_end_deg", self.head_yaw_deg))

        self.outfit = cfg.get("outfit", "casual")  # casual | suit | doctor | police | striped
        self.shirt_color = cfg.get("shirt_color", "#FACC15")  # Dale yellow default
        self.hair = cfg.get("hair", "swept_brown")  # swept_brown | short_black | gray_doctor | cap | police_hat | none
        self.hair_color = cfg.get("hair_color", "#5C3A21")
        self.sunglasses = cfg.get("sunglasses", "none")  # none | wearing | forehead | red_tint
        self.prop = cfg.get("prop", "none")  # none | phone | briefcase | clipboard | cash_fan | neck_brace

        mat_ink = make_pbr_mat(f"Mat_{self.name}_Ink", "#0E1015", roughness=0.52)
        mat_head = make_pbr_mat(f"Mat_{self.name}_Head", "#FAFAFA", roughness=0.42, emission="#FFFFFF", emission_strength=0.22)
        mat_white = make_pbr_mat(f"Mat_{self.name}_White", "#FFFFFF", roughness=0.25, emission="#FFFFFF", emission_strength=0.45)
        mat_shirt = make_pbr_mat(f"Mat_{self.name}_Shirt", self.shirt_color, roughness=0.48)
        mat_sweat = make_pbr_mat(f"Mat_{self.name}_Sweat", "#38BDF8", roughness=0.15, emission="#38BDF8", emission_strength=0.9)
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
        is_seated = self.pose in ("drive", "sit_desk", "sit_hospital_bed")
        is_ground = self.pose == "sit_ground"
        is_pool = self.pose == "pool_relax"

        if is_ground:
            hip_z, sh_z, head_z = 0.16, 0.72, 1.04
        elif is_seated:
            hip_z, sh_z, head_z = 0.46, 0.96, 1.26
        elif is_pool:
            hip_z, sh_z, head_z = 0.42, 0.96, 1.28
        else:
            hip_z, sh_z, head_z = 0.82, 1.38, 1.70

        # --- CLOTHED TORSO (Dale Style Capsule Body with Black Collar/Outline) ---
        torso_h = sh_z - hip_z
        torso_mid_z = (hip_z + sh_z) * 0.5
        if self.outfit == "suit":
            mat_suit = make_pbr_mat(f"Mat_{self.name}_Suit", cfg.get("shirt_color", "#1E293B"), roughness=0.52)
            mat_tie = make_pbr_mat(f"Mat_{self.name}_Tie", cfg.get("tie_color", "#DC2626"), roughness=0.4)
            add_cylinder(scene, f"{self.name}_Torso", radius=0.145, depth=torso_h, location=(0, 0, torso_mid_z), mat=mat_suit, parent=self.body_pivot)
            add_box(scene, f"{self.name}_ShirtV", (0.11, 0.04, torso_h * 0.62), (0, 0.135, sh_z - torso_h * 0.32), (0, 0, 0), mat_white, self.body_pivot)
            add_box(scene, f"{self.name}_Tie", (0.045, 0.03, torso_h * 0.56), (0, 0.152, sh_z - torso_h * 0.34), (0, 0, 0), mat_tie, self.body_pivot)
            # Jacket shoulders & outline rim
            add_sphere(scene, f"{self.name}_TorsoTop", radius=0.146, location=(0, 0, sh_z - 0.02), scale=(1.05, 0.85, 0.45), mat=mat_suit, parent=self.body_pivot, segs=18)
        elif self.outfit == "doctor":
            mat_coat = make_pbr_mat(f"Mat_{self.name}_Coat", "#F8FAFC", roughness=0.45)
            mat_scrub = make_pbr_mat(f"Mat_{self.name}_Scrub", "#38BDF8", roughness=0.5)
            add_cylinder(scene, f"{self.name}_Torso", radius=0.15, depth=torso_h * 1.15, location=(0, 0, torso_mid_z - 0.04), mat=mat_coat, parent=self.body_pivot)
            add_box(scene, f"{self.name}_ScrubV", (0.10, 0.04, torso_h * 0.55), (0, 0.138, sh_z - torso_h * 0.30), (0, 0, 0), mat_scrub, self.body_pivot)
            # Stethoscope around neck
            bpy.ops.mesh.primitive_torus_add(major_radius=0.135, minor_radius=0.016, location=(0, 0.04, sh_z - 0.04), rotation=(math.radians(72), 0, 0))
            steth = bpy.context.active_object
            steth.name = f"{self.name}_Steth"
            steth.data.materials.append(mat_ink)
            steth.parent = self.body_pivot
            add_cylinder(scene, f"{self.name}_StethBell", radius=0.035, depth=0.02, location=(0.07, 0.16, sh_z - 0.24), rotation_deg=(90, 0, 0), mat=make_pbr_mat(f"Mat_{self.name}_Metal", "#CBD5E1", metallic=0.85, roughness=0.2), parent=self.body_pivot)
        elif self.outfit == "police":
            mat_tan = make_pbr_mat(f"Mat_{self.name}_Pol", cfg.get("shirt_color", "#A8997A"), roughness=0.55)
            mat_gold = make_pbr_mat(f"Mat_{self.name}_Badge", "#FBBF24", metallic=0.88, roughness=0.2)
            add_cylinder(scene, f"{self.name}_Torso", radius=0.145, depth=torso_h, location=(0, 0, torso_mid_z), mat=mat_tan, parent=self.body_pivot)
            add_box(scene, f"{self.name}_PolTie", (0.042, 0.03, torso_h * 0.55), (0, 0.145, sh_z - torso_h * 0.32), (0, 0, 0), mat_ink, self.body_pivot)
            add_sphere(scene, f"{self.name}_Badge", radius=0.034, location=(-0.075, 0.145, sh_z - 0.14), scale=(1.0, 0.4, 1.2), mat=mat_gold, parent=self.body_pivot, segs=12)
            add_cylinder(scene, f"{self.name}_Belt", radius=0.152, depth=0.06, location=(0, 0, hip_z + 0.05), mat=mat_ink, parent=self.body_pivot)
        elif self.outfit == "striped":
            mat_s2 = make_pbr_mat(f"Mat_{self.name}_Stripe2", "#FACC15", roughness=0.48)
            add_cylinder(scene, f"{self.name}_Torso", radius=0.142, depth=torso_h, location=(0, 0, torso_mid_z), mat=mat_shirt, parent=self.body_pivot)
            for k in range(3):
                add_cylinder(scene, f"{self.name}_Str{k}", radius=0.146, depth=0.055, location=(0, 0, hip_z + 0.12 + k * 0.16), mat=mat_s2, parent=self.body_pivot)
        else:  # casual (Dale yellow shirt with crisp black collar & outline!)
            add_cylinder(scene, f"{self.name}_Torso", radius=0.142, depth=torso_h, location=(0, 0, torso_mid_z), mat=mat_shirt, parent=self.body_pivot)
            add_sphere(scene, f"{self.name}_TorsoBot", radius=0.142, location=(0, 0, hip_z + 0.02), scale=(1.0, 0.9, 0.5), mat=mat_shirt, parent=self.body_pivot, segs=18)
            add_cylinder(scene, f"{self.name}_Collar", radius=0.125, depth=0.065, location=(0, 0, sh_z - 0.01), mat=mat_ink, parent=self.body_pivot)
            # Jacket center zipper line
            add_box(scene, f"{self.name}_Zip", (0.018, 0.02, torso_h * 0.90), (0, 0.142, torso_mid_z), (0, 0, 0), mat_ink, self.body_pivot)

        # Diagonal black seatbelt automatically when driving!
        if self.pose == "drive":
            add_limb(scene, f"{self.name}_Seatbelt", (-0.12, 0.145, sh_z - 0.02), (0.12, 0.148, hip_z + 0.04), 0.022, mat_ink, self.body_pivot)

        # Optional white orthopedic neck brace
        if self.prop == "neck_brace":
            add_cylinder(scene, f"{self.name}_NeckBrace", radius=0.125, depth=0.12, location=(0, 0, sh_z + 0.07), mat=mat_white, parent=self.body_pivot)

        # --- HEAD GROUP ---
        self.head = bpy.data.objects.new(f"{self.name}_HeadPivot", None)
        self.head.location = (0, 0, head_z)
        self.head.parent = self.body_pivot
        scene.collection.objects.link(self.head)

        # Crisp 2D-style white round face + slightly larger charcoal ink silhouette backing
        add_sphere(scene, f"{self.name}_HeadFill", radius=0.215, location=(0, 0.015, 0), scale=(1.0, 0.48, 1.0), mat=mat_head, parent=self.head, segs=28)
        add_sphere(scene, f"{self.name}_HeadRim", radius=0.242, location=(0, -0.020, 0), scale=(1.0, 0.42, 1.0), mat=mat_ink, parent=self.head, segs=28)

        # Hair & Hats!
        self._build_hair(scene, mat_ink)
        self._build_sunglasses(scene, mat_ink)

        # Face features on +Y front face
        ey = 0.115
        self._build_face(scene, ey, mat_ink, mat_white, mat_sweat, mat_red)

        # --- ARTICULATED ARMS & LEGS ---
        self.arm_l_piv = bpy.data.objects.new(f"{self.name}_ArmL", None)
        self.arm_l_piv.location = (-0.135, 0, sh_z - 0.04)
        self.arm_l_piv.parent = self.body_pivot
        scene.collection.objects.link(self.arm_l_piv)

        self.arm_r_piv = bpy.data.objects.new(f"{self.name}_ArmR", None)
        self.arm_r_piv.location = (0.135, 0, sh_z - 0.04)
        self.arm_r_piv.parent = self.body_pivot
        scene.collection.objects.link(self.arm_r_piv)

        self.leg_l_piv = bpy.data.objects.new(f"{self.name}_LegL", None)
        self.leg_l_piv.location = (-0.065, 0, hip_z)
        self.leg_l_piv.parent = self.body_pivot
        scene.collection.objects.link(self.leg_l_piv)

        self.leg_r_piv = bpy.data.objects.new(f"{self.name}_LegR", None)
        self.leg_r_piv.location = (0.065, 0, hip_z)
        self.leg_r_piv.parent = self.body_pivot
        scene.collection.objects.link(self.leg_r_piv)

        self._build_limbs_and_props(scene, r_limb, hip_z, mat_ink)

    def _build_hair(self, scene, mat_ink):
        if self.hair == "none":
            return
        if self.hair == "police_hat":
            mat_hat = make_pbr_mat(f"Mat_{self.name}_Hat", "#6E5D46", roughness=0.58)
            add_cylinder(scene, f"{self.name}_HatBrim", radius=0.31, depth=0.025, location=(0, 0.02, 0.175), mat=mat_hat, parent=self.head, verts=24)
            add_cylinder(scene, f"{self.name}_HatCrown", radius=0.17, depth=0.15, location=(0, 0.0, 0.25), mat=mat_hat, parent=self.head, verts=20)
            add_cylinder(scene, f"{self.name}_HatBand", radius=0.175, depth=0.032, location=(0, 0.0, 0.195), mat=mat_ink, parent=self.head, verts=20)
            return
        if self.hair == "cap":
            mat_cap = make_pbr_mat(f"Mat_{self.name}_Cap", self.cfg.get("hair_color", "#991B1B"), roughness=0.55)
            add_sphere(scene, f"{self.name}_CapDome", radius=0.225, location=(0, 0.0, 0.08), scale=(1.02, 0.56, 0.72), mat=mat_cap, parent=self.head, segs=20)
            add_box(scene, f"{self.name}_CapVisor", (0.26, 0.20, 0.025), (0, 0.16, 0.13), (-8, 0, 0), mat_cap, self.head)
            return

        hcol = "#9CA3AF" if self.hair == "gray_doctor" else ("#111827" if self.hair == "short_black" else self.hair_color)
        mat_hair = make_pbr_mat(f"Mat_{self.name}_Hair", hcol, roughness=0.55)
        # Dale's signature swooping side-swept hair cap across top/left forehead!
        add_sphere(scene, f"{self.name}_HairTop", radius=0.225, location=(-0.02, 0.025, 0.125), scale=(1.04, 0.54, 0.55), mat=mat_hair, parent=self.head, segs=22)
        if self.hair == "swept_brown":
            add_sphere(scene, f"{self.name}_HairSwoop", radius=0.135, location=(-0.10, 0.075, 0.135), scale=(1.35, 0.45, 0.52), mat=mat_hair, parent=self.head, segs=18)
            add_sphere(scene, f"{self.name}_HairSideR", radius=0.075, location=(0.16, 0.035, 0.095), scale=(0.65, 0.45, 1.15), mat=mat_hair, parent=self.head, segs=14)
        else:
            add_sphere(scene, f"{self.name}_HairPart", radius=0.11, location=(0.06, 0.065, 0.14), scale=(1.25, 0.42, 0.45), mat=mat_hair, parent=self.head, segs=16)

    def _build_sunglasses(self, scene, mat_ink):
        if self.sunglasses == "none":
            return
        lens_col = "#B91C1C" if self.sunglasses == "red_tint" else "#0F172A"
        mat_lens = make_pbr_mat(f"Mat_{self.name}_Lens", lens_col, metallic=0.35, roughness=0.08, coat=0.9)
        z_off = 0.145 if self.sunglasses == "forehead" else 0.028
        y_off = 0.115 if self.sunglasses == "forehead" else 0.125
        add_box(scene, f"{self.name}_GlL", (0.095, 0.022, 0.058), (-0.068, y_off, z_off), (0, 0, 0), mat_lens, self.head, bevel=0.01)
        add_box(scene, f"{self.name}_GlR", (0.095, 0.022, 0.058), (0.068, y_off, z_off), (0, 0, 0), mat_lens, self.head, bevel=0.01)
        add_box(scene, f"{self.name}_GlBridge", (0.05, 0.018, 0.014), (0, y_off, z_off + 0.01), (0, 0, 0), mat_ink, self.head)

    def _build_face(self, scene, ey, mat_ink, mat_white, mat_sweat, mat_red):
        expr = self.expression
        # Eyes
        if expr in ("agony", "scream"):
            # Tightly squeezed shut > < eyes!
            add_box(scene, f"{self.name}_EyeL1", (0.065, 0.018, 0.016), (-0.072, ey, 0.042), (0, 28, 0), mat_ink, self.head)
            add_box(scene, f"{self.name}_EyeL2", (0.065, 0.018, 0.016), (-0.072, ey, 0.018), (0, -28, 0), mat_ink, self.head)
            add_box(scene, f"{self.name}_EyeR1", (0.065, 0.018, 0.016), (0.072, ey, 0.042), (0, -28, 0), mat_ink, self.head)
            add_box(scene, f"{self.name}_EyeR2", (0.065, 0.018, 0.016), (0.072, ey, 0.018), (0, 28, 0), mat_ink, self.head)
        elif expr in ("panic", "shocked"):
            # Giant wide white eyes with tiny terrified pupils (exact Dale victim look!)
            add_sphere(scene, f"{self.name}_EyeWL", radius=0.052, location=(-0.072, ey - 0.004, 0.032), scale=(1.0, 0.35, 1.12), mat=mat_white, parent=self.head, segs=16)
            add_sphere(scene, f"{self.name}_EyeWR", radius=0.052, location=(0.072, ey - 0.004, 0.032), scale=(1.0, 0.35, 1.12), mat=mat_white, parent=self.head, segs=16)
            add_sphere(scene, f"{self.name}_EyeRL", radius=0.058, location=(-0.072, ey - 0.010, 0.032), scale=(1.0, 0.25, 1.12), mat=mat_ink, parent=self.head, segs=16)
            add_sphere(scene, f"{self.name}_EyeRR", radius=0.058, location=(0.072, ey - 0.010, 0.032), scale=(1.0, 0.25, 1.12), mat=mat_ink, parent=self.head, segs=16)
            add_sphere(scene, f"{self.name}_PupL", radius=0.016, location=(-0.072, ey + 0.012, 0.032), scale=(1.0, 0.4, 1.0), mat=mat_ink, parent=self.head, segs=12)
            add_sphere(scene, f"{self.name}_PupR", radius=0.016, location=(0.072, ey + 0.012, 0.032), scale=(1.0, 0.4, 1.0), mat=mat_ink, parent=self.head, segs=12)
        else:
            er = 0.028
            add_sphere(scene, f"{self.name}_EyeL", radius=er, location=(-0.070, ey, 0.028), scale=(1.0, 0.4, 1.15), mat=mat_ink, parent=self.head, segs=14)
            add_sphere(scene, f"{self.name}_EyeR", radius=er, location=(0.070, ey, 0.028), scale=(1.0, 0.4, 1.15), mat=mat_ink, parent=self.head, segs=14)
            add_sphere(scene, f"{self.name}_HiL", radius=0.009, location=(-0.062, ey + 0.014, 0.038), mat=mat_white, parent=self.head, segs=8)
            add_sphere(scene, f"{self.name}_HiR", radius=0.009, location=(0.078, ey + 0.014, 0.038), mat=mat_white, parent=self.head, segs=8)

        # Eyebrows
        if expr in ("smirk", "smug"):
            add_box(scene, f"{self.name}_BrowL", (0.068, 0.018, 0.016), (-0.072, ey + 0.005, 0.078), (0, -14, 0), mat_ink, self.head)
            add_box(scene, f"{self.name}_BrowR", (0.068, 0.018, 0.016), (0.072, ey + 0.005, 0.092), (0, 12, 0), mat_ink, self.head)
        elif expr in ("stern", "angry", "focused"):
            add_box(scene, f"{self.name}_BrowL", (0.072, 0.018, 0.018), (-0.072, ey + 0.005, 0.072), (0, -24, 0), mat_ink, self.head)
            add_box(scene, f"{self.name}_BrowR", (0.072, 0.018, 0.018), (0.072, ey + 0.005, 0.072), (0, 24, 0), mat_ink, self.head)
        elif expr in ("worried", "panic", "shocked"):
            add_box(scene, f"{self.name}_BrowL", (0.068, 0.018, 0.016), (-0.072, ey + 0.005, 0.100), (0, 20, 0), mat_ink, self.head)
            add_box(scene, f"{self.name}_BrowR", (0.068, 0.018, 0.016), (0.072, ey + 0.005, 0.100), (0, -20, 0), mat_ink, self.head)
        else:
            add_box(scene, f"{self.name}_BrowL", (0.064, 0.018, 0.015), (-0.070, ey + 0.005, 0.082), (0, 0, 0), mat_ink, self.head)
            add_box(scene, f"{self.name}_BrowR", (0.064, 0.018, 0.015), (0.070, ey + 0.005, 0.082), (0, 0, 0), mat_ink, self.head)

        # Mouth (with crisp white teeth on Dale smirk/happy, wide scream on agony/panic!)
        if expr in ("smirk", "happy", "smug"):
            self.mouth = add_box(scene, f"{self.name}_Mouth", (0.115, 0.024, 0.042), (0.01, ey + 0.004, -0.065), (0, 6 if expr == "smirk" else 0, 0), mat_ink, self.head, bevel=0.008)
            add_box(scene, f"{self.name}_Teeth", (0.092, 0.014, 0.022), (0.01, ey + 0.012, -0.062), (0, 6 if expr == "smirk" else 0, 0), mat_white, self.head)
        elif expr in ("agony", "scream", "panic", "shocked"):
            self.mouth = add_sphere(scene, f"{self.name}_Mouth", radius=0.052, location=(0, ey + 0.005, -0.075), scale=(1.15, 0.35, 1.35), mat=mat_ink, parent=self.head, segs=16)
            add_sphere(scene, f"{self.name}_Tongue", radius=0.028, location=(0, ey + 0.016, -0.095), scale=(1.0, 0.3, 0.6), mat=mat_red, parent=self.head, segs=12)
        elif expr == "stern":
            self.mouth = add_box(scene, f"{self.name}_Mouth", (0.085, 0.018, 0.016), (0, ey + 0.006, -0.072), (0, 0, 0), mat_ink, self.head)
        else:
            self.mouth = add_sphere(scene, f"{self.name}_Mouth", radius=0.036, location=(0, ey + 0.006, -0.070), scale=(1.15, 0.35, 0.55), mat=mat_ink, parent=self.head, segs=14)

        # Sweat drop on nervous/panicked/agony characters
        if expr in ("worried", "panic", "shocked", "agony"):
            add_sphere(scene, f"{self.name}_Sweat", radius=0.034, location=(0.215, 0.03, 0.08), scale=(0.65, 0.5, 1.45), mat=mat_sweat, parent=self.head, segs=12)

    def _build_limbs_and_props(self, scene, r_limb, hip_z, mat_ink):
        p = self.pose
        if p == "drive":
            # Arms reaching forward gripping steering wheel inside car!
            add_limb(scene, f"{self.name}_AL1", (0, 0, 0), (-0.08, 0.22, -0.04), r_limb, mat_ink, self.arm_l_piv)
            add_limb(scene, f"{self.name}_AL2", (-0.08, 0.22, -0.04), (0.02, 0.44, 0.02), r_limb, mat_ink, self.arm_l_piv)
            add_limb(scene, f"{self.name}_AR1", (0, 0, 0), (0.08, 0.22, -0.04), r_limb, mat_ink, self.arm_r_piv)
            add_limb(scene, f"{self.name}_AR2", (0.08, 0.22, -0.04), (-0.02, 0.44, 0.02), r_limb, mat_ink, self.arm_r_piv)
            # Seated bent legs inside footwell
            add_limb(scene, f"{self.name}_LL1", (0, 0, 0), (-0.04, 0.34, -0.04), r_limb, mat_ink, self.leg_l_piv)
            add_limb(scene, f"{self.name}_LL2", (-0.04, 0.34, -0.04), (-0.04, 0.42, -0.38), r_limb, mat_ink, self.leg_l_piv)
            add_limb(scene, f"{self.name}_LR1", (0, 0, 0), (0.04, 0.34, -0.04), r_limb, mat_ink, self.leg_r_piv)
            add_limb(scene, f"{self.name}_LR2", (0.04, 0.34, -0.04), (0.04, 0.42, -0.38), r_limb, mat_ink, self.leg_r_piv)
        elif p == "sit_ground":
            # Sitting on asphalt leaning back against car tire, gesturing or clutching neck!
            add_limb(scene, f"{self.name}_AL1", (0, 0, 0), (-0.16, 0.12, -0.18), r_limb, mat_ink, self.arm_l_piv)
            add_limb(scene, f"{self.name}_AL2", (-0.16, 0.12, -0.18), (-0.12, 0.18, -0.44), r_limb, mat_ink, self.arm_l_piv)
            add_limb(scene, f"{self.name}_AR1", (0, 0, 0), (0.18, 0.16, 0.08), r_limb, mat_ink, self.arm_r_piv)
            add_limb(scene, f"{self.name}_AR2", (0.18, 0.16, 0.08), (0.04, 0.14, 0.18), r_limb, mat_ink, self.arm_r_piv)
            # Outstretched legs forward on ground
            add_limb(scene, f"{self.name}_LL1", (0, 0, 0), (-0.14, 0.38, -0.04), r_limb, mat_ink, self.leg_l_piv)
            add_limb(scene, f"{self.name}_LL2", (-0.14, 0.38, -0.04), (-0.18, 0.72, -0.10), r_limb, mat_ink, self.leg_l_piv)
            add_limb(scene, f"{self.name}_LR1", (0, 0, 0), (0.14, 0.36, -0.02), r_limb, mat_ink, self.leg_r_piv)
            add_limb(scene, f"{self.name}_LR2", (0.14, 0.36, -0.02), (0.18, 0.70, -0.10), r_limb, mat_ink, self.leg_r_piv)
        elif p == "limp_neck":
            # Right hand clutching neck dramatically, left arm out for balance
            add_limb(scene, f"{self.name}_AL1", (0, 0, 0), (-0.18, 0.08, -0.22), r_limb, mat_ink, self.arm_l_piv)
            add_limb(scene, f"{self.name}_AL2", (-0.18, 0.08, -0.22), (-0.22, 0.18, -0.42), r_limb, mat_ink, self.arm_l_piv)
            add_limb(scene, f"{self.name}_AR1", (0, 0, 0), (0.16, 0.12, 0.06), r_limb, mat_ink, self.arm_r_piv)
            add_limb(scene, f"{self.name}_AR2", (0.16, 0.12, 0.06), (-0.02, 0.12, 0.14), r_limb, mat_ink, self.arm_r_piv)
            add_limb(scene, f"{self.name}_LL", (0, 0, 0), (-0.08, 0.04, -hip_z), r_limb, mat_ink, self.leg_l_piv)
            add_limb(scene, f"{self.name}_LR", (0, 0, 0), (0.08, -0.04, -hip_z), r_limb, mat_ink, self.leg_r_piv)
        elif p in ("cheer", "panic_wave"):
            # Both arms raised high!
            add_limb(scene, f"{self.name}_AL1", (0, 0, 0), (-0.22, 0.06, 0.16), r_limb, mat_ink, self.arm_l_piv)
            add_limb(scene, f"{self.name}_AL2", (-0.22, 0.06, 0.16), (-0.28, 0.10, 0.42), r_limb, mat_ink, self.arm_l_piv)
            add_limb(scene, f"{self.name}_AR1", (0, 0, 0), (0.22, 0.06, 0.16), r_limb, mat_ink, self.arm_r_piv)
            add_limb(scene, f"{self.name}_AR2", (0.22, 0.06, 0.16), (0.28, 0.10, 0.42), r_limb, mat_ink, self.arm_r_piv)
            add_limb(scene, f"{self.name}_LL", (0, 0, 0), (-0.11, 0, -hip_z), r_limb, mat_ink, self.leg_l_piv)
            add_limb(scene, f"{self.name}_LR", (0, 0, 0), (0.11, 0, -hip_z), r_limb, mat_ink, self.leg_r_piv)
        elif p in ("sit_desk", "pool_relax", "sit_hospital_bed"):
            # Right arm holding phone up to ear if prop=="phone", else gesturing
            add_limb(scene, f"{self.name}_AL1", (0, 0, 0), (-0.14, 0.14, -0.18), r_limb, mat_ink, self.arm_l_piv)
            add_limb(scene, f"{self.name}_AL2", (-0.14, 0.14, -0.18), (-0.06, 0.34, -0.16), r_limb, mat_ink, self.arm_l_piv)
            if self.prop == "phone":
                add_limb(scene, f"{self.name}_AR1", (0, 0, 0), (0.18, 0.10, 0.04), r_limb, mat_ink, self.arm_r_piv)
                add_limb(scene, f"{self.name}_AR2", (0.18, 0.10, 0.04), (0.09, 0.08, 0.28), r_limb, mat_ink, self.arm_r_piv)
                mat_ph = make_pbr_mat(f"Mat_{self.name}_Phone", "#F59E0B", metallic=0.85, roughness=0.2)
                add_box(scene, f"{self.name}_Phone", (0.04, 0.09, 0.16), (0.09, 0.09, 0.31), (10, -15, 0), mat_ph, self.arm_r_piv)
            else:
                add_limb(scene, f"{self.name}_AR1", (0, 0, 0), (0.14, 0.16, -0.14), r_limb, mat_ink, self.arm_r_piv)
                add_limb(scene, f"{self.name}_AR2", (0.14, 0.16, -0.14), (0.08, 0.36, -0.10), r_limb, mat_ink, self.arm_r_piv)
            add_limb(scene, f"{self.name}_LL1", (0, 0, 0), (-0.06, 0.32, -0.04), r_limb, mat_ink, self.leg_l_piv)
            add_limb(scene, f"{self.name}_LL2", (-0.06, 0.32, -0.04), (-0.06, 0.36, -0.44), r_limb, mat_ink, self.leg_l_piv)
            add_limb(scene, f"{self.name}_LR1", (0, 0, 0), (0.06, 0.32, -0.04), r_limb, mat_ink, self.leg_r_piv)
            add_limb(scene, f"{self.name}_LR2", (0.06, 0.32, -0.04), (0.06, 0.36, -0.44), r_limb, mat_ink, self.leg_r_piv)
        else:  # stand_talk / walk / run / point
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
            add_limb(scene, f"{self.name}_LL", (0, 0, 0), (-0.08, 0, -hip_z), r_limb, mat_ink, self.leg_l_piv)
            add_limb(scene, f"{self.name}_LR", (0, 0, 0), (0.08, 0, -hip_z), r_limb, mat_ink, self.leg_r_piv)

        # Handheld props attached to right/left hand
        if self.prop == "briefcase":
            mat_bc = make_pbr_mat(f"Mat_{self.name}_BC", self.cfg.get("prop_color", "#92400E"), roughness=0.42)
            add_box(scene, f"{self.name}_Briefcase", (0.12, 0.42, 0.32), (0.18, 0.26, -0.34), (0, 0, 0), mat_bc, self.arm_r_piv, bevel=0.015)
        elif self.prop == "clipboard":
            mat_cb = make_pbr_mat(f"Mat_{self.name}_CB", "#78350F", roughness=0.55)
            mat_pp = make_pbr_mat(f"Mat_{self.name}_PP", "#F8FAFC", roughness=0.6)
            add_box(scene, f"{self.name}_Clipboard", (0.24, 0.02, 0.32), (-0.10, 0.30, -0.16), (-25, 0, 12), mat_cb, self.arm_l_piv)
            add_box(scene, f"{self.name}_Paper", (0.20, 0.024, 0.26), (-0.10, 0.305, -0.16), (-25, 0, 12), mat_pp, self.arm_l_piv)
        elif self.prop == "cash_fan":
            mat_dol = make_dollar_mat(f"Mat_{self.name}_Dol")
            for k in range(3):
                add_box(scene, f"{self.name}_Bill{k}", (0.16, 0.008, 0.08), (0.18, 0.26, -0.14 + k * 0.015), (0, -15 + k * 15, 0), mat_dol, self.arm_r_piv)
        elif self.prop == "phone" and p not in ("sit_desk", "pool_relax", "sit_hospital_bed"):
            mat_ph = make_pbr_mat(f"Mat_{self.name}_PhScr", "#38BDF8", emission="#38BDF8", emission_strength=3.5)
            add_box(scene, f"{self.name}_PhoneHand", (0.08, 0.015, 0.14), (0.04, 0.32, -0.16), (-35, 0, 0), mat_ph, self.arm_r_piv)

    def update(self, t_sec, progress):
        self.root.location = self.start_pos.lerp(self.end_pos, progress)
        yaw = self.head_yaw_deg + (self.head_yaw_end_deg - self.head_yaw_deg) * progress
        self.head.rotation_euler = (math.radians(math.sin(t_sec * 3.0) * 3.2), 0, math.radians(yaw))

        if self.speaking and self.expression not in ("agony", "scream", "panic", "shocked", "stern"):
            self.mouth.scale.z = 0.75 + 0.55 * abs(math.sin(t_sec * 11.0) * math.cos(t_sec * 4.5))

        if self.pose in ("walk", "run", "limp_neck"):
            spd = 8.5 if self.pose == "run" else (4.2 if self.pose == "limp_neck" else 5.8)
            amp = 0.52 if self.pose == "run" else 0.34
            sw = math.sin(t_sec * spd) * amp
            self.leg_l_piv.rotation_euler = (sw, 0, 0)
            self.leg_r_piv.rotation_euler = (-sw, 0, 0)
            if self.pose != "limp_neck":
                self.arm_l_piv.rotation_euler = (-sw * 0.7, 0, 0)
                self.arm_r_piv.rotation_euler = (sw * 0.7, 0, 0)
            self.body_pivot.location.z = abs(math.sin(t_sec * spd)) * (0.09 if self.pose == "limp_neck" else 0.05)
        elif self.pose == "drive":
            self.body_pivot.location.z = math.sin(t_sec * 15.0) * 0.006
            self.arm_l_piv.rotation_euler = (0, math.sin(t_sec * 2.5) * 0.04, 0)
            self.arm_r_piv.rotation_euler = (0, -math.sin(t_sec * 2.5) * 0.04, 0)
        elif self.pose in ("cheer", "panic_wave"):
            self.body_pivot.location.z = abs(math.sin(t_sec * 7.5)) * 0.08
            self.arm_l_piv.rotation_euler = (math.sin(t_sec * 10.0) * 0.18, 0, 0)
            self.arm_r_piv.rotation_euler = (-math.sin(t_sec * 10.0) * 0.18, 0, 0)
        elif self.pose == "pool_relax":
            self.body_pivot.location.z = math.sin(t_sec * 2.2) * 0.035
        else:
            self.body_pivot.location.z = math.sin(t_sec * 2.6) * 0.015
            self.arm_l_piv.rotation_euler = (math.sin(t_sec * 3.6) * 0.12, 0, 0)
            self.arm_r_piv.rotation_euler = (math.cos(t_sec * 4.2) * 0.15, 0, 0)
