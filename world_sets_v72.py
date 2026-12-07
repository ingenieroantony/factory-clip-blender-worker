"""12 Additional Richly Dressed Real-Life 3D Environments (Worlds 31-42 -> 42/42 Total! Motor v7.2):
Capital Mindset (Finance/Business):
  31. wall_street_floor   (Trading floor, curved glowing stock tickers, multi-monitor desks, marble pillars)
  32. bank_vault          (Steel circular vault door, gleaming 24K gold bullion pallets, concrete bunker)
  33. boardroom_exec      (40th-floor glass boardroom, walnut table, leather chairs, glowing 3D bar-chart wall, skyline)
  34. shipping_port       (Industrial container port, stacked colorful cargo containers, gantry crane, harbor water)
Animated 3D (Drama/Mystery/Survival):
  35. lonely_highway_night (Moonlit desert/forest highway, glowing streetlamps, vintage roadside motel neon, pines)
  36. mystery_hotel_room  (Moody cinematic hotel room, bed, glowing bedside lamp, Venetian blind window, desk & suitcase)
  37. neon_alley          (Rainy noir city alley, brick walls, glowing pink/cyan neon signs, dumpsters, fire escapes)
  38. stormy_ship_deck    (Weathered plank ship deck at night, railings, mast lanterns, life rings, dark stormy ocean)
Mundo Curioso 3D & StickLogic (Science/Physics/Engineering):
  39. physics_lab         (Science lab, glowing equation glass board, plasma tesla coil, lab benches & beakers)
  40. space_station       (Orbital station cupola interior, panoramic viewport showing glowing blue Earth & stars, consoles)
  41. robot_factory       (Automated factory floor, conveyor belt, articulated orange robotic arms, steel trusses)
  42. bridge_construction (Steel suspension bridge deck, giant red steel towers & suspension cables, cones & girders)
"""

import math
import random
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


def _add_area_light(scene, name, loc, rot_deg, color, energy, size):
    ld = bpy.data.lights.new(name, type="AREA")
    ld.color = color
    ld.energy = float(energy)
    ld.size = float(size)
    lo = bpy.data.objects.new(name, ld)
    lo.location = loc
    lo.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    scene.collection.objects.link(lo)

V72_ENV_NAMES = (
    "wall_street_floor",
    "bank_vault",
    "boardroom_exec",
    "shipping_port",
    "lonely_highway_night",
    "mystery_hotel_room",
    "neon_alley",
    "stormy_ship_deck",
    "physics_lab",
    "space_station",
    "robot_factory",
    "bridge_construction",
)


def build_v72_environment(scene, lib, env_type, time_of_day="day", weather="clear", env_opts=None, seed=720):
    rng = random.Random(seed)
    world_anims = []

    if env_type == "wall_street_floor":
        mat_floor = get_photo_pbr("wood_floor", "PBR_WSFloor", tile=0.75, roughness_mult=0.55)
        mat_wall = get_photo_pbr("concrete_wall_008", "PBR_WSWall", tile=0.35, roughness_mult=0.85)
        mat_dark = make_pbr_mat("M_WSDark", "#0F172A", metallic=0.4, roughness=0.25, coat=0.7)
        mat_gold = make_pbr_mat("M_WSGold", "#F59E0B", metallic=0.92, roughness=0.20)
        mat_green = make_pbr_mat("M_WSGreen", "#22C55E", emission="#22C55E", emission_strength=5.0)
        mat_red = make_pbr_mat("M_WSRed", "#EF4444", emission="#EF4444", emission_strength=4.5)
        mat_cyan = make_pbr_mat("M_WSCyan", "#38BDF8", emission="#38BDF8", emission_strength=4.2)

        add_box(scene, "WS_Floor", (24, 24, 0.14), (0, 5, -0.07), (0, 0, 0), mat_floor)
        add_box(scene, "WS_WallB", (24, 0.3, 8.5), (0, 10.5, 4.25), (0, 0, 0), mat_wall)
        # Giant glowing stock ticker board + illuminated chart bars
        add_box(scene, "WS_Board", (12.5, 0.2, 3.4), (0, 10.2, 4.2), (0, 0, 0), mat_dark)
        add_text_3d(scene, "WS_Ticker", "S&P +4.2%  BTC $98K  NVDA +8.1%", location=(0, 10.0, 5.1), rotation_deg=(90, 0, 0), size=0.42, mat=mat_green)
        for k in range(10):
            bh = 0.45 + ((k * 37) % 10) * 0.18
            col = mat_green if k % 3 != 1 else mat_red
            add_box(scene, f"WS_Bar_{k}", (0.45, 0.12, bh), (-4.5 + k * 1.0, 10.02, 2.75 + bh * 0.5), (0, 0, 0), col)
        # Marble & gold columns framing the trading floor
        for cx in (-4.8, 4.8):
            add_cylinder(scene, f"WS_Col_{cx}", 0.42, 8.2, (cx, 6.5, 4.1), mat=mat_wall, verts=24)
            add_cylinder(scene, f"WS_ColRing_{cx}", 0.48, 0.22, (cx, 6.5, 0.2), mat=mat_gold, verts=24)
            add_cylinder(scene, f"WS_ColTop_{cx}", 0.48, 0.22, (cx, 6.5, 7.6), mat=mat_gold, verts=24)
        # Multi-monitor trading desks in midground
        for dx in (-2.4, 2.4):
            add_box(scene, f"WS_Desk_{dx}", (2.6, 1.1, 0.85), (dx, 3.6, 0.425), (0, 0, 0), mat_dark, bevel=0.03)
            for mx in (-0.75, 0.0, 0.75):
                add_box(scene, f"WS_Mon_{dx}_{mx}", (0.62, 0.06, 0.42), (dx + mx, 3.85, 1.12), (0, 0, 0), mat_cyan if mx == 0 else mat_green)
        _add_area_light(scene, "WS_Key", (0, -2.5, 5.5), (55, 0, 0), (1.0, 0.96, 0.88), 420.0, 4.0)

    elif env_type == "bank_vault":
        mat_conc = get_photo_pbr("concrete_wall_008", "PBR_BVConc", tile=0.4, roughness_mult=0.88)
        mat_metal = get_photo_pbr("metal_plate", "PBR_BVMetal", tile=0.65, roughness_mult=0.45)
        mat_steel = make_pbr_mat("M_BVSteel", "#94A3B8", metallic=0.92, roughness=0.22, coat=0.6)
        mat_gold = make_pbr_mat("M_BVGold", "#F59E0B", metallic=0.98, roughness=0.14, coat=1.0)
        mat_wood = make_wood_mat(dark=True)

        add_box(scene, "BV_Floor", (18, 18, 0.14), (0, 4, -0.07), (0, 0, 0), mat_metal)
        add_box(scene, "BV_WallB", (18, 0.4, 7.0), (0, 8.5, 3.5), (0, 0, 0), mat_conc)
        add_box(scene, "BV_WallL", (0.4, 18, 7.0), (-5.2, 4, 3.5), (0, 0, 0), mat_conc)
        add_box(scene, "BV_WallR", (0.4, 18, 7.0), (5.2, 4, 3.5), (0, 0, 0), mat_conc)
        # Giant circular steel vault door in background
        add_cylinder(scene, "BV_DoorRing", 2.45, 0.35, (0, 8.1, 2.55), (90, 0, 0), mat_steel, verts=36)
        add_cylinder(scene, "BV_DoorCore", 1.95, 0.45, (0, 8.0, 2.55), (90, 0, 0), mat_metal, verts=32)
        add_cylinder(scene, "BV_Wheel", 0.72, 0.16, (0, 7.65, 2.55), (90, 0, 0), mat_gold, verts=24)
        for spk in range(6):
            ang = spk * 60
            add_cylinder(scene, f"BV_Spk_{spk}", 0.055, 1.4, (0, 7.62, 2.55), (0, ang, 0), mat_steel, verts=12)
        # Gleaming 24K gold bullion pallets on both sides!
        for side_x in (-2.4, 2.4):
            add_box(scene, f"BV_Pal_{side_x}", (1.8, 1.6, 0.18), (side_x, 4.2, 0.09), (0, 0, 0), mat_wood)
            for row in range(4):
                for col in range(3):
                    add_box(
                        scene, f"BV_Bar_{side_x}_{row}_{col}", (0.46, 0.24, 0.14),
                        (side_x - 0.52 + col * 0.52, 4.2, 0.25 + row * 0.155), (0, 0, 0), mat_gold, bevel=0.015,
                    )
        _add_area_light(scene, "BV_Top", (0, 2.5, 5.8), (25, 0, 0), (1.0, 0.90, 0.65), 480.0, 3.2)

    elif env_type == "boardroom_exec":
        mat_floor = get_photo_pbr("wood_floor", "PBR_BRFloor", tile=0.85, roughness_mult=0.42)
        mat_wall = get_photo_pbr("concrete_wall_008", "PBR_BRWall", tile=0.35, roughness_mult=0.85)
        mat_walnut = make_pbr_mat("M_BRWalnut", "#451A03", roughness=0.18, coat=0.9)
        mat_glass = make_pbr_mat("M_BRGlass", "#BAE6FD", roughness=0.06, alpha=0.28, coat=1.0)
        mat_screen = make_pbr_mat("M_BRScr", "#0F172A", roughness=0.2)
        mat_gold = make_pbr_mat("M_BRGold", "#FACC15", emission="#F59E0B", emission_strength=3.2)
        mat_sky = make_pbr_mat("M_BRSky", "#1E3A8A", emission="#3B82F6", emission_strength=1.4)

        add_box(scene, "BR_Floor", (18, 18, 0.12), (0, 4, -0.06), (0, 0, 0), mat_floor)
        # Panoramic glass skyscraper wall + distant illuminated towers
        add_box(scene, "BR_WinWall", (16, 0.12, 6.2), (0, 8.2, 3.1), (0, 0, 0), mat_glass)
        for k in range(8):
            th = 8.0 + (k % 3) * 4.5
            add_box(scene, f"BR_Twr_{k}", (2.4, 2.4, th), (-10.5 + k * 3.0, 18.0 + (k % 2) * 3.5, th * 0.35), (0, 0, 0), mat_sky)
        # Polished walnut executive conference table + leather chairs
        add_box(scene, "BR_Table", (3.6, 1.5, 0.10), (0, 3.6, 0.80), (0, 0, 0), mat_walnut, bevel=0.03)
        for lx in (-1.3, 1.3):
            add_cylinder(scene, f"BR_Leg_{lx}", 0.12, 0.80, (lx, 3.6, 0.40), mat=mat_walnut, verts=16)
        for cx in (-1.2, 0.0, 1.2):
            lib.spawn(scene, "furniture-kit/chairModernCushion.glb", f"BR_ChB_{cx}", location=(cx, 4.65, 0), rotation_deg=(0, 0, 180), target_height=0.95)
        # Side presentation wall with ascending golden growth chart
        add_box(scene, "BR_WallL", (0.25, 14, 6.5), (-4.5, 4, 3.25), (0, 0, 0), mat_wall)
        add_box(scene, "BR_Screen", (0.14, 3.4, 2.0), (-4.32, 4.2, 2.2), (0, 0, 0), mat_screen)
        for k in range(5):
            bh = 0.35 + k * 0.28
            add_box(scene, f"BR_Chart_{k}", (0.18, 0.38, bh), (-4.24, 3.0 + k * 0.58, 1.35 + bh * 0.5), (0, 0, 0), mat_gold)
        _add_area_light(scene, "BR_Key", (2.5, -1.5, 4.8), (52, 0, 28), (1.0, 0.94, 0.86), 380.0, 3.5)

    elif env_type == "shipping_port":
        mat_asp = get_photo_pbr("asphalt_02", "PBR_SPDock", tile=0.75, roughness_mult=0.88, normal_strength=1.3)
        mat_steel = get_photo_pbr("rusty_metal_02", "PBR_SPCrane", tile=0.5, roughness_mult=0.72)
        mat_water = make_pbr_mat("M_SPWater", "#0369A1", roughness=0.08, coat=1.0)
        c_mats = [
            make_pbr_mat("M_CntR", "#DC2626", roughness=0.42),
            make_pbr_mat("M_CntB", "#1D4ED8", roughness=0.42),
            make_pbr_mat("M_CntY", "#D97706", roughness=0.42),
            make_pbr_mat("M_CntG", "#15803D", roughness=0.42),
        ]
        add_box(scene, "SP_Dock", (40, 26, 0.24), (0, 6, -0.12), (0, 0, 0), mat_asp)
        add_box(scene, "SP_Sea", (160, 120, 0.1), (0, 78, -0.45), (0, 0, 0), mat_water)
        # Stacked shipping containers framing midground & horizon
        stacks = [(-4.8, 7.5, 0), (-4.8, 7.5, 1), (4.6, 8.2, 0), (4.6, 8.2, 1), (-1.0, 13.5, 0), (2.2, 13.5, 0), (2.2, 13.5, 1)]
        for idx, (cx, cy, cz) in enumerate(stacks):
            add_box(scene, f"SP_Cnt_{idx}", (5.6, 2.4, 2.5), (cx, cy, 1.25 + cz * 2.52), (0, 0, 0), c_mats[idx % len(c_mats)], bevel=0.05)
        # Towering gantry crane silhouette behind containers
        for px in (-6.5, 6.5):
            add_box(scene, f"SP_CrLeg_{px}", (0.7, 0.7, 13.5), (px, 16.5, 6.75), (0, 0, 0), mat_steel)
        add_box(scene, "SP_CrBoom", (22.0, 0.9, 1.1), (0, 16.5, 13.2), (0, 0, 0), mat_steel)

    elif env_type == "lonely_highway_night":
        mat_asp = get_photo_pbr("asphalt_02", "PBR_LHRoad", tile=0.75, roughness_mult=0.82, normal_strength=1.35)
        mat_soil = get_photo_pbr("red_laterite_soil_stones", "PBR_LHDirt", tile=0.5, roughness_mult=0.95)
        mat_yel = make_pbr_mat("M_LHYel", "#FACC15", roughness=0.55)
        mat_pole = make_pbr_mat("M_LHPole", "#334155", metallic=0.7, roughness=0.4)
        mat_glow = make_pbr_mat("M_LHGlow", "#FEF08A", emission="#FDE047", emission_strength=18.0)
        mat_neon = make_pbr_mat("M_LHNeon", "#F43F5E", emission="#FB7185", emission_strength=14.0)
        mat_pine = make_pbr_mat("M_LHPine", "#064E3B", roughness=0.85)

        add_box(scene, "LH_Ground", (120, 120, 0.2), (0, 35, -0.14), (0, 0, 0), mat_soil)
        add_box(scene, "LH_Road", (7.4, 120, 0.06), (0, 35, -0.02), (0, 0, 0), mat_asp)
        for dy in range(-2, 46, 4):
            add_box(scene, f"LH_Dash_{dy}", (0.18, 2.0, 0.015), (0, dy, 0.012), (0, 0, 0), mat_yel)
        # Moody flickering streetlamps along highway + vintage MOTEL neon sign!
        for ly in (6, 18, 30):
            add_cylinder(scene, f"LH_Pole_{ly}", 0.09, 5.8, (-4.1, ly, 2.9), mat=mat_pole, verts=12)
            add_box(scene, f"LH_Arm_{ly}", (1.6, 0.1, 0.1), (-3.3, ly, 5.7), (0, 0, 0), mat_pole)
            add_sphere(scene, f"LH_Bulb_{ly}", 0.18, (-2.6, ly, 5.6), mat=mat_glow, segs=12)
            _add_area_light(scene, f"LH_Lt_{ly}", (-2.6, ly, 5.3), (0, 0, 0), (1.0, 0.85, 0.55), 320.0, 1.4)
        add_box(scene, "LH_MotelSign", (2.6, 0.2, 1.0), (5.0, 11.5, 4.2), (0, 0, -18), make_pbr_mat("M_MotBg", "#1E293B"))
        add_text_3d(scene, "LH_MotelTxt", "MOTEL", location=(4.9, 11.35, 4.0), rotation_deg=(90, 0, -18), size=0.52, mat=mat_neon)
        add_cylinder(scene, "LH_SignPost", 0.12, 4.2, (5.0, 11.5, 2.1), mat=mat_pole, verts=12)
        for tx, ty in ((-7.5, 9), (-9.2, 16), (8.2, 15), (9.5, 24), (-8.0, 26)):
            add_cylinder(scene, f"LH_Tr_{tx}_{ty}", 0.22, 2.2, (tx, ty, 1.1), mat=make_wood_mat(dark=True), verts=10)
            add_sphere(scene, f"LH_Cn_{tx}_{ty}", 1.5, (tx, ty, 3.6), scale=(0.8, 0.8, 1.7), mat=mat_pine, segs=12)

    elif env_type == "mystery_hotel_room":
        mat_floor = get_photo_pbr("wood_floor", "PBR_MHFloor", tile=0.95, roughness_mult=0.58)
        mat_wall = get_photo_pbr("red_brick", "PBR_MHWall", tile=0.55, roughness_mult=0.85)
        mat_bed = make_pbr_mat("M_MHBed", "#1E3A8A", roughness=0.78)
        mat_sheet = make_pbr_mat("M_MHSheet", "#E2E8F0", roughness=0.75)
        mat_wood = make_wood_mat(dark=True)
        mat_lamp = make_pbr_mat("M_MHLamp", "#FEF08A", emission="#F59E0B", emission_strength=9.0)
        mat_win = make_pbr_mat("M_MHWin", "#0C4A6E", emission="#38BDF8", emission_strength=2.6)

        add_box(scene, "MH_Floor", (12, 12, 0.12), (0, 3, -0.06), (0, 0, 0), mat_floor)
        add_box(scene, "MH_WallB", (12, 0.25, 5.2), (0, 6.2, 2.6), (0, 0, 0), mat_wall)
        add_box(scene, "MH_WallL", (0.25, 12, 5.2), (-3.8, 3, 2.6), (0, 0, 0), mat_wall)
        add_box(scene, "MH_WallR", (0.25, 12, 5.2), (3.8, 3, 2.6), (0, 0, 0), mat_wall)
        # Bed + headboard + pillows
        add_box(scene, "MH_BedBase", (2.2, 2.6, 0.55), (-1.8, 4.4, 0.28), (0, 0, 0), mat_bed, bevel=0.04)
        add_box(scene, "MH_Head", (2.3, 0.16, 1.45), (-1.8, 5.85, 0.75), (0, 0, 0), mat_wood)
        add_box(scene, "MH_Pil1", (0.75, 0.45, 0.22), (-2.25, 5.4, 0.65), (0, 0, 0), mat_sheet, bevel=0.06)
        add_box(scene, "MH_Pil2", (0.75, 0.45, 0.22), (-1.35, 5.4, 0.65), (0, 0, 0), mat_sheet, bevel=0.06)
        # Nightstand + glowing warm bedside lamp
        add_box(scene, "MH_Nst", (0.65, 0.65, 0.68), (-0.25, 5.45, 0.34), (0, 0, 0), mat_wood)
        add_cylinder(scene, "MH_LampShade", 0.22, 0.32, (-0.25, 5.45, 1.05), mat=mat_lamp, verts=16)
        # Window with moonlight & Venetian blinds
        add_box(scene, "MH_Win", (2.2, 0.14, 2.2), (1.9, 6.04, 2.4), (0, 0, 0), mat_win)
        for sl in range(7):
            add_box(scene, f"MH_Blind_{sl}", (2.25, 0.08, 0.06), (1.9, 5.95, 1.55 + sl * 0.28), (15, 0, 0), mat_wood)
        # Vintage suitcase on floor right
        add_box(scene, "MH_Suitcase", (0.82, 0.32, 0.58), (2.1, 3.6, 0.29), (0, 0, -24), make_pbr_mat("M_Suit", "#78350F", roughness=0.45), bevel=0.03)
        _add_area_light(scene, "MH_Warm", (-0.25, 5.0, 1.35), (30, 0, 0), (1.0, 0.76, 0.42), 180.0, 1.2)
        _add_area_light(scene, "MH_Moon", (1.9, 5.4, 2.6), (65, 0, 160), (0.55, 0.78, 1.0), 220.0, 1.8)

    elif env_type == "neon_alley":
        mat_asp = get_photo_pbr("asphalt_02", "PBR_NAFloor", tile=0.75, roughness_mult=0.22, normal_strength=1.2)
        mat_brick = get_photo_pbr("red_brick", "PBR_NAWall", tile=0.55, roughness_mult=0.82, normal_strength=1.3)
        mat_pink = make_pbr_mat("M_NAPink", "#EC4899", emission="#EC4899", emission_strength=14.0)
        mat_cyan = make_pbr_mat("M_NACyan", "#06B6D4", emission="#22D3EE", emission_strength=14.0)
        mat_dump = make_pbr_mat("M_NADump", "#14532D", metallic=0.4, roughness=0.55)
        mat_iron = make_pbr_mat("M_NAIron", "#1E293B", metallic=0.75, roughness=0.45)

        add_box(scene, "NA_Floor", (12, 36, 0.14), (0, 12, -0.07), (0, 0, 0), mat_asp)
        add_box(scene, "NA_WallL", (0.5, 36, 10.0), (-3.6, 12, 5.0), (0, 0, 0), mat_brick)
        add_box(scene, "NA_WallR", (0.5, 36, 10.0), (3.6, 12, 5.0), (0, 0, 0), mat_brick)
        # Glowing cyberpunk/noir neon signs & vertical light tubes
        add_box(scene, "NA_Sign1", (0.14, 1.6, 0.72), (-3.25, 5.8, 3.2), (0, 0, 0), mat_pink)
        add_box(scene, "NA_Sign2", (0.14, 1.8, 0.80), (3.25, 8.5, 3.8), (0, 0, 0), mat_cyan)
        add_box(scene, "NA_Sign3", (2.4, 0.14, 0.75), (0.0, 16.5, 4.6), (0, 0, 0), mat_pink)
        # Metal dumpsters & fire escape landings
        add_box(scene, "NA_Dump1", (1.2, 2.0, 1.25), (-2.6, 6.2, 0.625), (0, 0, 0), mat_dump, bevel=0.03)
        for fz in (3.2, 6.0):
            add_box(scene, f"NA_Esc_{fz}", (1.1, 3.0, 0.12), (2.8, 6.0, fz), (0, 0, 0), mat_iron)
        _add_area_light(scene, "NA_LtP", (-2.6, 5.8, 3.2), (75, 0, -90), (1.0, 0.25, 0.65), 260.0, 1.6)
        _add_area_light(scene, "NA_LtC", (2.6, 8.5, 3.8), (75, 0, 90), (0.15, 0.90, 1.0), 280.0, 1.8)

    elif env_type == "stormy_ship_deck":
        mat_plank = get_photo_pbr("weathered_planks", "PBR_SSDeck", tile=0.85, roughness_mult=0.45, normal_strength=1.2)
        mat_rust = get_photo_pbr("rusty_metal_02", "PBR_SSHull", tile=0.55, roughness_mult=0.68)
        mat_sea = make_pbr_mat("M_SSSea", "#0C4A6E", roughness=0.14, coat=0.9)
        mat_ring = make_pbr_mat("M_SSRing", "#EA580C", roughness=0.35)
        mat_lamp = make_pbr_mat("M_SSLamp", "#FEF08A", emission="#F59E0B", emission_strength=16.0)

        add_box(scene, "SS_Deck", (9.5, 28.0, 0.24), (0, 8, -0.12), (0, 0, 0), mat_plank)
        add_box(scene, "SS_Ocean", (180, 180, 0.2), (0, 40, -1.6), (0, 0, 0), mat_sea)
        # Ship bulwarks / steel railings along both edges
        for sx in (-4.6, 4.6):
            add_box(scene, f"SS_RailB_{sx}", (0.24, 28, 1.05), (sx, 8, 0.52), (0, 0, 0), mat_rust)
            for py in range(0, 20, 4):
                add_cylinder(scene, f"SS_Post_{sx}_{py}", 0.06, 1.35, (sx, py, 0.68), mat=mat_rust, verts=10)
        # Ship bridge cabin + glowing mast lantern + orange life rings
        add_box(scene, "SS_Cabin", (6.2, 4.5, 3.8), (0, 14.5, 1.9), (0, 0, 0), mat_rust)
        add_cylinder(scene, "SS_Mast", 0.18, 8.5, (0, 12.0, 4.25), mat=mat_rust, verts=16)
        add_sphere(scene, "SS_Lantern", 0.24, (0, 11.7, 5.2), mat=mat_lamp, segs=14)
        for rx in (-4.42, 4.42):
            add_cylinder(scene, f"SS_Life_{rx}", 0.42, 0.12, (rx, 5.5, 0.88), (0, 90, 0), mat_ring, verts=20)
        _add_area_light(scene, "SS_Key", (0, 10.5, 5.2), (35, 0, 180), (1.0, 0.82, 0.50), 340.0, 2.0)

    elif env_type == "physics_lab":
        mat_floor = get_photo_pbr("concrete_wall_008", "PBR_PLFloor", tile=0.55, roughness_mult=0.55)
        mat_wall = make_pbr_mat("M_PLWall", "#E2E8F0", roughness=0.65)
        mat_bench = make_pbr_mat("M_PLBench", "#1E293B", roughness=0.35, coat=0.5)
        mat_cyan = make_pbr_mat("M_PLCyan", "#38BDF8", emission="#0EA5E9", emission_strength=9.0)
        mat_purp = make_pbr_mat("M_PLPurp", "#A855F7", emission="#A855F7", emission_strength=10.0)
        mat_steel = make_pbr_mat("M_PLSteel", "#CBD5E1", metallic=0.88, roughness=0.22)

        add_box(scene, "PL_Floor", (18, 18, 0.12), (0, 4, -0.06), (0, 0, 0), mat_floor)
        add_box(scene, "PL_WallB", (18, 0.25, 6.2), (0, 8.0, 3.1), (0, 0, 0), mat_wall)
        # Glowing transparent glass equation board
        add_box(scene, "PL_Board", (5.8, 0.08, 2.4), (0, 7.6, 2.5), (0, 0, 0), make_pbr_mat("M_PLGl", "#0F172A", roughness=0.12, coat=0.9))
        add_text_3d(scene, "PL_Eq", "E = mc2   F = G(m1m2)/r2", location=(0, 7.52, 2.65), rotation_deg=(90, 0, 0), size=0.36, mat=mat_cyan)
        # Lab benches + glowing plasma Tesla coil apparatus!
        for bx in (-2.6, 2.6):
            add_box(scene, f"PL_Bench_{bx}", (2.4, 1.1, 0.92), (bx, 4.4, 0.46), (0, 0, 0), mat_bench, bevel=0.02)
        add_cylinder(scene, "PL_CoilBase", 0.34, 0.95, (2.6, 4.4, 1.40), mat=mat_steel, verts=20)
        add_sphere(scene, "PL_Plasma", 0.32, (2.6, 4.4, 2.05), mat=mat_purp, segs=20)
        # Glowing beakers on left bench
        for k, col in enumerate((mat_cyan, mat_purp, make_pbr_mat("M_PLGrn", "#22C55E", emission="#22C55E", emission_strength=6.0))):
            add_cylinder(scene, f"PL_Beak_{k}", 0.12, 0.36, (-3.1 + k * 0.45, 4.3, 1.10), mat=col, verts=16)
        _add_area_light(scene, "PL_Key", (0, 1.0, 5.2), (30, 0, 0), (0.94, 0.97, 1.0), 420.0, 3.5)

    elif env_type == "space_station":
        mat_metal = get_photo_pbr("metal_plate", "PBR_SSMetal", tile=0.75, roughness_mult=0.38)
        mat_white = make_pbr_mat("M_SSWhite", "#E2E8F0", metallic=0.25, roughness=0.32, coat=0.6)
        mat_earth = make_pbr_mat("M_SSEarth", "#0284C7", emission="#38BDF8", emission_strength=3.6, roughness=0.25)
        mat_cyan = make_pbr_mat("M_SSCyan", "#22D3EE", emission="#22D3EE", emission_strength=6.0)
        mat_amber = make_pbr_mat("M_SSAmb", "#F59E0B", emission="#F59E0B", emission_strength=5.0)

        add_box(scene, "ISS_Floor", (12, 16, 0.14), (0, 4, -0.07), (0, 0, 0), mat_metal)
        add_box(scene, "ISS_WallL", (0.35, 16, 5.2), (-3.8, 4, 2.6), (0, 0, 0), mat_white)
        add_box(scene, "ISS_WallR", (0.35, 16, 5.2), (3.8, 4, 2.6), (0, 0, 0), mat_white)
        # Panoramic space cupola frame + HUGE glowing blue Earth curve outside!
        for fx in (-3.6, 0.0, 3.6):
            add_box(scene, f"ISS_FrameV_{fx}", (0.28, 0.32, 5.2), (fx, 7.6, 2.6), (0, 0, 0), mat_metal)
        add_box(scene, "ISS_FrameTop", (7.6, 0.35, 0.45), (0, 7.6, 4.8), (0, 0, 0), mat_metal)
        add_box(scene, "ISS_FrameBot", (7.6, 0.35, 0.85), (0, 7.6, 0.42), (0, 0, 0), mat_metal)
        add_sphere(scene, "ISS_Earth", 16.0, (0, 28.0, -11.5), mat=mat_earth, segs=40)
        # Glowing telemetry consoles along side walls
        for side_x in (-3.45, 3.45):
            add_box(scene, f"ISS_Con_{side_x}", (0.45, 2.6, 1.4), (side_x, 3.8, 1.6), (0, 0, 0), mat_cyan if side_x < 0 else mat_amber)
        _add_area_light(scene, "ISS_Key", (0, 2.0, 4.5), (25, 0, 0), (0.88, 0.94, 1.0), 340.0, 3.0)

    elif env_type == "robot_factory":
        mat_floor = get_photo_pbr("concrete_wall_008", "PBR_RFFloor", tile=0.45, roughness_mult=0.62)
        mat_metal = get_photo_pbr("metal_plate", "PBR_RFMetal", tile=0.65, roughness_mult=0.42)
        mat_orange = make_pbr_mat("M_RFOrg", "#F97316", metallic=0.45, roughness=0.25, coat=0.8)
        mat_yel = make_pbr_mat("M_RFYel", "#FACC15", roughness=0.45)
        mat_dark = make_pbr_mat("M_RFDark", "#1E293B", metallic=0.6, roughness=0.35)
        mat_cyan = make_pbr_mat("M_RFCyan", "#38BDF8", emission="#38BDF8", emission_strength=6.0)

        add_box(scene, "RF_Floor", (24, 24, 0.14), (0, 6, -0.07), (0, 0, 0), mat_floor)
        add_box(scene, "RF_WallB", (24, 0.3, 8.5), (0, 12.0, 4.25), (0, 0, 0), mat_metal)
        # Yellow safety lines + conveyor belt running across midground
        add_box(scene, "RF_Line1", (20, 0.22, 0.015), (0, 1.8, 0.01), (0, 0, 0), mat_yel)
        add_box(scene, "RF_Belt", (16.0, 1.35, 0.85), (0, 5.2, 0.425), (0, 0, 0), mat_dark)
        # 3 Articulated orange industrial robotic arms along conveyor!
        for rx in (-3.2, 0.0, 3.2):
            add_cylinder(scene, f"RF_Base_{rx}", 0.42, 0.65, (rx, 7.1, 0.325), mat=mat_dark, verts=20)
            add_box(scene, f"RF_Arm1_{rx}", (0.34, 0.34, 1.9), (rx, 7.1, 1.45), (22, 0, 0), mat_orange, bevel=0.04)
            add_box(scene, f"RF_Arm2_{rx}", (0.26, 0.26, 1.65), (rx, 6.2, 2.35), (-58, 0, 0), mat_orange, bevel=0.04)
            add_sphere(scene, f"RF_Joint_{rx}", 0.24, (rx, 6.7, 2.35), mat=mat_dark, segs=14)
        add_box(scene, "RF_Mon", (3.6, 0.14, 1.6), (0, 11.7, 4.2), (0, 0, 0), mat_cyan)
        _add_area_light(scene, "RF_Key", (0, 1.5, 6.8), (22, 0, 0), (0.96, 0.98, 1.0), 460.0, 4.2)

    else:  # bridge_construction
        mat_asp = get_photo_pbr("asphalt_02", "PBR_BCDeck", tile=0.75, roughness_mult=0.85, normal_strength=1.3)
        mat_rust = get_photo_pbr("rusty_metal_02", "PBR_BCGirder", tile=0.55, roughness_mult=0.62)
        mat_red = make_pbr_mat("M_BCRed", "#B91C1C", metallic=0.55, roughness=0.35, coat=0.5)
        mat_cone = make_pbr_mat("M_BCCone", "#F97316", roughness=0.38)
        mat_cable = make_pbr_mat("M_BCCable", "#475569", metallic=0.85, roughness=0.3)

        add_box(scene, "BC_Deck", (11.0, 70.0, 0.45), (0, 22, -0.22), (0, 0, 0), mat_asp)
        # Giant Golden-Gate style red steel suspension towers + vertical cables!
        for ty in (14.0, 38.0):
            for tx in (-5.2, 5.2):
                add_box(scene, f"BC_Twr_{tx}_{ty}", (1.1, 1.1, 16.0), (tx, ty, 7.5), (0, 0, 0), mat_red)
            add_box(scene, f"BC_Cross1_{ty}", (11.2, 0.85, 0.95), (0, ty, 6.8), (0, 0, 0), mat_red)
            add_box(scene, f"BC_Cross2_{ty}", (11.2, 0.85, 0.95), (0, ty, 12.8), (0, 0, 0), mat_red)
        for cy in range(2, 34, 4):
            for cx in (-5.1, 5.1):
                add_cylinder(scene, f"BC_Cab_{cx}_{cy}", 0.045, 11.0, (cx, cy, 5.5), mat=mat_cable, verts=8)
        # Steel I-beam girders & orange safety cones on deck
        add_box(scene, "BC_Beam1", (0.45, 5.2, 0.45), (-3.2, 4.8, 0.22), (0, 0, 8), mat_rust)
        for k, (kx, ky) in enumerate(((-2.4, 2.2), (2.4, 2.6), (2.8, 5.8))):
            add_cylinder(scene, f"BC_Cone_{k}", 0.16, 0.58, (kx, ky, 0.29), mat=mat_cone, verts=12)

    return world_anims
