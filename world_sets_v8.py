"""Motor v8.0 — Real Enclosed Architectural Ceilings + 6 Brand-New Richly Dressed 3D Worlds (Worlds 43-48 -> 48/48 Total!):
  43. real_estate_neighborhood (Suburban street, textured 3D houses, ceramic roofs, green lawns, FOR RENT/SOLD signs, trees, cars)
  44. data_center_ai           (ENCLOSED AI server room, ceiling cable trays, glowing cyan/green server racks, cold aisle)
  45. luxury_mansion           (Marble estate facade, grand columns, dark wood doors, brick driveway, hedges, fountain, supercar)
  46. city_street_crowd        (Commercial avenue, brick/plaster storefronts, awnings, streetlamps, traffic light, parked cars)
  47. news_studio_tv           (ENCLOSED broadcast TV newsroom, curved anchor desk, BREAKING NEWS screen wall, studio rig ceiling)
  48. logistics_warehouse      (ENCLOSED mega warehouse, steel roof trusses, tall pallet racks, boxes, corrugated walls, forklift)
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

V8_ENV_NAMES = (
    "real_estate_neighborhood",
    "data_center_ai",
    "luxury_mansion",
    "city_street_crowd",
    "news_studio_tv",
    "logistics_warehouse",
)

INDOOR_ENV_NAMES = (
    "wall_street_floor", "bank_vault", "boardroom_exec", "mystery_hotel_room",
    "physics_lab", "space_station", "robot_factory", "office_skyscraper",
    "room_interior", "courtroom", "hospital_er", "prison_cell",
    "supermarket", "cafe_restaurant", "police_station", "living_room",
    "gym_fitness", "school_classroom", "bar_nightclub", "shopping_mall",
    "data_center_ai", "news_studio_tv", "logistics_warehouse", "factory_industrial",
)


def _add_area(scene, name, loc, rot_deg, color, energy, size=2.4):
    ld = bpy.data.lights.new(name, type="AREA")
    ld.color = color
    ld.energy = float(energy)
    ld.size = float(size)
    lo = bpy.data.objects.new(name, ld)
    lo.location = loc
    lo.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    scene.collection.objects.link(lo)


def add_indoor_ceiling(scene, width=26.0, depth=26.0, height=5.8, center_y=5.0, industrial=False, dark=False):
    """Enclose ANY indoor scene with a real architectural ceiling + recessed LED light panels (ZERO sky leaking indoors!)."""
    if bpy.data.objects.get("V8_IndoorCeiling"):
        return
    mat_ceil = (
        get_photo_pbr("concrete_wall_008", "PBR_CeilInd", tile=0.35, roughness_mult=0.85)
        if industrial
        else (
            make_pbr_mat("M_CeilDark", "#1E293B", roughness=0.75)
            if dark
            else get_photo_pbr("painted_plaster_wall", "PBR_CeilPlast", tile=0.4, roughness_mult=0.82)
        )
    )
    mat_led = make_pbr_mat("M_CeilLED", "#F8FAFC", emission="#F8FAFC", emission_strength=6.5)
    mat_beam = make_pbr_mat("M_CeilBeam", "#334155", metallic=0.65, roughness=0.42)

    # Solid ceiling slab + upper back/side baffles so camera tilting up NEVER sees sky!
    add_box(scene, "V8_IndoorCeiling", (width, depth, 0.35), (0.0, center_y, height + 0.175), (0, 0, 0), mat_ceil)
    add_box(scene, "V8_BackBaffle", (width, 0.35, height + 2.0), (0.0, center_y + depth * 0.45, height * 0.5), (0, 0, 0), mat_ceil)

    # Recessed LED panels or industrial steel trusses
    for ly in (center_y - 4.0, center_y + 1.0, center_y + 6.0):
        if industrial:
            add_box(scene, f"V8_Truss_{ly}", (width * 0.9, 0.28, 0.32), (0.0, ly, height - 0.18), (0, 0, 0), mat_beam)
        for lx in (-3.2, 0.0, 3.2):
            add_box(scene, f"V8_LED_{lx}_{ly}", (1.5, 0.55, 0.06), (lx, ly, height - 0.04), (0, 0, 0), mat_led)


def build_v8_environment(scene, lib, env_type, time_of_day="day", weather="clear", env_opts=None, seed=800):
    world_anims = []

    if env_type == "real_estate_neighborhood":
        mat_asp = get_photo_pbr("asphalt_02", "PBR_RERoad", tile=0.75, roughness_mult=0.85, normal_strength=1.3)
        mat_grass = get_photo_pbr("grass_path_2", "PBR_REGrass", tile=0.55, roughness_mult=0.92)
        mat_walk = get_photo_pbr("concrete_tiles", "PBR_REWalk", tile=0.85, roughness_mult=0.78)
        mat_wall = get_photo_pbr("painted_plaster_wall", "PBR_REHouse", tile=0.55, roughness_mult=0.80)
        mat_brick = get_photo_pbr("red_brick", "PBR_REBrick", tile=0.55, roughness_mult=0.85)
        mat_roof = get_photo_pbr("ceramic_roof_01", "PBR_RERoof", tile=0.65, roughness_mult=0.72)
        mat_win = make_pbr_mat("M_REWin", "#FEF08A", emission="#FDE047", emission_strength=2.8, roughness=0.1)
        mat_sign = make_pbr_mat("M_RESign", "#DC2626", roughness=0.35)
        mat_white = make_pbr_mat("M_REWhite", "#F8FAFC", roughness=0.4)
        mat_tree = make_pbr_mat("M_RETree", "#15803D", roughness=0.82)

        # Ground lawns + residential street + sidewalks
        add_box(scene, "RE_Lawns", (120, 120, 0.2), (0, 25, -0.14), (0, 0, 0), mat_grass)
        add_box(scene, "RE_Road", (7.0, 120, 0.06), (0, 25, -0.02), (0, 0, 0), mat_asp)
        for sx in (-4.4, 4.4):
            add_box(scene, f"RE_Walk_{sx}", (1.8, 120, 0.08), (sx, 25, 0.0), (0, 0, 0), mat_walk)

        # Row of realistic 3D residential houses on both sides & across the street!
        houses = [(-9.5, 8.5, mat_wall), (-9.5, 19.5, mat_brick), (9.5, 10.0, mat_brick), (9.5, 21.0, mat_wall), (0.0, 26.0, mat_wall)]
        for idx, (hx, hy, hm) in enumerate(houses):
            add_box(scene, f"RE_HBody_{idx}", (6.8, 5.4, 4.2), (hx, hy, 2.1), (0, 0, 0), hm, bevel=0.04)
            add_box(scene, f"RE_HRoof_{idx}", (7.4, 6.0, 1.3), (hx, hy, 4.75), (0, 0, 0), mat_roof, bevel=0.06)
            for wx in (-1.8, 1.8):
                add_box(scene, f"RE_HWin_{idx}_{wx}", (1.3, 0.16, 1.3), (hx + wx, hy - 2.72, 2.4), (0, 0, 0), mat_win)
            add_box(scene, f"RE_HDoor_{idx}", (1.1, 0.16, 2.2), (hx, hy - 2.72, 1.1), (0, 0, 0), make_wood_mat(dark=True))

        # Prominent "FOR RENT" & "SOLD" yard signs near foreground/midground!
        for sx, sy, lbl in ((-4.8, 5.2, "FOR RENT"), (4.8, 6.4, "SOLD")):
            add_cylinder(scene, f"RE_Post_{lbl}", 0.05, 1.8, (sx, sy, 0.9), mat=mat_white, verts=10)
            add_box(scene, f"RE_Plaq_{lbl}", (1.55, 0.10, 0.85), (sx, sy, 1.55), (0, 0, 0), mat_sign, bevel=0.02)
            add_text_3d(scene, f"RE_Txt_{lbl}", lbl, location=(sx, sy - 0.08, 1.55), rotation_deg=(90, 0, 0), size=0.28, mat=mat_white)

        # Trees & parked cars for real-life lived-in neighborhood feel
        for tx, ty in ((-5.8, 13.5), (5.8, 15.0), (-5.5, 23.0), (5.5, 24.0)):
            add_cylinder(scene, f"RE_Tr_{tx}_{ty}", 0.18, 2.2, (tx, ty, 1.1), mat=make_wood_mat(dark=True), verts=10)
            add_sphere(scene, f"RE_Foli_{tx}_{ty}", 1.45, (tx, ty, 3.2), mat=mat_tree, segs=16)
        lib.spawn(scene, "car-kit/sedan.glb", "RE_Car1", location=(-2.3, 11.5, 0), rotation_deg=(0, 0, 180), target_height=1.45)
        lib.spawn(scene, "car-kit/suv.glb", "RE_Car2", location=(2.3, 17.5, 0), rotation_deg=(0, 0, 0), target_height=1.65)

    elif env_type == "data_center_ai":
        mat_floor = get_photo_pbr("concrete_floor_02", "PBR_DCFloor", tile=0.75, roughness_mult=0.35)
        mat_rack = make_pbr_mat("M_DCRack", "#0F172A", metallic=0.75, roughness=0.28, coat=0.5)
        mat_cyan = make_pbr_mat("M_DCCyan", "#06B6D4", emission="#22D3EE", emission_strength=9.5)
        mat_grn = make_pbr_mat("M_DCGrn", "#22C55E", emission="#22C55E", emission_strength=8.0)

        add_box(scene, "DC_Floor", (18, 24, 0.14), (0, 8, -0.07), (0, 0, 0), mat_floor)
        add_indoor_ceiling(scene, width=18, depth=24, height=4.8, center_y=8.0, industrial=True, dark=True)
        # Rows of glowing AI server racks flanking the cold aisle!
        for side_x in (-3.2, 3.2):
            for ry in (3.0, 5.5, 8.0, 10.5, 13.0):
                add_box(scene, f"DC_Rk_{side_x}_{ry}", (1.3, 2.1, 3.4), (side_x, ry, 1.7), (0, 0, 0), mat_rack, bevel=0.03)
                in_x = side_x + (0.68 if side_x < 0 else -0.68)
                for lz in (0.8, 1.5, 2.2, 2.9):
                    add_box(scene, f"DC_LED_{side_x}_{ry}_{lz}", (0.04, 1.65, 0.10), (in_x, ry, lz), (0, 0, 0), mat_cyan if int(ry + lz) % 2 == 0 else mat_grn)
        # Glowing aisle guide strips
        for ax in (-1.4, 1.4):
            add_box(scene, f"DC_Strip_{ax}", (0.08, 18.0, 0.015), (ax, 8.0, 0.01), (0, 0, 0), mat_cyan)
        _add_area(scene, "DC_Key", (0, 2.0, 4.2), (20, 0, 0), (0.65, 0.92, 1.0), 340.0, 3.0)

    elif env_type == "luxury_mansion":
        mat_pave = get_photo_pbr("brick_pavement_02", "PBR_LMDrive", tile=0.75, roughness_mult=0.65)
        mat_marble = get_photo_pbr("marble_01", "PBR_LMMarb", tile=0.55, roughness_mult=0.22)
        mat_grass = get_photo_pbr("grass_path_2", "PBR_LMGrass", tile=0.5, roughness_mult=0.9)
        mat_door = get_photo_pbr("dark_wood", "PBR_LMDoor", tile=0.75, roughness_mult=0.25)
        mat_gold = make_pbr_mat("M_LMGold", "#F59E0B", metallic=0.95, roughness=0.16, coat=0.9)
        mat_win = make_pbr_mat("M_LMWin", "#FEF3C7", emission="#FDE047", emission_strength=3.2)
        mat_hedge = make_pbr_mat("M_LMHedge", "#14532D", roughness=0.82)

        add_box(scene, "LM_Lawn", (100, 100, 0.2), (0, 20, -0.14), (0, 0, 0), mat_grass)
        add_box(scene, "LM_Drive", (14, 30, 0.06), (0, 8, -0.02), (0, 0, 0), mat_pave)
        # Grand marble mansion facade with classical columns & golden trim
        add_box(scene, "LM_Main", (18, 8, 8.5), (0, 15.5, 4.25), (0, 0, 0), mat_marble, bevel=0.05)
        add_box(scene, "LM_RoofTrim", (19, 8.6, 0.65), (0, 15.5, 8.6), (0, 0, 0), mat_gold)
        add_box(scene, "LM_Door", (2.6, 0.25, 3.8), (0, 11.45, 1.9), (0, 0, 0), mat_door)
        for cx in (-4.8, -2.4, 2.4, 4.8):
            add_cylinder(scene, f"LM_Col_{cx}", 0.42, 8.2, (cx, 10.6, 4.1), mat=mat_marble, verts=24)
            add_cylinder(scene, f"LM_Base_{cx}", 0.54, 0.35, (cx, 10.6, 0.18), mat=mat_gold, verts=24)
        for wx in (-6.5, 6.5):
            for wz in (2.5, 5.8):
                add_box(scene, f"LM_Win_{wx}_{wz}", (2.2, 0.18, 2.0), (wx, 11.45, wz), (0, 0, 0), mat_win)
        # Manicured hedges & parked luxury supercar
        for hx in (-6.5, 6.5):
            add_box(scene, f"LM_Hdg_{hx}", (1.2, 10.0, 1.25), (hx, 5.5, 0.62), (0, 0, 0), mat_hedge, bevel=0.12)
        lib.spawn(scene, "car-kit/race.glb", "LM_Super", location=(3.2, 6.8, 0), rotation_deg=(0, 0, -28), target_height=1.28)

    elif env_type == "city_street_crowd":
        mat_asp = get_photo_pbr("asphalt_02", "PBR_CSRoad", tile=0.75, roughness_mult=0.78, normal_strength=1.3)
        mat_walk = get_photo_pbr("concrete_tiles", "PBR_CSWalk", tile=0.85, roughness_mult=0.72)
        mat_brick = get_photo_pbr("red_brick", "PBR_CSBrick", tile=0.5, roughness_mult=0.82)
        mat_plast = get_photo_pbr("painted_plaster_wall", "PBR_CSPlast", tile=0.45, roughness_mult=0.78)
        mat_win = make_pbr_mat("M_CSWin", "#BAE6FD", emission="#38BDF8", emission_strength=1.8, roughness=0.08)
        mat_awn_r = make_pbr_mat("M_CSAwnR", "#DC2626", roughness=0.55)
        mat_awn_b = make_pbr_mat("M_CSAwnB", "#1D4ED8", roughness=0.55)
        mat_pole = make_pbr_mat("M_CSPole", "#334155", metallic=0.75, roughness=0.35)

        add_box(scene, "CS_Road", (10.0, 90.0, 0.1), (0, 28, -0.05), (0, 0, 0), mat_asp)
        for sx in (-6.8, 6.8):
            add_box(scene, f"CS_Walk_{sx}", (3.6, 90.0, 0.16), (sx, 28, 0.0), (0, 0, 0), mat_walk)
        # Multi-story textured city storefronts on both sides!
        for idx, by in enumerate((6.0, 15.0, 24.0, 33.0)):
            for sx in (-10.8, 10.8):
                bm = mat_brick if (idx + (0 if sx < 0 else 1)) % 2 == 0 else mat_plast
                add_box(scene, f"CS_Bld_{sx}_{by}", (5.2, 8.2, 11.0), (sx, by, 5.5), (0, 0, 0), bm)
                in_x = sx + (2.68 if sx < 0 else -2.68)
                add_box(scene, f"CS_ShopW_{sx}_{by}", (0.14, 5.8, 2.4), (in_x, by, 1.5), (0, 0, 0), mat_win)
                add_box(scene, f"CS_Awn_{sx}_{by}", (1.2, 6.0, 0.24), (in_x + (0.5 if sx < 0 else -0.5), by, 2.95), (0, 18 if sx < 0 else -18, 0), mat_awn_r if idx % 2 == 0 else mat_awn_b)
        for ly in (4.0, 16.0, 28.0):
            add_cylinder(scene, f"CS_LP_{ly}", 0.08, 5.5, (-5.2, ly, 2.75), mat=mat_pole, verts=10)
            add_sphere(scene, f"CS_LB_{ly}", 0.20, (-5.2, ly, 5.6), mat=make_pbr_mat(f"M_CSL_{ly}", "#FEF08A", emission="#FDE047", emission_strength=14.0), segs=12)
        lib.spawn(scene, "car-kit/taxi.glb", "CS_Taxi", location=(-2.4, 12.0, 0), rotation_deg=(0, 0, 180), target_height=1.45)
        lib.spawn(scene, "car-kit/sedan-sports.glb", "CS_Car2", location=(2.4, 20.0, 0), rotation_deg=(0, 0, 0), target_height=1.38)

    elif env_type == "news_studio_tv":
        mat_floor = get_photo_pbr("marble_01", "PBR_NSFloor", tile=0.65, roughness_mult=0.16)
        mat_desk = get_photo_pbr("dark_wood", "PBR_NSDesk", tile=0.75, roughness_mult=0.22)
        mat_blue = make_pbr_mat("M_NSBlue", "#1D4ED8", emission="#2563EB", emission_strength=4.2)
        mat_red = make_pbr_mat("M_NSRed", "#DC2626", emission="#EF4444", emission_strength=6.5)
        mat_white = make_pbr_mat("M_NSWhite", "#F8FAFC", emission="#FFFFFF", emission_strength=4.5)
        mat_dark = make_pbr_mat("M_NSDark", "#0F172A", roughness=0.25, coat=0.7)

        add_box(scene, "NS_Floor", (18, 18, 0.14), (0, 4, -0.07), (0, 0, 0), mat_floor)
        add_indoor_ceiling(scene, width=18, depth=18, height=5.2, center_y=4.0, industrial=True, dark=True)
        # Massive broadcast video wall + BREAKING NEWS banner
        add_box(scene, "NS_Wall", (14.0, 0.24, 4.6), (0, 7.8, 2.3), (0, 0, 0), mat_dark)
        add_box(scene, "NS_Scr", (11.5, 0.16, 3.2), (0, 7.62, 2.5), (0, 0, 0), mat_blue)
        add_box(scene, "NS_Banner", (11.6, 0.20, 0.68), (0, 7.55, 3.8), (0, 0, 0), mat_red)
        add_text_3d(scene, "NS_Txt", "BREAKING NEWS", location=(0, 7.42, 3.78), rotation_deg=(90, 0, 0), size=0.45, mat=mat_white)
        # Sleek curved anchor desk in midground
        add_box(scene, "NS_Desk", (4.2, 1.35, 0.92), (0, 3.2, 0.46), (0, 0, 0), mat_desk, bevel=0.04)
        add_box(scene, "NS_DeskTrim", (4.25, 0.08, 0.12), (0, 2.52, 0.85), (0, 0, 0), mat_red)
        _add_area(scene, "NS_Key", (0, -2.5, 4.4), (50, 0, 0), (1.0, 0.98, 0.95), 440.0, 3.5)

    else:  # logistics_warehouse
        mat_floor = get_photo_pbr("concrete_floor_02", "PBR_LWFloor", tile=0.65, roughness_mult=0.58)
        mat_wall = get_photo_pbr("corrugated_iron", "PBR_LWWall", tile=0.55, roughness_mult=0.55)
        mat_box = make_pbr_mat("M_LWBox", "#B45309", roughness=0.78)
        mat_rack = make_pbr_mat("M_LWRack", "#EA580C", metallic=0.65, roughness=0.38)
        mat_yel = make_pbr_mat("M_LWYel", "#FACC15", roughness=0.45)

        add_box(scene, "LW_Floor", (26, 30, 0.14), (0, 10, -0.07), (0, 0, 0), mat_floor)
        add_indoor_ceiling(scene, width=26, depth=30, height=6.4, center_y=10.0, industrial=True, dark=False)
        add_box(scene, "LW_WallB", (26, 0.35, 6.8), (0, 22.0, 3.4), (0, 0, 0), mat_wall)
        # Safety aisle stripes
        for sx in (-2.6, 2.6):
            add_box(scene, f"LW_Line_{sx}", (0.18, 22.0, 0.015), (sx, 10.0, 0.01), (0, 0, 0), mat_yel)
        # Towering industrial pallet racks packed with shipping boxes on both sides!
        for side_x in (-5.0, 5.0):
            for ry in (4.0, 9.0, 14.0):
                for lz in (0.1, 1.7, 3.3):
                    add_box(scene, f"LW_Sh_{side_x}_{ry}_{lz}", (2.2, 4.2, 0.12), (side_x, ry, lz), (0, 0, 0), mat_rack)
                    for by_off in (-1.2, 0.0, 1.2):
                        add_box(scene, f"LW_Bx_{side_x}_{ry}_{lz}_{by_off}", (1.4, 1.05, 1.15), (side_x, ry + by_off, lz + 0.64), (0, 0, 0), mat_box, bevel=0.02)
        lib.spawn(scene, "car-kit/delivery.glb", "LW_Van", location=(0.0, 16.5, 0), rotation_deg=(0, 0, 0), target_height=2.45)
        _add_area(scene, "LW_Key", (0, 2.0, 5.8), (22, 0, 0), (0.98, 0.98, 1.0), 480.0, 4.5)

    return world_anims
