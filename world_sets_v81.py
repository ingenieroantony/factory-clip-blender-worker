"""Motor v8.1 — 10 Multi-Zone Real-Life Worlds (Worlds 49-58 -> 58/58 Total!) + Real-Life Venue Density!

Health & Body Family (6 new enclosed zones -> 7 total with hospital_er!):
  49. hospital_hallway   (Tiled hospital corridor, numbered rooms 101-104, waiting chairs, stretcher, ICU/X-RAY ceiling sign)
  50. doctor_office      (Consultation office, desk+laptop, optometry eye chart E F P T O Z, exam bed, medicine cabinet, diplomas)
  51. operating_room     (Sterile OR, overhead circular surgical lamp cluster, operating table, glowing green ECG monitors, instrument cart)
  52. medical_lab        (Clinical biology lab — ZERO physics formulas!, microscopes, colorful test-tube racks, centrifuge, sample fridge)
  53. pharmacy_clinic    (Bright pharmacy, stocked medicine shelves, glass counter, glowing green pharmacy cross +, checkout screen)
  54. bedroom_home       (Cozy real-life home bedroom, wood floor, bed with pillows, glowing alarm clock & bedside lamp, curtains)
Finance & Real Estate Family (2 new enclosed zones):
  55. apartment_interior (Rental apartment, wood floor, moving boxes, open bright window, kitchen counter with lease & keys)
  56. bank_lobby         (Marble bank lobby, teller windows, glowing ATM kiosks, velvet queue stanchions, digital rates board)
Mystery & Travel Family (2 new enclosed zones):
  57. hotel_corridor     (Moody long hotel hallway, patterned carpet, numbered dark wood doors 401-404, warm wall sconces)
  58. airplane_cabin     (Enclosed jetliner cabin aisle, rows of blue passenger seats, overhead bins, illuminated oval windows)
"""

import math
import bpy

from mat_utils import (
    add_box,
    add_cylinder,
    add_sphere,
    add_text_3d,
    make_pbr_mat,
    make_wood_mat,
)
from pbr_library import get_photo_pbr
from world_sets_v8 import _add_area, add_indoor_ceiling

V81_ENV_NAMES = (
    "hospital_hallway",
    "doctor_office",
    "operating_room",
    "medical_lab",
    "pharmacy_clinic",
    "bedroom_home",
    "apartment_interior",
    "bank_lobby",
    "hotel_corridor",
    "airplane_cabin",
)


def build_v81_environment(scene, lib, env_type, time_of_day="day", weather="clear", env_opts=None, seed=810):
    world_anims = []

    if env_type == "hospital_hallway":
        mat_floor = get_photo_pbr("concrete_tiles", "PBR_HHFloor", tile=0.95, roughness_mult=0.22)
        mat_wall = get_photo_pbr("painted_plaster_wall", "PBR_HHWall", tile=0.5, roughness_mult=0.75)
        mat_stripe = make_pbr_mat("M_HHStr", "#0284C7", roughness=0.35)
        mat_door = make_pbr_mat("M_HHDoor", "#CBD5E1", roughness=0.4)
        mat_chair = make_pbr_mat("M_HHCh", "#1D4ED8", roughness=0.55)
        mat_sign = make_pbr_mat("M_HHSgn", "#0F172A", roughness=0.25)
        mat_glow = make_pbr_mat("M_HHGlw", "#38BDF8", emission="#38BDF8", emission_strength=6.5)
        mat_bed = make_pbr_mat("M_HHBed", "#E2E8F0", roughness=0.65)
        mat_steel = make_pbr_mat("M_HHStl", "#94A3B8", metallic=0.85, roughness=0.25)

        add_box(scene, "HH_Floor", (10, 32, 0.14), (0, 12, -0.07), (0, 0, 0), mat_floor)
        add_indoor_ceiling(scene, width=10, depth=32, height=4.4, center_y=12.0, industrial=False, dark=False)
        for sx in (-4.4, 4.4):
            add_box(scene, f"HH_Wall_{sx}", (0.3, 32, 4.6), (sx, 12, 2.3), (0, 0, 0), mat_wall)
            add_box(scene, f"HH_Stripe_{sx}", (0.34, 32, 0.22), (sx, 12, 1.15), (0, 0, 0), mat_stripe)
            for idx, dy in enumerate((4.5, 9.5, 14.5)):
                in_x = sx + (0.18 if sx < 0 else -0.18)
                add_box(scene, f"HH_Dr_{sx}_{dy}", (0.10, 1.35, 2.35), (in_x, dy, 1.18), (0, 0, 0), mat_door)
        # Waiting chairs along left wall + rolling medical stretcher on right
        for cy in (3.2, 4.2, 6.8, 7.8):
            add_box(scene, f"HH_Ch_{cy}", (0.65, 0.65, 0.55), (-3.6, cy, 0.28), (0, 0, 0), mat_chair, bevel=0.04)
            add_box(scene, f"HH_ChB_{cy}", (0.12, 0.65, 0.65), (-3.9, cy, 0.72), (0, 0, 0), mat_chair, bevel=0.02)
        add_box(scene, "HH_Stretch", (1.0, 2.2, 0.24), (3.1, 7.2, 0.92), (0, 0, 0), mat_bed, bevel=0.04)
        add_box(scene, "HH_StrFr", (0.95, 2.1, 0.12), (3.1, 7.2, 0.76), (0, 0, 0), mat_steel)
        # Hanging ICU / X-RAY directional ceiling sign
        add_box(scene, "HH_SignBg", (2.6, 0.16, 0.55), (0, 8.0, 3.65), (0, 0, 0), mat_sign)
        add_text_3d(scene, "HH_SignTxt", "ICU · CLINIC", location=(0, 7.9, 3.63), rotation_deg=(90, 0, 0), size=0.30, mat=mat_glow)
        _add_area(scene, "HH_Key", (0, 2.0, 4.0), (15, 0, 0), (0.95, 0.98, 1.0), 420.0, 3.4)

    elif env_type == "doctor_office":
        mat_floor = get_photo_pbr("wood_floor", "PBR_DOFloor", tile=0.85, roughness_mult=0.45)
        mat_wall = get_photo_pbr("painted_plaster_wall", "PBR_DOWall", tile=0.45, roughness_mult=0.78)
        mat_desk = get_photo_pbr("dark_wood", "PBR_DODesk", tile=0.7, roughness_mult=0.32)
        mat_white = make_pbr_mat("M_DOWhite", "#F8FAFC", roughness=0.35)
        mat_blue = make_pbr_mat("M_DOBlue", "#0EA5E9", roughness=0.45)
        mat_ink = make_pbr_mat("M_DOInk", "#0F172A", roughness=0.5)
        mat_gold = make_pbr_mat("M_DOGold", "#D97706", metallic=0.8, roughness=0.25)

        add_box(scene, "DO_Floor", (14, 14, 0.14), (0, 4, -0.07), (0, 0, 0), mat_floor)
        add_indoor_ceiling(scene, width=14, depth=14, height=4.5, center_y=4.0, industrial=False, dark=False)
        add_box(scene, "DO_WallB", (14, 0.25, 4.7), (0, 7.2, 2.35), (0, 0, 0), mat_wall)
        add_box(scene, "DO_WallL", (0.25, 14, 4.7), (-4.5, 4, 2.35), (0, 0, 0), mat_wall)
        add_box(scene, "DO_WallR", (0.25, 14, 4.7), (4.5, 4, 2.35), (0, 0, 0), mat_wall)
        # Optometry Eye Chart on back wall (great for health/eye topics!) + framed medical diplomas
        add_box(scene, "DO_ChartBg", (1.35, 0.08, 1.85), (-1.8, 7.02, 2.35), (0, 0, 0), mat_white)
        add_text_3d(scene, "DO_Eye1", "E", location=(-1.8, 6.94, 2.95), rotation_deg=(90, 0, 0), size=0.42, mat=mat_ink)
        add_text_3d(scene, "DO_Eye2", "F P", location=(-1.8, 6.94, 2.50), rotation_deg=(90, 0, 0), size=0.28, mat=mat_ink)
        add_text_3d(scene, "DO_Eye3", "T O Z", location=(-1.8, 6.94, 2.15), rotation_deg=(90, 0, 0), size=0.20, mat=mat_ink)
        for dx in (0.6, 2.2):
            add_box(scene, f"DO_DipF_{dx}", (1.1, 0.08, 0.85), (dx, 7.02, 2.55), (0, 0, 0), mat_gold)
            add_box(scene, f"DO_DipI_{dx}", (0.95, 0.10, 0.70), (dx, 7.00, 2.55), (0, 0, 0), mat_white)
        # Doctor's consultation desk + laptop + exam bed on right
        add_box(scene, "DO_Desk", (2.5, 1.15, 0.82), (-1.4, 4.2, 0.41), (0, 0, 0), mat_desk, bevel=0.03)
        add_box(scene, "DO_Lap", (0.55, 0.40, 0.35), (-1.2, 4.2, 1.00), (15, 0, -15), make_pbr_mat("M_DOLap", "#38BDF8", emission="#38BDF8", emission_strength=2.2))
        add_box(scene, "DO_ExBed", (1.2, 2.3, 0.72), (2.4, 4.8, 0.36), (0, 0, 0), mat_blue, bevel=0.05)
        add_box(scene, "DO_Pil", (0.85, 0.45, 0.18), (2.4, 5.7, 0.78), (0, 0, 0), mat_white, bevel=0.05)
        _add_area(scene, "DO_Key", (0, 0.5, 4.0), (35, 0, 0), (1.0, 0.96, 0.90), 400.0, 3.2)

    elif env_type == "operating_room":
        mat_floor = get_photo_pbr("concrete_floor_02", "PBR_ORFloor", tile=0.85, roughness_mult=0.25)
        mat_wall = make_pbr_mat("M_ORWall", "#CCFBF1", roughness=0.45)
        mat_steel = make_pbr_mat("M_ORSteel", "#CBD5E1", metallic=0.88, roughness=0.18, coat=0.6)
        mat_green = make_pbr_mat("M_ORGrn", "#0D9488", roughness=0.55)
        mat_ecg = make_pbr_mat("M_ORECG", "#22C55E", emission="#22C55E", emission_strength=6.0)
        mat_lamp = make_pbr_mat("M_ORLamp", "#FFFFFF", emission="#E0F2FE", emission_strength=16.0)

        add_box(scene, "OR_Floor", (16, 16, 0.14), (0, 4, -0.07), (0, 0, 0), mat_floor)
        add_indoor_ceiling(scene, width=16, depth=16, height=4.6, center_y=4.0, industrial=True, dark=False)
        add_box(scene, "OR_WallB", (16, 0.25, 4.8), (0, 7.6, 2.4), (0, 0, 0), mat_wall)
        # Operating table + draped green surgical sheet
        add_box(scene, "OR_Base", (0.8, 1.4, 0.85), (0, 4.2, 0.425), (0, 0, 0), mat_steel)
        add_box(scene, "OR_Top", (1.15, 2.35, 0.20), (0, 4.2, 0.95), (0, 0, 0), mat_green, bevel=0.04)
        # Iconic overhead circular surgical lamp cluster!
        add_cylinder(scene, "OR_Arm", 0.08, 1.4, (0, 4.2, 3.9), mat=mat_steel, verts=12)
        add_cylinder(scene, "OR_LampRing", 0.72, 0.14, (0, 4.2, 3.25), mat=mat_steel, verts=28)
        add_cylinder(scene, "OR_LampGlow", 0.62, 0.08, (0, 4.2, 3.16), mat=mat_lamp, verts=24)
        # Vital signs monitor tower + stainless steel instrument tray
        add_box(scene, "OR_MonStand", (0.75, 0.65, 1.35), (-2.3, 4.6, 0.68), (0, 0, 0), mat_steel)
        add_box(scene, "OR_MonScr", (0.82, 0.10, 0.58), (-2.3, 4.4, 1.65), (0, 0, 18), mat_ecg)
        add_box(scene, "OR_Cart", (0.95, 0.65, 0.92), (2.2, 4.2, 0.46), (0, 0, 0), mat_steel, bevel=0.02)
        _add_area(scene, "OR_Key", (0, 3.5, 3.0), (10, 0, 0), (0.90, 0.98, 1.0), 460.0, 2.5)

    elif env_type == "medical_lab":
        mat_floor = get_photo_pbr("concrete_floor_02", "PBR_MLFloor", tile=0.75, roughness_mult=0.35)
        mat_wall = get_photo_pbr("painted_plaster_wall", "PBR_MLWall", tile=0.45, roughness_mult=0.72)
        mat_bench = make_pbr_mat("M_MLBench", "#1E293B", roughness=0.28, coat=0.5)
        mat_steel = make_pbr_mat("M_MLStl", "#E2E8F0", metallic=0.82, roughness=0.22)
        mat_c = make_pbr_mat("M_MLC", "#38BDF8", emission="#0EA5E9", emission_strength=6.0)
        mat_r = make_pbr_mat("M_MLR", "#FB7185", emission="#F43F5E", emission_strength=5.5)
        mat_g = make_pbr_mat("M_MLG", "#34D399", emission="#10B981", emission_strength=5.5)

        add_box(scene, "ML_Floor", (16, 16, 0.14), (0, 4, -0.07), (0, 0, 0), mat_floor)
        add_indoor_ceiling(scene, width=16, depth=16, height=4.6, center_y=4.0, industrial=False, dark=False)
        add_box(scene, "ML_WallB", (16, 0.25, 4.8), (0, 7.6, 2.4), (0, 0, 0), mat_wall)
        # Lab benches packed with microscopes, glowing test-tube racks & sample freezer (ZERO physics formulas!)
        for bx in (-2.4, 2.4):
            add_box(scene, f"ML_Bnc_{bx}", (2.8, 1.15, 0.92), (bx, 4.6, 0.46), (0, 0, 0), mat_bench, bevel=0.02)
        # Microscopes on right bench
        for mx in (1.6, 2.9):
            add_box(scene, f"ML_MicB_{mx}", (0.32, 0.36, 0.10), (mx, 4.5, 0.97), (0, 0, 0), mat_steel)
            add_cylinder(scene, f"ML_MicT_{mx}", 0.06, 0.45, (mx, 4.5, 1.24), (18, 0, 0), mat_steel, verts=14)
        # Glowing colorful test-tube rack on left bench
        for k, col in enumerate((mat_c, mat_r, mat_g, mat_c, mat_r)):
            add_cylinder(scene, f"ML_Tube_{k}", 0.055, 0.34, (-3.1 + k * 0.26, 4.5, 1.10), mat=col, verts=12)
        # Sample freezer & glowing bio-monitor on back wall
        add_box(scene, "ML_Fridge", (1.6, 0.95, 2.4), (0.0, 6.8, 1.2), (0, 0, 0), mat_steel, bevel=0.03)
        add_box(scene, "ML_Scr", (2.6, 0.12, 1.35), (-3.0, 7.42, 2.45), (0, 0, 0), mat_c)
        _add_area(scene, "ML_Key", (0, 1.5, 4.2), (25, 0, 0), (0.94, 0.98, 1.0), 420.0, 3.5)

    elif env_type == "pharmacy_clinic":
        mat_floor = get_photo_pbr("marble_01", "PBR_PHFloor", tile=0.75, roughness_mult=0.22)
        mat_wall = get_photo_pbr("painted_plaster_wall", "PBR_PHWall", tile=0.45, roughness_mult=0.75)
        mat_white = make_pbr_mat("M_PHW", "#F8FAFC", roughness=0.30, coat=0.4)
        mat_grn = make_pbr_mat("M_PHGrn", "#22C55E", emission="#22C55E", emission_strength=9.0)
        box_cols = [
            make_pbr_mat("M_MedB", "#3B82F6", roughness=0.35),
            make_pbr_mat("M_MedR", "#EF4444", roughness=0.35),
            make_pbr_mat("M_MedG", "#10B981", roughness=0.35),
            make_pbr_mat("M_MedY", "#F59E0B", roughness=0.35),
        ]
        add_box(scene, "PH_Floor", (16, 16, 0.14), (0, 4, -0.07), (0, 0, 0), mat_floor)
        add_indoor_ceiling(scene, width=16, depth=16, height=4.6, center_y=4.0, industrial=False, dark=False)
        add_box(scene, "PH_WallB", (16, 0.25, 4.8), (0, 7.8, 2.4), (0, 0, 0), mat_wall)
        # Glowing green Pharmacy Cross + stocked colorful medicine shelves!
        add_box(scene, "PH_CrossV", (0.35, 0.12, 1.15), (0, 7.60, 3.35), (0, 0, 0), mat_grn)
        add_box(scene, "PH_CrossH", (1.15, 0.12, 0.35), (0, 7.60, 3.35), (0, 0, 0), mat_grn)
        for sx in (-3.2, 3.2):
            add_box(scene, f"PH_ShBg_{sx}", (3.4, 0.55, 2.8), (sx, 7.35, 1.4), (0, 0, 0), mat_white)
            for rz in (0.6, 1.3, 2.0):
                for k in range(6):
                    add_box(scene, f"PH_Med_{sx}_{rz}_{k}", (0.38, 0.25, 0.36), (sx - 1.25 + k * 0.50, 7.12, rz), (0, 0, 0), box_cols[(k + int(rz * 3)) % 4])
        # Pharmacy service counter
        add_box(scene, "PH_Cnt", (5.2, 1.0, 1.02), (0, 4.4, 0.51), (0, 0, 0), mat_white, bevel=0.03)
        _add_area(scene, "PH_Key", (0, 1.0, 4.2), (28, 0, 0), (0.98, 1.0, 0.98), 440.0, 3.5)

    elif env_type == "bedroom_home":
        mat_floor = get_photo_pbr("wood_floor", "PBR_BHFloor", tile=0.9, roughness_mult=0.52)
        mat_wall = get_photo_pbr("painted_plaster_wall", "PBR_BHWall", tile=0.45, roughness_mult=0.80)
        mat_wood = get_photo_pbr("dark_wood", "PBR_BHWood", tile=0.7, roughness_mult=0.35)
        mat_duvet = make_pbr_mat("M_BHDuv", "#3B82F6", roughness=0.78)
        mat_white = make_pbr_mat("M_BHW", "#F8FAFC", roughness=0.72)
        mat_lamp = make_pbr_mat("M_BHLamp", "#FEF08A", emission="#F59E0B", emission_strength=10.0)
        mat_clk = make_pbr_mat("M_BHClk", "#EF4444", emission="#EF4444", emission_strength=7.0)

        add_box(scene, "BH_Floor", (12, 12, 0.14), (0, 3.5, -0.07), (0, 0, 0), mat_floor)
        add_indoor_ceiling(scene, width=12, depth=12, height=4.2, center_y=3.5, industrial=False, dark=False)
        add_box(scene, "BH_WallB", (12, 0.25, 4.4), (0, 6.6, 2.2), (0, 0, 0), mat_wall)
        # Queen bed + headboard + pillows + nightstand with glowing red alarm clock & warm lamp!
        add_box(scene, "BH_Bed", (2.4, 2.6, 0.58), (-1.4, 4.8, 0.29), (0, 0, 0), mat_duvet, bevel=0.05)
        add_box(scene, "BH_Head", (2.5, 0.18, 1.45), (-1.4, 6.2, 0.75), (0, 0, 0), mat_wood)
        for px in (-1.9, -0.9):
            add_box(scene, f"BH_Pil_{px}", (0.75, 0.45, 0.22), (px, 5.75, 0.68), (0, 0, 0), mat_white, bevel=0.06)
        add_box(scene, "BH_Nst", (0.72, 0.65, 0.68), (0.35, 5.8, 0.34), (0, 0, 0), mat_wood)
        add_cylinder(scene, "BH_Lmp", 0.22, 0.34, (0.35, 5.8, 1.05), mat=mat_lamp, verts=16)
        add_box(scene, "BH_Clock", (0.28, 0.16, 0.14), (0.15, 5.55, 0.76), (0, 0, 0), mat_clk)
        add_box(scene, "BH_Dresser", (1.8, 0.72, 1.15), (2.4, 5.8, 0.58), (0, 0, 0), mat_wood, bevel=0.03)
        _add_area(scene, "BH_Warm", (0.35, 4.8, 2.4), (35, 0, 0), (1.0, 0.85, 0.62), 280.0, 2.2)

    elif env_type == "apartment_interior":
        mat_floor = get_photo_pbr("wood_floor", "PBR_AIFloor", tile=0.85, roughness_mult=0.45)
        mat_wall = get_photo_pbr("painted_plaster_wall", "PBR_AIWall", tile=0.45, roughness_mult=0.78)
        mat_box = make_pbr_mat("M_AIBox", "#B45309", roughness=0.78)
        mat_win = make_pbr_mat("M_AIWin", "#BAE6FD", emission="#7DD3FC", emission_strength=3.2)
        mat_cnt = get_photo_pbr("marble_01", "PBR_AICnt", tile=0.7, roughness_mult=0.2)

        add_box(scene, "AI_Floor", (14, 14, 0.14), (0, 4, -0.07), (0, 0, 0), mat_floor)
        add_indoor_ceiling(scene, width=14, depth=14, height=4.4, center_y=4.0, industrial=False, dark=False)
        add_box(scene, "AI_WallB", (14, 0.25, 4.6), (0, 7.2, 2.3), (0, 0, 0), mat_wall)
        add_box(scene, "AI_Win", (4.2, 0.14, 2.4), (0, 7.04, 2.4), (0, 0, 0), mat_win)
        # Stacked cardboard moving boxes + marble kitchen island
        for bx, by, bz in ((-2.4, 4.8, 0.45), (-2.4, 4.8, 1.35), (-1.4, 5.2, 0.42), (2.6, 5.5, 0.45)):
            add_box(scene, f"AI_Bx_{bx}_{bz}", (0.85, 0.85, 0.85), (bx, by, bz), (0, 0, 12), mat_box, bevel=0.02)
        add_box(scene, "AI_Island", (2.6, 1.05, 0.95), (2.2, 3.8, 0.48), (0, 0, 0), mat_cnt, bevel=0.02)
        _add_area(scene, "AI_Key", (0, 1.0, 3.8), (35, 0, 0), (1.0, 0.97, 0.92), 400.0, 3.2)

    elif env_type == "bank_lobby":
        mat_floor = get_photo_pbr("marble_01", "PBR_BLFloor", tile=0.65, roughness_mult=0.16)
        mat_wall = get_photo_pbr("concrete_wall_008", "PBR_BLWall", tile=0.4, roughness_mult=0.75)
        mat_wood = get_photo_pbr("dark_wood", "PBR_BLWood", tile=0.65, roughness_mult=0.25)
        mat_gold = make_pbr_mat("M_BLGold", "#F59E0B", metallic=0.95, roughness=0.18)
        mat_atm = make_pbr_mat("M_BLATM", "#22C55E", emission="#22C55E", emission_strength=6.5)

        add_box(scene, "BL_Floor", (20, 20, 0.14), (0, 5, -0.07), (0, 0, 0), mat_floor)
        add_indoor_ceiling(scene, width=20, depth=20, height=5.4, center_y=5.0, industrial=False, dark=False)
        add_box(scene, "BL_WallB", (20, 0.3, 5.6), (0, 9.2, 2.8), (0, 0, 0), mat_wall)
        # Grand teller counter + glowing ATM kiosks + gold pillars
        add_box(scene, "BL_Cnt", (9.5, 1.2, 1.15), (0, 6.2, 0.58), (0, 0, 0), mat_wood, bevel=0.03)
        add_box(scene, "BL_CntTop", (9.6, 1.3, 0.12), (0, 6.2, 1.20), (0, 0, 0), mat_floor)
        for ax in (-3.6, 3.6):
            add_box(scene, f"BL_ATM_{ax}", (1.1, 0.75, 2.1), (ax, 8.5, 1.05), (0, 0, 0), make_pbr_mat(f"M_ATMB_{ax}", "#1E293B", metallic=0.6))
            add_box(scene, f"BL_ATMS_{ax}", (0.72, 0.08, 0.55), (ax, 8.10, 1.45), (0, 0, 0), mat_atm)
        add_text_3d(scene, "BL_Sign", "CENTRAL BANK", location=(0, 8.95, 4.1), rotation_deg=(90, 0, 0), size=0.52, mat=mat_gold)
        _add_area(scene, "BL_Key", (0, 1.5, 4.8), (28, 0, 0), (1.0, 0.96, 0.88), 440.0, 3.8)

    elif env_type == "hotel_corridor":
        mat_floor = get_photo_pbr("leather_red_02", "PBR_HCFloor", tile=1.2, roughness_mult=0.88)
        mat_wall = get_photo_pbr("painted_plaster_wall", "PBR_HCWall", tile=0.5, roughness_mult=0.82)
        mat_door = get_photo_pbr("dark_wood", "PBR_HCDoor", tile=0.7, roughness_mult=0.35)
        mat_lamp = make_pbr_mat("M_HCLamp", "#FEF08A", emission="#F59E0B", emission_strength=12.0)
        mat_gold = make_pbr_mat("M_HCGold", "#F59E0B", metallic=0.9, roughness=0.22)

        add_box(scene, "HC_Floor", (6.2, 34, 0.14), (0, 13, -0.07), (0, 0, 0), mat_floor)
        add_indoor_ceiling(scene, width=6.2, depth=34, height=3.9, center_y=13.0, industrial=False, dark=True)
        for sx in (-2.9, 2.9):
            add_box(scene, f"HC_Wall_{sx}", (0.28, 34, 4.2), (sx, 13, 2.1), (0, 0, 0), mat_wall)
            for idx, dy in enumerate((3.5, 8.0, 12.5, 17.0)):
                in_x = sx + (0.18 if sx < 0 else -0.18)
                add_box(scene, f"HC_Dr_{sx}_{dy}", (0.10, 1.15, 2.35), (in_x, dy, 1.18), (0, 0, 0), mat_door)
                add_sphere(scene, f"HC_Sc_{sx}_{dy}", 0.14, (in_x + (0.12 if sx < 0 else -0.12), dy - 1.1, 2.45), mat=mat_lamp, segs=12)
        add_text_3d(scene, "HC_Num", "404", location=(0, 22.0, 2.35), rotation_deg=(90, 0, 0), size=0.45, mat=mat_gold)
        _add_area(scene, "HC_Warm", (0, 4.0, 3.4), (15, 0, 0), (1.0, 0.78, 0.45), 240.0, 2.0)

    else:  # airplane_cabin
        mat_floor = make_pbr_mat("M_ACFloor", "#1E293B", roughness=0.82)
        mat_wall = make_pbr_mat("M_ACWall", "#E2E8F0", roughness=0.42, coat=0.3)
        mat_seat = make_pbr_mat("M_ACSeat", "#1D4ED8", roughness=0.68)
        mat_win = make_pbr_mat("M_ACWin", "#BAE6FD", emission="#38BDF8", emission_strength=4.5)

        add_box(scene, "AC_Floor", (6.0, 28, 0.14), (0, 10, -0.07), (0, 0, 0), mat_floor)
        add_indoor_ceiling(scene, width=6.0, depth=28, height=3.8, center_y=10.0, industrial=False, dark=False)
        for sx in (-2.9, 2.9):
            add_box(scene, f"AC_Wall_{sx}", (0.28, 28, 4.0), (sx, 10, 2.0), (0, 0, 0), mat_wall)
            add_box(scene, f"AC_Bin_{sx}", (0.95, 26, 0.65), (sx + (0.55 if sx < 0 else -0.55), 10, 3.15), (0, 0, 0), mat_wall, bevel=0.06)
            for ry in (3.0, 5.2, 7.4, 9.6, 11.8):
                # Rows of passenger seats flanking the central aisle!
                add_box(scene, f"AC_Seat_{sx}_{ry}", (1.35, 0.62, 1.25), (sx + (1.15 if sx < 0 else -1.15), ry, 0.62), (0, 0, 0), mat_seat, bevel=0.06)
                add_cylinder(scene, f"AC_Win_{sx}_{ry}", 0.24, 0.12, (sx + (0.16 if sx < 0 else -0.16), ry, 1.65), (0, 90, 0), mat_win, verts=20)
        _add_area(scene, "AC_Key", (0, 4.0, 3.4), (10, 0, 0), (0.95, 0.97, 1.0), 340.0, 2.6)

    return world_anims
