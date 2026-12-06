"""10 Additional Full 3D Cinema Environments (Total 20 Worlds — Zero Repetitive Content!):
11. courtroom         (Judge bench, gavel, wood paneling, defendant stand, flag)
12. bank_vault        (Giant steel circular vault door, gold bullion, cash pallets, safety boxes)
13. hospital_er       (Emergency room, hospital bed, glowing ECG monitor, IV pole, curtains)
14. prison_cell       (Metal jail bars, bunk bed, concrete walls, dramatic barred window beam)
15. supermarket       (Grocery aisles stacked with Kenney food-kit products, SALE 3D banner)
16. cafe_restaurant   (Warm coffee shop counter, tables, pendant lights, food-kit cups/pastries)
17. airport_runway    (Runway tarmac, terminal, control tower, stylized airliner)
18. beach_tropical    (Golden sand, turquoise ocean, Kenney palm trees, umbrella & beach chairs)
19. space_station     (Deep starfield, glowing blue Earth planet, Kenney space-kit ships & station)
20. factory_industrial(Industrial AI/energy complex with Kenney city-kit-industrial silos & pipes)
"""

import math
import random
import bpy
from mathutils import Vector

from mat_utils import (
    add_box,
    add_cylinder,
    add_sphere,
    add_text_3d,
    make_asphalt_mat,
    make_dollar_mat,
    make_pbr_mat,
    make_water_mat,
    make_wood_mat,
)


def build_extra_environment(scene, lib, env_type, time_of_day="day", weather="clear", env_opts=None, seed=99):
    rng = random.Random(seed)
    opts = env_opts or {}
    world_anims = []

    if env_type == "courtroom":
        mat_wood = make_wood_mat(dark=True)
        mat_wall = make_pbr_mat("Mat_CrtWall", "#E5D5C0", roughness=0.72)
        mat_floor = make_pbr_mat("Mat_CrtFloor", "#473325", roughness=0.45)
        mat_gold = make_pbr_mat("Mat_CrtGold", "#D97706", metallic=0.85, roughness=0.22)
        add_box(scene, "Crt_Floor", (14, 14, 0.1), (0, 2, -0.05), (0, 0, 0), mat_floor)
        add_box(scene, "Crt_BackWall", (14, 0.2, 5.5), (0, 5.5, 2.75), (0, 0, 0), mat_wall)
        add_box(scene, "Crt_WoodPanel", (14, 0.24, 2.2), (0, 5.42, 1.1), (0, 0, 0), mat_wood)
        add_box(scene, "Crt_LeftWall", (0.2, 14, 5.5), (-6.0, 2, 2.75), (0, 0, 0), mat_wall)
        add_box(scene, "Crt_RightWall", (0.2, 14, 5.5), (6.0, 2, 2.75), (0, 0, 0), mat_wall)
        # Raised Judge Bench + Gold Emblem + Seal
        add_box(scene, "Crt_Bench", (4.6, 1.4, 1.35), (0, 3.2, 0.675), (0, 0, 0), mat_wood, bevel=0.04)
        add_box(scene, "Crt_Step", (5.2, 2.2, 0.30), (0, 3.6, 0.15), (0, 0, 0), mat_wood)
        add_cylinder(scene, "Crt_Seal", 0.55, 0.08, (0, 5.32, 3.35), (90, 0, 0), mat_gold)
        add_text_3d(scene, "Crt_Txt", opts.get("sign_text", "SUPREME COURT"), (0, 5.26, 4.25), (90, 0, 0), size=0.42, extrude=0.02, mat=mat_gold)
        # Defendant & Lawyer tables + RICH COURTROOM SET DRESSING (law books, mic, flags, gallery benches, lamps!)
        add_box(scene, "Crt_DefDesk", (2.6, 1.0, 0.85), (-2.0, -0.2, 0.425), (0, 0, 0), mat_wood, bevel=0.03)
        add_box(scene, "Crt_ProsDesk", (2.6, 1.0, 0.85), (2.0, -0.2, 0.425), (0, 0, 0), mat_wood, bevel=0.03)
        lib.spawn(scene, "furniture-kit/books.glb", "Crt_Books1", location=(-1.1, 3.0, 1.35), target_height=0.22)
        lib.spawn(scene, "furniture-kit/books.glb", "Crt_Books2", location=(1.1, 3.0, 1.35), rotation_deg=(0, 0, 35), target_height=0.22)
        lib.spawn(scene, "furniture-kit/chairModernCushion.glb", "Crt_WitChair", location=(-2.9, 2.7, 0.0), rotation_deg=(0, 0, -45), target_height=0.95)
        lib.spawn(scene, "furniture-kit/bench.glb", "Crt_BenchL", location=(-3.2, -2.5, 0.0), target_height=0.82)
        lib.spawn(scene, "furniture-kit/bench.glb", "Crt_BenchR", location=(3.2, -2.5, 0.0), target_height=0.82)
        # Ceremonial flags flanking Judge bench + brass microphone
        for side, fx, fcol in (("L", -3.4, "#1D4ED8"), ("R", 3.4, "#DC2626")):
            add_cylinder(scene, f"Crt_FPole_{side}", 0.035, 3.4, (fx, 4.6, 1.7), mat=mat_gold)
            add_box(scene, f"Crt_Flag_{side}", (0.55, 0.12, 1.65), (fx, 4.5, 2.35), (0, 0, 12), make_pbr_mat(f"Mat_Flg_{side}", fcol, roughness=0.6))
        add_cylinder(scene, "Crt_MicStem", 0.012, 0.25, (0.35, 2.75, 1.48), (-22, 0, 0), make_pbr_mat("Mat_Mic", "#0F172A"))
        add_sphere(scene, "Crt_MicHead", 0.035, (0.35, 2.68, 1.60), mat=make_pbr_mat("Mat_MicH", "#334155", metallic=0.8))
        _add_area_light(scene, "CrtKey", (0, -2.5, 4.4), (35, 0, 0), 420.0, (1.0, 0.94, 0.84), 3.2)
        _add_area_light(scene, "CrtFill", (-3.5, 2.0, 3.5), (45, 0, -45), 180.0, (0.85, 0.92, 1.0), 2.5)

    elif env_type == "bank_vault":
        mat_steel = make_pbr_mat("Mat_VSteel", "#334155", metallic=0.82, roughness=0.26)
        mat_chrome = make_pbr_mat("Mat_VChrome", "#CBD5E1", metallic=0.95, roughness=0.14)
        mat_gold = make_pbr_mat("Mat_VGold", "#F59E0B", metallic=0.95, roughness=0.14, emission="#F59E0B", emission_strength=0.28)
        mat_floor = make_pbr_mat("Mat_VFloor", "#0F172A", metallic=0.3, roughness=0.18)
        add_box(scene, "V_Floor", (16, 16, 0.1), (0, 2, -0.05), (0, 0, 0), mat_floor)
        add_box(scene, "V_BackWall", (14, 0.4, 6.0), (0, 6.5, 3.0), (0, 0, 0), mat_steel)
        add_box(scene, "V_LeftWall", (0.4, 14, 6.0), (-5.5, 2.0, 3.0), (0, 0, 0), mat_steel)
        add_box(scene, "V_RightWall", (0.4, 14, 6.0), (5.5, 2.0, 3.0), (0, 0, 0), mat_steel)
        # Giant Circular Steel Vault Door + Wheel Spokes!
        add_cylinder(scene, "V_DoorRim", 2.35, 0.35, (0, 6.2, 2.55), (90, 0, 0), mat_chrome, verts=32)
        add_cylinder(scene, "V_DoorCore", 2.05, 0.42, (0, 6.18, 2.55), (90, 0, 0), mat_steel, verts=32)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.85, minor_radius=0.07, location=(0, 5.92, 2.55), rotation=(math.radians(90), 0, 0))
        wh = bpy.context.active_object
        wh.data.materials.append(mat_chrome)
        world_anims.append(("spin_y", wh, 35.0))
        # Stacked Gold Bullion Pyramids + Green Dollar Pallets!
        mat_dol = make_dollar_mat("Mat_VDol")
        for gx, gy in ((-2.4, 2.6), (2.4, 2.6), (0.0, 3.6)):
            for row, cnt in ((0, 3), (1, 2), (2, 1)):
                for k in range(cnt):
                    ox = gx + (k - (cnt - 1) * 0.5) * 0.52
                    add_box(scene, f"VGold_{gx}_{row}_{k}", (0.44, 0.95, 0.24), (ox, gy, 0.12 + row * 0.24), (0, 0, 0), mat_gold, bevel=0.03)
        for i in range(48):
            add_box(scene, f"VCash_{i}", (0.48, 0.24, 0.16), (rng.uniform(-3.8, 3.8), rng.uniform(0.2, 4.8), rng.uniform(0.08, 0.65)), (0, 0, rng.uniform(0, 180)), mat_dol)
        # RICH BANK VAULT SET DRESSING (walls of safety deposit boxes, security laser beams, CCTV camera, steel money cart!)
        for side, wx in (("L", -5.15), ("R", 5.15)):
            for row in range(4):
                for col in range(5):
                    add_box(scene, f"VBox_{side}_{row}_{col}", (0.16, 0.72, 0.48), (wx, -0.5 + col * 1.15, 0.65 + row * 0.62), (0, 0, 0), mat_chrome, bevel=0.015)
        mat_laser = make_pbr_mat("Mat_VLaser", "#EF4444", emission="#EF4444", emission_strength=9.0)
        add_cylinder(scene, "V_Laser1", 0.016, 10.6, (0, 1.2, 1.4), (0, 90, 14), mat_laser)
        add_cylinder(scene, "V_Laser2", 0.016, 10.6, (0, 1.8, 2.2), (0, 90, -14), mat_laser)
        add_box(scene, "V_Cart", (1.2, 0.72, 0.12), (-2.6, 0.4, 0.55), (0, 0, 22), mat_chrome)
        add_box(scene, "V_CCTV", (0.22, 0.42, 0.18), (4.8, 5.6, 4.6), (25, 0, 35), mat_steel)
        add_sphere(scene, "V_CCTVRed", 0.035, (4.7, 5.38, 4.55), mat=mat_laser, segs=8)
        _add_area_light(scene, "VKey", (0, -2.5, 4.6), (38, 0, 0), 650.0, (1.0, 0.92, 0.72), 3.0)
        _add_area_light(scene, "VCyan", (-4.0, 1.5, 3.2), (55, 0, -55), 320.0, (0.20, 0.78, 1.0), 2.5)

    elif env_type == "hospital_er":
        mat_wall = make_pbr_mat("Mat_HWall", "#E0F2FE", roughness=0.55)
        mat_floor = make_pbr_mat("Mat_HFloor", "#F8FAFC", roughness=0.25)
        mat_curt = make_pbr_mat("Mat_HCurt", "#38BDF8", roughness=0.72)
        mat_ecg = make_pbr_mat("Mat_ECG", "#10B981", emission="#22C55E", emission_strength=6.0)
        add_box(scene, "H_Floor", (12, 12, 0.1), (0, 2, -0.05), (0, 0, 0), mat_floor)
        add_box(scene, "H_WallB", (12, 0.18, 4.5), (0, 4.8, 2.25), (0, 0, 0), mat_wall)
        add_box(scene, "H_WallL", (0.18, 12, 4.5), (-4.5, 2, 2.25), (0, 0, 0), mat_wall)
        add_box(scene, "H_Curtain", (0.12, 3.6, 3.2), (3.2, 2.2, 1.8), (0, 0, 0), mat_curt)
        # Hospital Bed WITH 4 solid legs touching Z = 0.0 + Glowing Vital Signs Monitor!
        mat_hframe = make_pbr_mat("Mat_HFrame", "#94A3B8", metallic=0.7, roughness=0.25)
        add_box(scene, "H_BedMat", (1.15, 2.2, 0.28), (0, 2.2, 0.78), (0, 0, 0), make_pbr_mat("Mat_HMat", "#FFFFFF"), bevel=0.05)
        add_box(scene, "H_Blanket", (1.18, 1.45, 0.30), (0, 1.9, 0.80), (0, 0, 0), mat_curt, bevel=0.05)
        add_box(scene, "H_HeadB", (1.20, 0.12, 0.90), (0, 3.3, 1.0), (0, 0, 0), mat_hframe)
        add_box(scene, "H_FootB", (1.20, 0.10, 0.55), (0, 1.1, 0.72), (0, 0, 0), mat_hframe)
        for lx in (-0.52, 0.52):
            for ly in (1.18, 3.22):
                add_cylinder(scene, f"H_Leg_{lx}_{ly}", 0.04, 0.66, (lx, ly, 0.33), mat=mat_hframe)
        add_box(scene, "H_MonStand", (0.45, 0.38, 1.25), (-1.45, 2.8, 0.625), (0, 0, 0), make_pbr_mat("Mat_HMon", "#1E293B"))
        add_box(scene, "H_MonScr", (0.62, 0.08, 0.44), (-1.45, 2.75, 1.55), (0, 0, 18), make_pbr_mat("Mat_HScr", "#022C22", emission="#064E3B", emission_strength=2.5))
        add_text_3d(scene, "H_ECGTxt", opts.get("ecg_text", "BPM 118\n---/\\---"), (-1.42, 2.68, 1.55), (90, 0, 18), size=0.11, extrude=0.005, mat=mat_ecg)
        # RICH HOSPITAL ER SET DRESSING (pillow, IV pole, cabinets, waiting chairs, overhead surgical lamp, EMERGENCY sign!)
        add_box(scene, "H_Pillow", (0.72, 0.38, 0.14), (0, 2.95, 0.98), (12, 0, 0), make_pbr_mat("Mat_HPil", "#F8FAFC"), bevel=0.04)
        add_cylinder(scene, "H_IVPole", 0.022, 2.1, (0.85, 2.85, 1.05), mat=mat_hframe)
        add_box(scene, "H_IVBag", (0.14, 0.07, 0.24), (0.85, 2.85, 1.92), (0, 0, 0), make_pbr_mat("Mat_HIV", "#7DD3FC", alpha=0.65))
        lib.spawn(scene, "furniture-kit/sideTableDrawers.glb", "H_SideTab", location=(1.25, 2.1, 0.0), rotation_deg=(0, 0, 180), target_height=0.72)
        lib.spawn(scene, "furniture-kit/cabinetBedDrawer.glb", "H_Cab1", location=(-2.4, 4.2, 0.0), rotation_deg=(0, 0, 180), target_height=0.95)
        lib.spawn(scene, "furniture-kit/chairModernCushion.glb", "H_Chair1", location=(1.85, 0.5, 0.0), rotation_deg=(0, 0, -145), target_height=0.88)
        lib.spawn(scene, "furniture-kit/bookcaseClosed.glb", "H_MedCab", location=(2.2, 4.2, 0.0), rotation_deg=(0, 0, 180), target_height=1.95)
        add_box(scene, "H_EmSign", (1.65, 0.10, 0.42), (0.2, 4.68, 3.25), (0, 0, 0), make_pbr_mat("Mat_HEmBg", "#DC2626", emission="#EF4444", emission_strength=1.2))
        add_text_3d(scene, "H_EmTxt", "EMERGENCY", (0.2, 4.60, 3.25), (90, 0, 0), size=0.22, extrude=0.01, mat=make_pbr_mat("Mat_HEmW", "#FFFFFF", emission="#FFFFFF", emission_strength=2.5))
        add_cylinder(scene, "H_SurgLamp", 0.42, 0.14, (0.0, 2.1, 3.35), mat=make_pbr_mat("Mat_SLamp", "#F8FAFC", emission="#E0F2FE", emission_strength=3.0))
        _add_area_light(scene, "HKey", (0, 0.5, 3.8), (15, 0, 0), 480.0, (0.95, 0.98, 1.0), 3.6)

    elif env_type == "prison_cell":
        mat_conc = make_pbr_mat("Mat_PConc", "#475569", roughness=0.85)
        mat_bar = make_pbr_mat("Mat_PBar", "#0F172A", metallic=0.85, roughness=0.28)
        add_box(scene, "P_Floor", (10, 10, 0.1), (0, 2, -0.05), (0, 0, 0), mat_conc)
        add_box(scene, "P_WallB", (10, 0.25, 4.6), (0, 4.5, 2.3), (0, 0, 0), mat_conc)
        add_box(scene, "P_WallL", (0.25, 10, 4.6), (-3.2, 2, 2.3), (0, 0, 0), mat_conc)
        add_box(scene, "P_WallR", (0.25, 10, 4.6), (3.2, 2, 2.3), (0, 0, 0), mat_conc)
        # Foreground vertical steel jail bars (clear center gap so prisoner face is 100% unobstructed!)
        for bx in (-2.25, -1.65, -1.05, -0.45, 0.45, 1.05, 1.65, 2.25):
            add_cylinder(scene, f"PBar_{bx}", 0.028, 4.6, (bx, -1.1, 2.3), mat=mat_bar)
        add_box(scene, "PBarCrossLow", (5.4, 0.07, 0.08), (0, -1.1, 0.72), (0, 0, 0), mat_bar)
        add_box(scene, "PBarCrossHigh", (5.4, 0.07, 0.08), (0, -1.1, 2.35), (0, 0, 0), mat_bar)
        # Prison bunk bed + RICH CELL SET DRESSING (pillow, blanket, metal sink, toilet, shelf with books, pipes!)
        add_box(scene, "P_Bunk1", (1.1, 2.1, 0.18), (-2.45, 2.6, 0.55), (0, 0, 0), make_pbr_mat("Mat_PBed", "#CBD5E1"))
        add_box(scene, "P_Bunk2", (1.1, 2.1, 0.18), (-2.45, 2.6, 1.85), (0, 0, 0), make_pbr_mat("Mat_PBed2", "#94A3B8"))
        add_box(scene, "P_Pillow", (0.65, 0.35, 0.12), (-2.45, 3.3, 0.70), (0, 0, 0), make_pbr_mat("Mat_PPil", "#F8FAFC"))
        add_box(scene, "P_Blanket", (1.08, 1.25, 0.06), (-2.45, 2.2, 0.67), (0, 0, 0), make_pbr_mat("Mat_PBlk", "#334155"))
        lib.spawn(scene, "furniture-kit/bathroomSink.glb", "P_Sink", location=(2.25, 3.8, 0.0), rotation_deg=(0, 0, -90), target_height=0.92)
        lib.spawn(scene, "furniture-kit/books.glb", "P_Books", location=(1.4, 4.1, 1.25), target_height=0.22)
        add_box(scene, "P_Shelf", (1.2, 0.35, 0.06), (1.4, 4.2, 1.22), (0, 0, 0), mat_bar)
        add_cylinder(scene, "P_Pipe1", 0.055, 4.5, (-2.95, 4.25, 2.25), mat=mat_bar)
        add_cylinder(scene, "P_Pipe2", 0.04, 4.5, (-2.78, 4.25, 2.25), mat=make_pbr_mat("Mat_PRust", "#78350F", metallic=0.6, roughness=0.5))
        # Dramatic light window high on back wall
        add_box(scene, "P_WinGlow", (1.4, 0.1, 0.8), (1.0, 4.35, 3.2), (0, 0, 0), make_pbr_mat("Mat_PWinG", "#BAE6FD", emission="#7DD3FC", emission_strength=8.0))
        _add_area_light(scene, "PKey", (1.0, 3.8, 3.1), (58, 0, 180), 420.0, (0.75, 0.88, 1.0), 1.4)
        _add_area_light(scene, "PFill", (0.0, -2.5, 2.4), (72, 0, 0), 140.0, (1.0, 0.90, 0.75), 2.0)

    elif env_type == "supermarket":
        mat_floor = make_pbr_mat("Mat_SMFloor", "#F1F5F9", roughness=0.22)
        mat_shelf = make_pbr_mat("Mat_SMShelf", "#334155", metallic=0.4, roughness=0.4)
        add_box(scene, "SM_Floor", (22, 26, 0.1), (0, 6, -0.05), (0, 0, 0), mat_floor)
        # Left & Right Grocery Aisles stocked with Kenney food-kit products!
        foods = ["food-kit/burger.glb", "food-kit/pizza.glb", "food-kit/soda-can.glb", "food-kit/carton.glb", "food-kit/apple.glb", "food-kit/cup-coffee.glb"]
        for side, sx in (("L", -2.8), ("R", 2.8)):
            for y in range(-2, 16, 4):
                add_box(scene, f"Shelf_{side}_{y}", (1.1, 3.6, 2.4), (sx, y, 1.2), (0, 0, 0), mat_shelf)
                for lvl in (0.65, 1.35, 2.05):
                    for fy in (-1.2, 0.0, 1.2):
                        lib.spawn(scene, rng.choice(foods), f"Food_{side}_{y}_{lvl}_{fy}", location=(sx * 0.78, y + fy, lvl), target_height=0.36)
        add_box(scene, "SM_Sign", (3.8, 0.12, 0.9), (0, 8.0, 3.6), (0, 0, 0), make_pbr_mat("Mat_SMSign", "#DC2626"))
        add_text_3d(scene, "SM_Txt", opts.get("sign_text", "MEGA SALE 50%"), (0, 7.92, 3.6), (90, 0, 0), size=0.38, extrude=0.02, mat=make_pbr_mat("Mat_SMW", "#FFFFFF", emission="#FFFFFF", emission_strength=1.5))
        # Enclosed supermarket walls, ceiling fluorescent strips, refrigerated cooler, checkout counter & shopping cart!
        mat_smw = make_pbr_mat("Mat_SMWall", "#E2E8F0", roughness=0.6)
        add_box(scene, "SM_BackW", (22, 0.25, 5.2), (0, 17.0, 2.6), (0, 0, 0), mat_smw)
        add_box(scene, "SM_LeftW", (0.25, 26, 5.2), (-6.8, 6.0, 2.6), (0, 0, 0), mat_smw)
        add_box(scene, "SM_RightW", (0.25, 26, 5.2), (6.8, 6.0, 2.6), (0, 0, 0), mat_smw)
        add_box(scene, "SM_Ceil", (16, 26, 0.18), (0, 6.0, 4.8), (0, 0, 0), mat_smw)
        mat_fl = make_pbr_mat("Mat_SMFl", "#FFFFFF", emission="#F8FAFC", emission_strength=7.5)
        for fy in (0.0, 5.0, 10.0):
            add_box(scene, f"SM_TubeL_{fy}", (0.22, 3.2, 0.08), (-1.4, fy, 4.68), (0, 0, 0), mat_fl)
            add_box(scene, f"SM_TubeR_{fy}", (0.22, 3.2, 0.08), (1.4, fy, 4.68), (0, 0, 0), mat_fl)
        # Refrigerated drink cooler on back wall + shopping cart in aisle
        add_box(scene, "SM_Cooler", (5.2, 0.85, 2.6), (0, 14.5, 1.3), (0, 0, 0), make_pbr_mat("Mat_SMCool", "#38BDF8", emission="#0284C7", emission_strength=1.4))
        mat_cart = make_pbr_mat("Mat_Cart", "#94A3B8", metallic=0.85, roughness=0.2)
        add_box(scene, "SM_CartBas", (0.62, 0.88, 0.45), (-1.05, 1.8, 0.65), (0, 0, 14), mat_cart, bevel=0.03)
        add_box(scene, "SM_CartHdl", (0.64, 0.05, 0.05), (-1.05, 1.32, 0.98), (0, 0, 14), make_pbr_mat("Mat_CHdl", "#DC2626"))
        _add_area_light(scene, "SMKey", (0, 2, 4.4), (0, 0, 0), 580.0, (1.0, 0.98, 0.95), 4.5)

    elif env_type == "cafe_restaurant":
        mat_wood = make_wood_mat(dark=False)
        mat_wood_d = make_wood_mat(dark=True)
        mat_wall = make_pbr_mat("Mat_CfWall", "#FEF3C7", roughness=0.72)
        add_box(scene, "Cf_Floor", (12, 12, 0.1), (0, 2, -0.05), (0, 0, 0), mat_wood)
        add_box(scene, "Cf_Back", (12, 0.2, 4.5), (0, 5.2, 2.25), (0, 0, 0), mat_wall)
        add_box(scene, "Cf_LeftW", (0.2, 12, 4.5), (-4.6, 2.0, 2.25), (0, 0, 0), mat_wall)
        add_box(scene, "Cf_RightW", (0.2, 12, 4.5), (4.6, 2.0, 2.25), (0, 0, 0), mat_wall)
        add_box(scene, "Cf_Wainscot", (12, 0.24, 1.25), (0, 5.12, 0.625), (0, 0, 0), mat_wood_d)
        add_box(scene, "Cf_Counter", (6.5, 1.1, 1.05), (0, 3.4, 0.525), (0, 0, 0), mat_wood_d, bevel=0.03)
        # RICH CAFE SET DRESSING (menu chalkboard, chrome espresso machine, pastry display, chairs, plants, lamp cords!)
        add_box(scene, "Cf_MenuBoard", (3.2, 0.08, 1.35), (0.0, 5.02, 2.85), (0, 0, 0), make_pbr_mat("Mat_MenuB", "#0F172A", roughness=0.85))
        add_text_3d(scene, "Cf_MenuTxt", "CAFE & BAKERY\nESPRESSO $4", (0.0, 4.95, 2.85), (90, 0, 0), size=0.25, extrude=0.01, mat=make_pbr_mat("Mat_Chalk", "#FEF08A", emission="#FEF08A", emission_strength=0.9))
        add_box(scene, "Cf_Espresso", (0.78, 0.48, 0.56), (-1.4, 3.45, 1.33), (0, 0, 0), make_pbr_mat("Mat_Espr", "#CBD5E1", metallic=0.9, roughness=0.18), bevel=0.03)
        add_box(scene, "Cf_PastryCase", (1.45, 0.62, 0.58), (1.35, 3.35, 1.34), (0, 0, 0), make_pbr_mat("Mat_PGlass", "#E0F2FE", roughness=0.1, alpha=0.38))
        lib.spawn(scene, "food-kit/pizza.glb", "Cf_Past1", location=(1.1, 3.35, 1.12), target_height=0.16)
        lib.spawn(scene, "food-kit/apple.glb", "Cf_Past2", location=(1.6, 3.35, 1.12), target_height=0.16)
        lib.spawn(scene, "furniture-kit/tableRound.glb", "Cf_Tab1", location=(-1.6, 0.5, 0), target_height=0.80)
        lib.spawn(scene, "furniture-kit/tableRound.glb", "Cf_Tab2", location=(1.8, 0.5, 0), target_height=0.80)
        lib.spawn(scene, "furniture-kit/chairModernCushion.glb", "Cf_Ch1", location=(-2.35, 0.5, 0), rotation_deg=(0, 0, 90), target_height=0.85)
        lib.spawn(scene, "furniture-kit/chairModernCushion.glb", "Cf_Ch2", location=(-0.85, 0.5, 0), rotation_deg=(0, 0, -90), target_height=0.85)
        lib.spawn(scene, "furniture-kit/chairModernCushion.glb", "Cf_Ch3", location=(1.05, 0.5, 0), rotation_deg=(0, 0, 90), target_height=0.85)
        lib.spawn(scene, "furniture-kit/chairModernCushion.glb", "Cf_Ch4", location=(2.55, 0.5, 0), rotation_deg=(0, 0, -90), target_height=0.85)
        lib.spawn(scene, "food-kit/cup-coffee.glb", "Cf_Cup1", location=(-1.6, 0.5, 0.80), target_height=0.22)
        lib.spawn(scene, "food-kit/burger.glb", "Cf_Burg", location=(1.8, 0.5, 0.80), target_height=0.20)
        lib.spawn(scene, "nature-kit/plant_bushDetailed.glb", "Cf_PlantL", location=(-3.6, 4.2, 0.42), target_height=1.2)
        add_cylinder(scene, "Cf_PotL", 0.24, 0.44, (-3.6, 4.2, 0.22), mat=make_pbr_mat("Mat_CfPot", "#92400E"))
        # Warm glowing pendant bulbs WITH ceiling cords & metal shades!
        mat_pb = make_pbr_mat("Mat_CfBulb", "#FEF08A", emission="#FDE047", emission_strength=18.0)
        mat_cord = make_pbr_mat("Mat_CfCord", "#0F172A", roughness=0.5)
        for px in (-2.0, 0.0, 2.0):
            add_cylinder(scene, f"CfCord_{px}", 0.015, 1.4, (px, 2.2, 3.85), mat=mat_cord)
            add_sphere(scene, f"CfBulb_{px}", 0.14, (px, 2.2, 3.1), mat=mat_pb, segs=12)
        _add_area_light(scene, "CfKey", (0, 1.2, 3.5), (18, 0, 0), 460.0, (1.0, 0.88, 0.68), 3.4)

    elif env_type == "beach_tropical":
        mat_sand = make_pbr_mat("Mat_Sand", "#FDE68A", roughness=0.85)
        add_box(scene, "B_Sand", (80, 16, 0.2), (0, -1.0, -0.1), (0, 0, 0), mat_sand)
        add_box(scene, "B_Ocean", (120, 90, 0.14), (0, 51.0, -0.08), (0, 0, 0), make_water_mat("Mat_Ocean"))
        for i, (px, py) in enumerate(((-2.4, 4.2), (2.6, 4.6), (-5.2, 6.0), (5.5, 6.2), (-0.8, 6.5), (4.2, 3.0))):
            lib.spawn(scene, rng.choice(["nature-kit/tree_palmBend.glb", "nature-kit/tree_palmTall.glb"]), f"Palm_{i}", location=(px, py, 0), rotation_deg=(0, 0, i * 65), target_height=rng.uniform(4.4, 6.0))
        # RICH REAL-LIFE BEACH SET DRESSING (lounge chairs, colorful towels, cooler, beach ball, surfboard, rocks, bushes, sailboat on ocean!)
        add_cylinder(scene, "Umb_Pole", 0.04, 2.3, (1.5, 2.2, 1.15), mat=make_pbr_mat("Mat_UP", "#E2E8F0"))
        bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=1.35, radius2=0.08, depth=0.42, location=(1.5, 2.2, 2.35))
        bpy.context.active_object.data.materials.append(make_pbr_mat("Mat_Umb", "#EF4444", roughness=0.5))
        # Beach loungers + towels + ice cooler + colorful beach ball + surfboard stuck in sand!
        lib.spawn(scene, "furniture-kit/loungeChairRelax.glb", "B_Lounger1", location=(1.2, 1.8, 0.0), rotation_deg=(0, 0, -25), target_height=0.72)
        lib.spawn(scene, "furniture-kit/loungeChairRelax.glb", "B_Lounger2", location=(-1.8, 2.2, 0.0), rotation_deg=(0, 0, 22), target_height=0.72)
        add_box(scene, "B_Towel1", (0.95, 1.85, 0.025), (-1.9, 0.2, 0.02), (0, 0, 14), make_pbr_mat("Mat_Tow1", "#38BDF8", roughness=0.8))
        add_box(scene, "B_Towel2", (0.90, 1.75, 0.025), (1.9, 0.1, 0.02), (0, 0, -10), make_pbr_mat("Mat_Tow2", "#F59E0B", roughness=0.8))
        add_box(scene, "B_Cooler", (0.58, 0.36, 0.42), (0.85, 0.85, 0.21), (0, 0, 28), make_pbr_mat("Mat_Cooler", "#2563EB", roughness=0.35), bevel=0.03)
        add_box(scene, "B_CoolLid", (0.60, 0.38, 0.08), (0.85, 0.85, 0.44), (0, 0, 28), make_pbr_mat("Mat_CoolL", "#FFFFFF", roughness=0.3))
        add_sphere(scene, "B_Ball", 0.24, (-1.15, 0.55, 0.24), mat=make_pbr_mat("Mat_Ball", "#F97316", roughness=0.25, coat=0.6), segs=16)
        add_box(scene, "B_Surfboard", (0.48, 0.08, 2.15), (-2.85, 3.1, 0.92), (-12, 8, 20), make_pbr_mat("Mat_Surf", "#10B981", roughness=0.2, coat=0.8), bevel=0.04)
        for rx, ry, rh in ((-3.5, 5.5, 1.1), (3.8, 5.2, 1.3), (-0.4, 5.8, 0.7)):
            lib.spawn(scene, "nature-kit/rock_largeA.glb", f"BRock_{rx}", location=(rx, ry, -0.05), target_height=rh)
            lib.spawn(scene, "nature-kit/plant_bushLarge.glb", f"BBush_{rx}", location=(rx + 0.8, ry - 0.5, -0.02), target_height=0.9)
        # Sailboat floating out on the ocean!
        boat = bpy.data.objects.new("B_Sailboat", None)
        boat.location = Vector((3.2, 22.0, 0.2))
        scene.collection.objects.link(boat)
        add_box(scene, "Boat_Hull", (1.6, 4.2, 0.85), (0, 0, 0.2), (0, 0, 25), make_pbr_mat("Mat_BHull", "#FFFFFF", roughness=0.25), boat, bevel=0.1)
        add_cylinder(scene, "Boat_Mast", 0.06, 4.5, (0, 0, 2.4), mat=make_pbr_mat("Mat_BMast", "#94A3B8"), parent=boat)
        add_box(scene, "Boat_Sail", (0.06, 2.4, 3.2), (0, 0.8, 2.5), (0, 0, 25), make_pbr_mat("Mat_BSail", "#F8FAFC", roughness=0.6), boat)
        world_anims.append(("bob", boat, 0.2))

    elif env_type == "space_station":
        # Rich Orbital Space Station Observation Deck (solar wings, control consoles, railings, airlock, clouds on Earth!)
        mat_earth = make_pbr_mat("Mat_Earth", "#0284C7", roughness=0.35, emission="#0369A1", emission_strength=0.55)
        mat_atmo = make_pbr_mat("Mat_Atmo", "#38BDF8", emission="#38BDF8", emission_strength=2.2, alpha=0.22)
        mat_cloud = make_pbr_mat("Mat_ECloud", "#F8FAFC", roughness=0.8, emission="#E0F2FE", emission_strength=0.4)
        mat_star = make_pbr_mat("Mat_Star", "#FFFFFF", emission="#FFFFFF", emission_strength=16.0)
        mat_deck = make_pbr_mat("Mat_SpDeck", "#334155", metallic=0.78, roughness=0.28)
        mat_rail = make_pbr_mat("Mat_SpRail", "#94A3B8", metallic=0.85, roughness=0.2)
        mat_cyan = make_pbr_mat("Mat_SpCyan", "#38BDF8", emission="#38BDF8", emission_strength=5.0)
        mat_solar = make_pbr_mat("Mat_SpSolar", "#1D4ED8", metallic=0.85, roughness=0.18, emission="#1E40AF", emission_strength=0.6)
        earth = add_sphere(scene, "Planet_Earth", 7.5, (0, 24.0, -2.5), mat=mat_earth, segs=36)
        add_sphere(scene, "Planet_Atmo", 7.85, (0, 24.0, -2.5), mat=mat_atmo, segs=28)
        # Stylized swirling clouds orbiting Earth!
        for c_i, (cx, cz, cr) in enumerate(((-2.2, -0.5, 2.4), (2.6, 1.2, 2.0), (-0.5, 2.4, 1.8), (1.8, -2.0, 2.2))):
            add_sphere(scene, f"ECloud_{c_i}", cr, (cx, 17.5, cz), scale=(1.5, 0.35, 0.55), mat=mat_cloud, segs=14)
        world_anims.append(("spin", earth, 6.0))
        for k in range(90):
            add_sphere(scene, f"Star_{k}", rng.uniform(0.05, 0.14), (rng.uniform(-35, 35), rng.uniform(28, 65), rng.uniform(-12, 24)), mat=mat_star, segs=6)
        # Station observation deck + safety railings + glowing cyan strip + twin telemetry consoles!
        add_box(scene, "Sp_Deck", (10, 8, 0.25), (0, 0, -0.12), (0, 0, 0), mat_deck)
        add_box(scene, "Sp_DeckGlow", (9.6, 0.12, 0.08), (0, 3.85, 0.04), (0, 0, 0), mat_cyan)
        for rx in (-3.6, -1.8, 0.0, 1.8, 3.6):
            add_cylinder(scene, f"Sp_Post_{rx}", 0.035, 1.05, (rx, 3.8, 0.52), mat=mat_rail)
        add_box(scene, "Sp_RailTop", (7.4, 0.06, 0.06), (0, 3.8, 1.02), (0, 0, 0), mat_rail)
        for side, sx in (("L", -2.3), ("R", 2.3)):
            add_box(scene, f"Sp_Cons_{side}", (1.3, 0.65, 1.05), (sx, 2.1, 0.52), (0, 0, -24 if side == "L" else 24), mat_deck, bevel=0.03)
            add_box(scene, f"Sp_Scr_{side}", (1.05, 0.06, 0.55), (sx, 2.15, 1.25), (-18, 0, -24 if side == "L" else 24), mat_cyan)
            # Massive blue solar panel array wings framing the sides!
            add_box(scene, f"Sp_SolWing_{side}", (4.2, 0.08, 1.65), (sx * 2.6, 5.2, 2.8), (15, 0, 0), mat_solar)
            add_box(scene, f"Sp_SolStrut_{side}", (4.4, 0.12, 0.12), (sx * 2.6, 5.2, 2.8), (0, 0, 0), mat_rail)
        # Overhead station truss arch + floating space-kit spacecraft & satellite!
        add_box(scene, "Sp_ArchTop", (8.6, 0.25, 0.25), (0, 3.5, 4.1), (0, 0, 0), mat_rail)
        ship = lib.spawn(scene, "space-kit/craft_speederA.glb", "Sp_Ship", location=(2.2, 6.2, 2.5), rotation_deg=(8, -12, -35), target_height=1.8)
        sat = lib.spawn(scene, "space-kit/satelliteDish_large.glb", "Sp_Sat", location=(-2.6, 6.5, 2.9), rotation_deg=(12, 18, 25), target_height=1.5)
        if ship:
            world_anims.append(("bob", ship, 2.5))
        if sat:
            world_anims.append(("bob", sat, 2.9))
        _add_area_light(scene, "SpSun", (8, -6, 6), (55, 0, 50), 1200.0, (1.0, 0.98, 0.94), 3.0)
        _add_area_light(scene, "SpRim", (-6, 10, 4), (-45, 0, -40), 750.0, (0.20, 0.72, 1.0), 4.0)

    elif env_type == "factory_industrial":
        # Rich Industrial Complex (conveyor belt, crates, oil barrels, bollards, overhead pipes, warning beacons, silos!)
        add_box(scene, "Ind_Ground", (120, 120, 0.1), (0, 15, -0.05), (0, 0, 0), make_asphalt_mat(wet=True))
        ind_models = [
            "city-kit-industrial/building-a.glb",
            "city-kit-industrial/building-b.glb",
            "city-kit-industrial/building-c.glb",
            "city-kit-industrial/building-d.glb",
            "city-kit-industrial/chimney-large.glb",
            "city-kit-industrial/detail-tank.glb",
        ]
        for i, (ix, iy) in enumerate(((-9, 10), (9, 10), (-11, 24), (11, 24), (-7, 36), (7, 36), (0, 42))):
            lib.spawn(scene, ind_models[i % len(ind_models)], f"Ind_{i}", location=(ix, iy, 0), rotation_deg=(0, 0, (i % 4) * 90), target_height=rng.uniform(7.5, 14.0))
        # Foreground factory props: overhead pipe gantry, wooden cargo crates, oil barrels, yellow safety bollards & beacons!
        mat_steel = make_pbr_mat("Mat_IndSt", "#475569", metallic=0.75, roughness=0.35)
        mat_yel = make_pbr_mat("Mat_IndYel", "#FACC15", roughness=0.35)
        mat_crate = make_wood_mat(dark=False)
        mat_bar = make_pbr_mat("Mat_IndBar", "#1D4ED8", metallic=0.5, roughness=0.35)
        mat_warn = make_pbr_mat("Mat_IndWarn", "#F97316", emission="#F97316", emission_strength=9.0)
        add_cylinder(scene, "Ind_PipeBr", 0.28, 16.0, (0, 8.5, 4.8), (0, 90, 0), mat_steel)
        add_cylinder(scene, "Ind_PipeP1", 0.22, 5.0, (-6.2, 8.5, 2.5), mat=mat_steel)
        add_cylinder(scene, "Ind_PipeP2", 0.22, 5.0, (6.2, 8.5, 2.5), mat=mat_steel)
        add_sphere(scene, "Ind_BeaconL", 0.16, (-6.2, 8.5, 5.1), mat=mat_warn, segs=10)
        add_sphere(scene, "Ind_BeaconR", 0.16, (6.2, 8.5, 5.1), mat=mat_warn, segs=10)
        for cx, cy, cz in ((-2.6, 3.2, 0.55), (-2.6, 3.2, 1.62), (-1.5, 3.6, 0.55), (2.8, 3.5, 0.55)):
            add_box(scene, f"Ind_Crate_{cx}_{cz}", (1.05, 1.05, 1.05), (cx, cy, cz), (0, 0, rng.uniform(-14, 14)), mat_crate, bevel=0.03)
        for bx, by in ((2.1, 2.1), (2.75, 2.4), (2.3, 1.4)):
            add_cylinder(scene, f"Ind_Barrel_{bx}_{by}", 0.28, 0.92, (bx, by, 0.46), mat=mat_bar)
        for sx in (-3.6, -1.8, 1.8, 3.6):
            add_cylinder(scene, f"Ind_Bol_{sx}", 0.08, 0.95, (sx, 0.4, 0.475), mat=mat_yel)
        _add_area_light(scene, "IndKey", (5, -6, 9), (48, 0, 35), 1400.0, (1.0, 0.78, 0.48), 4.0)
        _add_area_light(scene, "IndBlue", (-6, 12, 8), (48, 0, -45), 900.0, (0.25, 0.65, 1.0), 4.0)

    elif env_type == "airport_runway":
        add_box(scene, "Air_Tarmac", (48, 200, 0.1), (0, 40, -0.05), (0, 0, 0), make_asphalt_mat(bright_day=True))
        mat_w = make_pbr_mat("Mat_AirW", "#F8FAFC", roughness=0.4)
        mat_yel = make_pbr_mat("Mat_AirY", "#FACC15", roughness=0.4)
        mat_amber = make_pbr_mat("Mat_AirAmb", "#F59E0B", emission="#F59E0B", emission_strength=8.0)
        for y in range(-10, 110, 10):
            add_box(scene, f"AirDash_{y}", (0.6, 5.0, 0.02), (0, y, 0.01), (0, 0, 0), mat_w)
            add_sphere(scene, f"AirLitL_{y}", 0.14, (-8.5, y, 0.16), mat=mat_amber, segs=8)
            add_sphere(scene, f"AirLitR_{y}", 0.14, (8.5, y, 0.16), mat=mat_amber, segs=8)
        # Glass-front Airport Terminal + Air Traffic Control Tower + Baggage Carts + Windsock!
        mat_term = make_pbr_mat("Mat_TermW", "#E2E8F0", roughness=0.45)
        mat_tglass = make_pbr_mat("Mat_TermG", "#38BDF8", metallic=0.2, roughness=0.1, emission="#0284C7", emission_strength=0.35)
        add_box(scene, "Air_Term", (12.0, 28.0, 7.2), (-16.5, 22.0, 3.6), (0, 0, 0), mat_term)
        add_box(scene, "Air_TermGlass", (0.25, 24.0, 4.6), (-10.4, 22.0, 3.8), (0, 0, 0), mat_tglass)
        add_text_3d(scene, "Air_TermTxt", "TERMINAL 1", (-10.2, 22.0, 6.6), (90, 0, 90), size=1.1, extrude=0.05, mat=make_pbr_mat("Mat_ATxt", "#1E3A8A"))
        # Air Traffic Control Tower on right side
        add_cylinder(scene, "Air_TowerStem", 1.8, 16.0, (14.5, 30.0, 8.0), mat=mat_term, verts=16)
        add_cylinder(scene, "Air_TowerCab", 3.4, 3.2, (14.5, 30.0, 17.0), mat=mat_tglass, verts=16)
        add_cylinder(scene, "Air_TowerRoof", 3.8, 0.8, (14.5, 30.0, 19.0), mat=mat_term, verts=16)
        add_sphere(scene, "Air_Beacon", 0.35, (14.5, 30.0, 20.2), mat=make_pbr_mat("Mat_ABcn", "#EF4444", emission="#EF4444", emission_strength=12.0), segs=10)
        # Yellow baggage cart + windsock in foreground!
        add_box(scene, "Air_Cart", (1.6, 2.8, 0.85), (-4.2, 6.5, 0.55), (0, 0, 18), mat_yel, bevel=0.04)
        add_box(scene, "Air_Lug1", (0.65, 0.45, 0.52), (-4.1, 6.4, 1.24), (0, 0, 25), make_pbr_mat("Mat_Lug1", "#DC2626"))
        add_box(scene, "Air_Lug2", (0.62, 0.42, 0.48), (-4.4, 7.1, 1.22), (0, 0, -10), make_pbr_mat("Mat_Lug2", "#1D4ED8"))
        add_cylinder(scene, "Air_WSPole", 0.06, 4.2, (6.2, 8.0, 2.1), mat=mat_w)
        add_cylinder(scene, "Air_WSock", 0.26, 1.35, (6.8, 8.0, 3.9), (0, 78, 0), make_pbr_mat("Mat_WS", "#F97316"))
        # Stylized Airliner on tarmac!
        plane = bpy.data.objects.new("Airliner", None)
        plane.location = Vector((2.5, 22.0, 2.2))
        plane.rotation_euler = (0, 0, math.radians(-22))
        scene.collection.objects.link(plane)
        mat_pl = make_pbr_mat("Mat_Plane", "#F8FAFC", metallic=0.25, roughness=0.18, coat=0.9)
        mat_tail = make_pbr_mat("Mat_Tail", "#2563EB", roughness=0.25)
        add_cylinder(scene, "Pl_Body", 1.35, 14.0, (0, 0, 0), (90, 0, 0), mat_pl, plane, verts=24)
        add_box(scene, "Pl_Wings", (15.0, 2.4, 0.25), (0, -0.5, -0.2), (0, 0, 0), mat_pl, plane)
        add_box(scene, "Pl_Tail", (0.25, 2.2, 3.2), (0, -6.2, 1.6), (18, 0, 0), mat_tail, plane)

    return world_anims


def _add_area_light(scene, name, loc, rot_deg, energy, color, size):
    ld = bpy.data.lights.new(name, type="AREA")
    ld.energy = energy
    ld.color = color
    ld.size = size
    lo = bpy.data.objects.new(name, ld)
    lo.location = loc
    lo.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    scene.collection.objects.link(lo)
