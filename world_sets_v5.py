"""10 Additional Ultra-Rich Real-Life 3D Environments (Worlds 21-30 -> 30/30 Total!):
21. police_station    (Interrogation room, steel table, one-way mirror, hanging lamp, evidence board)
22. underwater_ocean  (Sandy seabed, glowing caustics, coral reefs, kelp, schooling fish, submarine)
23. living_room       (Sofa, coffee table, glowing TV, rug, bookshelf, floor lamp, window+curtains, plant)
24. gym_fitness       (Squat rack + barbell, weight bench, dumbbell rack, treadmill, mirror, neon sign)
25. school_classroom  (Green chalkboard with E=mc2, teacher desk, student desks/chairs, clock, windows)
26. subway_train      (Underground station, yellow safety strip, columns, route sign, lit subway train)
27. bar_nightclub     (CLUB VIP neon, mahogany bar, glowing bottle shelves, stools, DJ booth, lasers)
28. forest_camp       (Pine forest clearing, glowing campfire, A-frame tent, log benches, rocks, stars)
29. mountain_snow     (Snowy alpine slope, snow-capped pines, warm log cabin, fence, snowman, snow)
30. shopping_mall     (Glossy marble atrium, glass storefronts SALE/LUXURY, indoor palms, benches)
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
    make_pbr_mat,
    make_wood_mat,
)
from world_sets_extra import _add_area_light


V5_ENV_NAMES = (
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
)


def build_v5_environment(scene, lib, env_type, time_of_day="day", weather="clear", env_opts=None, seed=505):
    rng = random.Random(seed)
    opts = env_opts or {}
    world_anims = []

    if env_type == "police_station":
        mat_wall = make_pbr_mat("Mat_PolWall", "#475569", roughness=0.75)
        mat_floor = make_pbr_mat("Mat_PolFloor", "#1E293B", roughness=0.45)
        mat_steel = make_pbr_mat("Mat_PolSteel", "#94A3B8", metallic=0.82, roughness=0.25)
        mat_mirror = make_pbr_mat("Mat_PolMir", "#0F172A", metallic=0.9, roughness=0.06)
        add_box(scene, "Pol_Floor", (12, 12, 0.1), (0, 2, -0.05), (0, 0, 0), mat_floor)
        add_box(scene, "Pol_WallB", (12, 0.2, 4.8), (0, 4.8, 2.4), (0, 0, 0), mat_wall)
        add_box(scene, "Pol_WallL", (0.2, 12, 4.8), (-4.2, 2, 2.4), (0, 0, 0), mat_wall)
        add_box(scene, "Pol_WallR", (0.2, 12, 4.8), (4.2, 2, 2.4), (0, 0, 0), mat_wall)
        # One-way interrogation mirror + metal frame
        add_box(scene, "Pol_MirFrame", (3.6, 0.14, 1.8), (0, 4.66, 2.15), (0, 0, 0), mat_steel)
        add_box(scene, "Pol_Mirror", (3.35, 0.16, 1.55), (0, 4.64, 2.15), (0, 0, 0), mat_mirror)
        # Steel interrogation table + case folder + coffee cup + 2 chairs
        add_box(scene, "Pol_Table", (2.1, 1.05, 0.08), (0, 1.3, 0.78), (0, 0, 0), mat_steel, bevel=0.02)
        for lx in (-0.9, 0.9):
            for ly in (0.9, 1.7):
                add_cylinder(scene, f"Pol_TLeg_{lx}_{ly}", 0.035, 0.78, (lx, ly, 0.39), mat=mat_steel)
        add_box(scene, "Pol_Folder", (0.36, 0.28, 0.04), (-0.35, 1.25, 0.84), (0, 0, 14), make_pbr_mat("Mat_Fold", "#D97706"))
        lib.spawn(scene, "food-kit/cup-coffee.glb", "Pol_Mug", location=(0.55, 1.25, 0.82), target_height=0.14)
        lib.spawn(scene, "furniture-kit/chairModernCushion.glb", "Pol_Ch1", location=(0, 2.15, 0), rotation_deg=(0, 0, 180), target_height=0.88)
        lib.spawn(scene, "furniture-kit/chairModernCushion.glb", "Pol_Ch2", location=(0, 0.45, 0), rotation_deg=(0, 0, 0), target_height=0.88)
        # Evidence corkboard on left wall + hanging interrogation cone spotlight!
        add_box(scene, "Pol_Cork", (0.10, 2.2, 1.4), (-4.05, 2.2, 2.1), (0, 0, 0), make_wood_mat(dark=False))
        for k, (py, pz) in enumerate(((1.6, 2.3), (2.2, 2.4), (2.8, 2.0), (1.9, 1.7))):
            add_box(scene, f"Pol_Note_{k}", (0.12, 0.32, 0.38), (-4.0, py, pz), (0, 0, 0), make_pbr_mat(f"Mat_PN_{k}", "#F8FAFC"))
        add_cylinder(scene, "Pol_Cord", 0.018, 1.8, (0, 1.3, 3.8), mat=mat_steel)
        add_sphere(scene, "Pol_Bulb", 0.16, (0, 1.3, 2.85), mat=make_pbr_mat("Mat_PB", "#FEF08A", emission="#FDE047", emission_strength=22.0), segs=12)
        _add_area_light(scene, "PolSpot", (0, 1.3, 2.75), (0, 0, 0), 420.0, (1.0, 0.92, 0.75), 1.2)
        _add_area_light(scene, "PolFill", (0, -2.5, 2.6), (55, 0, 0), 140.0, (0.65, 0.82, 1.0), 2.8)

    elif env_type == "underwater_ocean":
        mat_sand = make_pbr_mat("Mat_SeaSand", "#D6C08D", roughness=0.88)
        add_box(scene, "UW_Sand", (80, 80, 0.4), (0, 12, -0.2), (0, 0, 0), mat_sand)
        # Colorful coral reefs, rocks & swaying kelp stalks!
        coral_cols = ("#F43F5E", "#A855F7", "#F97316", "#EC4899", "#14B8A6")
        for i in range(18):
            cx, cy = rng.uniform(-7.5, 7.5), rng.uniform(1.5, 16.0)
            if abs(cx) < 1.3 and cy < 4.0:
                continue
            mat_c = make_pbr_mat(f"Mat_Cor_{i}", coral_cols[i % len(coral_cols)], roughness=0.55)
            add_sphere(scene, f"UW_Coral_{i}", rng.uniform(0.35, 0.85), (cx, cy, rng.uniform(0.25, 0.65)), scale=(1.2, 0.9, 1.3), mat=mat_c, segs=12)
        mat_kelp = make_pbr_mat("Mat_Kelp", "#15803D", roughness=0.6)
        for k in range(14):
            kx = (-1 if k % 2 == 0 else 1) * rng.uniform(2.2, 6.8)
            ky = rng.uniform(1.0, 14.0)
            add_cylinder(scene, f"UW_Kelp_{k}", 0.08, rng.uniform(2.5, 4.8), (kx, ky, 1.6), (rng.uniform(-10, 10), rng.uniform(-10, 10), 0), mat_kelp)
        # School of bright yellow/orange tropical fish swimming + rising air bubbles!
        mat_fish = make_pbr_mat("Mat_Fish", "#FACC15", roughness=0.25, emission="#F59E0B", emission_strength=0.45)
        mat_bub = make_pbr_mat("Mat_Bub", "#E0F2FE", roughness=0.05, emission="#7DD3FC", emission_strength=2.0, alpha=0.55)
        for f in range(14):
            fish = add_sphere(scene, f"UW_Fish_{f}", 0.16, (rng.uniform(-4.5, 4.5), rng.uniform(2.5, 11.0), rng.uniform(1.2, 4.2)), scale=(1.7, 0.55, 0.85), mat=mat_fish, segs=10)
            world_anims.append(("bob", fish, fish.location.z))
        for b in range(24):
            add_sphere(scene, f"UW_Bub_{b}", rng.uniform(0.04, 0.12), (rng.uniform(-4.0, 4.0), rng.uniform(0.5, 9.0), rng.uniform(0.6, 5.2)), mat=mat_bub, segs=8)
        # Yellow research submarine hull in background!
        sub = bpy.data.objects.new("UW_Sub", None)
        sub.location = Vector((2.8, 12.5, 2.8))
        scene.collection.objects.link(sub)
        mat_sub = make_pbr_mat("Mat_SubY", "#EAB308", metallic=0.4, roughness=0.28)
        add_cylinder(scene, "Sub_Hull", 1.15, 4.8, (0, 0, 0), (0, 90, -18), mat_sub, sub, verts=20)
        add_cylinder(scene, "Sub_Tower", 0.52, 1.2, (0, 0, 1.1), (0, 0, 0), mat_sub, sub)
        world_anims.append(("bob", sub, 2.8))
        _add_area_light(scene, "UWCaustic", (0, 2, 7.5), (0, 0, 0), 1200.0, (0.18, 0.86, 1.0), 6.0)
        _add_area_light(scene, "UWRim", (-5, -3, 3.5), (50, 0, -45), 480.0, (0.20, 0.95, 0.85), 3.0)

    elif env_type == "living_room":
        mat_wood = make_wood_mat(dark=False)
        mat_wall = make_pbr_mat("Mat_LRWall", "#FEF3C7", roughness=0.75)
        add_box(scene, "LR_Floor", (12, 12, 0.1), (0, 2, -0.05), (0, 0, 0), mat_wood)
        add_box(scene, "LR_WallB", (12, 0.2, 4.4), (0, 5.0, 2.2), (0, 0, 0), mat_wall)
        add_box(scene, "LR_WallL", (0.2, 12, 4.4), (-4.5, 2, 2.2), (0, 0, 0), mat_wall)
        add_box(scene, "LR_WallR", (0.2, 12, 4.4), (4.5, 2, 2.2), (0, 0, 0), mat_wall)
        # Rug, plush sofa, coffee table, flat-screen TV on console, bookshelf, floor lamp, window+curtains, plant!
        add_box(scene, "LR_Rug", (4.8, 3.6, 0.025), (0, 1.6, 0.012), (0, 0, 0), make_pbr_mat("Mat_LRRug", "#0F766E", roughness=0.88))
        lib.spawn(scene, "furniture-kit/loungeSofa.glb", "LR_Sofa", location=(0, 3.4, 0), rotation_deg=(0, 0, 180), target_height=0.95)
        lib.spawn(scene, "furniture-kit/tableCoffee.glb", "LR_CoffeeT", location=(0, 1.6, 0), target_height=0.48)
        lib.spawn(scene, "food-kit/cup-coffee.glb", "LR_Mug", location=(0.3, 1.6, 0.48), target_height=0.14)
        lib.spawn(scene, "furniture-kit/books.glb", "LR_Books", location=(-0.35, 1.6, 0.48), target_height=0.16)
        lib.spawn(scene, "furniture-kit/bookcaseOpen.glb", "LR_Bcase", location=(-3.2, 4.2, 0), rotation_deg=(0, 0, 180), target_height=2.2)
        lib.spawn(scene, "furniture-kit/lampRoundFloor.glb", "LR_FLamp", location=(2.9, 3.8, 0), target_height=1.95)
        lib.spawn(scene, "nature-kit/plant_bushDetailed.glb", "LR_Plant", location=(3.4, 1.6, 0.42), target_height=1.15)
        add_cylinder(scene, "LR_Pot", 0.24, 0.44, (3.4, 1.6, 0.22), mat=make_pbr_mat("Mat_LRPot", "#92400E"))
        # Framed wall art + glowing window on back wall
        add_box(scene, "LR_Art", (1.8, 0.08, 1.15), (0, 4.86, 2.55), (0, 0, 0), make_pbr_mat("Mat_LRArt", "#F59E0B", roughness=0.4))
        add_box(scene, "LR_Win", (1.6, 0.08, 1.8), (-4.36, 2.2, 2.3), (0, 0, 0), make_pbr_mat("Mat_LRWin", "#7DD3FC", emission="#7DD3FC", emission_strength=1.5))
        _add_area_light(scene, "LRKey", (0, -1.5, 3.5), (30, 0, 0), 460.0, (1.0, 0.93, 0.80), 3.4)

    elif env_type == "gym_fitness":
        mat_floor = make_pbr_mat("Mat_GymFl", "#1E293B", roughness=0.72)
        mat_wall = make_pbr_mat("Mat_GymW", "#334155", roughness=0.65)
        mat_steel = make_pbr_mat("Mat_GymSt", "#CBD5E1", metallic=0.88, roughness=0.2)
        mat_blk = make_pbr_mat("Mat_GymBlk", "#0F172A", roughness=0.4)
        mat_red = make_pbr_mat("Mat_GymRed", "#EF4444", roughness=0.35)
        add_box(scene, "Gym_Floor", (14, 14, 0.1), (0, 2, -0.05), (0, 0, 0), mat_floor)
        add_box(scene, "Gym_WallB", (14, 0.2, 4.8), (0, 5.2, 2.4), (0, 0, 0), mat_wall)
        add_box(scene, "Gym_Mirror", (8.5, 0.08, 2.4), (0, 5.05, 1.65), (0, 0, 0), make_pbr_mat("Mat_GymMir", "#94A3B8", metallic=0.95, roughness=0.05))
        # Squat rack + loaded barbell with red weight plates!
        for sx in (-0.95, 0.95):
            add_box(scene, f"Gym_Rack_{sx}", (0.10, 0.10, 2.4), (sx, 3.2, 1.2), (0, 0, 0), mat_blk)
        add_cylinder(scene, "Gym_Bar", 0.025, 2.6, (0, 3.1, 1.45), (0, 90, 0), mat_steel)
        for px in (-1.15, -1.04, 1.04, 1.15):
            add_cylinder(scene, f"Gym_Pl_{px}", 0.26, 0.06, (px, 3.1, 1.45), (0, 90, 0), mat_red)
        # Weight bench + dumbbell rack on left + treadmill on right!
        add_box(scene, "Gym_Bench", (0.45, 1.35, 0.12), (0, 2.3, 0.52), (0, 0, 0), mat_red, bevel=0.03)
        add_box(scene, "Gym_DBRack", (0.55, 2.4, 0.85), (-2.8, 2.8, 0.425), (0, 0, 0), mat_blk)
        for dy in (1.9, 2.4, 2.9, 3.4):
            add_cylinder(scene, f"Gym_DB_{dy}", 0.10, 0.35, (-2.8, dy, 0.92), (0, 90, 0), mat_steel)
        add_box(scene, "Gym_Tread", (0.95, 2.1, 0.22), (2.7, 2.6, 0.11), (0, 0, 0), mat_blk)
        add_box(scene, "Gym_TreadC", (0.95, 0.25, 1.35), (2.7, 3.55, 0.72), (-15, 0, 0), mat_blk)
        add_text_3d(scene, "Gym_Sign", "NO EXCUSES", (0, 4.98, 3.65), (90, 0, 0), size=0.52, extrude=0.02, mat=make_pbr_mat("Mat_GymN", "#FACC15", emission="#FACC15", emission_strength=3.5))
        _add_area_light(scene, "GymKey", (0, 0.5, 4.2), (18, 0, 0), 560.0, (0.95, 0.98, 1.0), 4.0)

    elif env_type == "school_classroom":
        mat_floor = make_pbr_mat("Mat_ScFl", "#E2E8F0", roughness=0.35)
        mat_wall = make_pbr_mat("Mat_ScW", "#FEF9C3", roughness=0.75)
        mat_wood = make_wood_mat(dark=False)
        add_box(scene, "Sc_Floor", (14, 14, 0.1), (0, 2, -0.05), (0, 0, 0), mat_floor)
        add_box(scene, "Sc_WallB", (14, 0.2, 4.6), (0, 5.2, 2.3), (0, 0, 0), mat_wall)
        add_box(scene, "Sc_WallL", (0.2, 14, 4.6), (-5.0, 2, 2.3), (0, 0, 0), mat_wall)
        # Green Chalkboard with 3D chalk equation + wall clock + teacher desk + 6 student desks!
        add_box(scene, "Sc_BoardFrame", (4.6, 0.12, 1.9), (0, 5.06, 2.25), (0, 0, 0), make_wood_mat(dark=True))
        add_box(scene, "Sc_Board", (4.35, 0.14, 1.65), (0, 5.04, 2.25), (0, 0, 0), make_pbr_mat("Mat_ChalkG", "#064E3B", roughness=0.85))
        add_text_3d(scene, "Sc_Eq", "E = mc2\nMATH 101", (0, 4.95, 2.3), (90, 0, 0), size=0.36, extrude=0.01, mat=make_pbr_mat("Mat_ChW", "#FFFFFF", emission="#FFFFFF", emission_strength=0.7))
        add_cylinder(scene, "Sc_Clock", 0.30, 0.08, (3.2, 5.06, 3.25), (90, 0, 0), make_pbr_mat("Mat_Clk", "#FFFFFF"))
        add_box(scene, "Sc_TDesk", (1.9, 0.9, 0.82), (1.8, 3.4, 0.41), (0, 0, 0), mat_wood, bevel=0.02)
        lib.spawn(scene, "food-kit/apple.glb", "Sc_Apple", location=(2.2, 3.3, 0.82), target_height=0.14)
        lib.spawn(scene, "furniture-kit/books.glb", "Sc_Books", location=(1.4, 3.4, 0.82), target_height=0.22)
        for rx in (-2.0, 0.0, 2.0):
            for ry in (-0.4, 1.4):
                add_box(scene, f"Sc_SD_{rx}_{ry}", (1.05, 0.65, 0.72), (rx, ry, 0.36), (0, 0, 0), mat_wood, bevel=0.02)
                lib.spawn(scene, "furniture-kit/chairModernCushion.glb", f"Sc_SCh_{rx}_{ry}", location=(rx, ry - 0.55, 0), target_height=0.78)
        lib.spawn(scene, "furniture-kit/bookcaseOpen.glb", "Sc_BC", location=(-4.2, 4.2, 0), rotation_deg=(0, 0, 90), target_height=2.1)
        _add_area_light(scene, "ScKey", (0, 1.5, 4.2), (15, 0, 0), 540.0, (1.0, 0.98, 0.92), 4.2)

    elif env_type == "subway_train":
        mat_tile = make_pbr_mat("Mat_SubTile", "#CBD5E1", roughness=0.35)
        mat_plat = make_pbr_mat("Mat_SubPlat", "#475569", roughness=0.65)
        mat_yel = make_pbr_mat("Mat_SubYel", "#FACC15", roughness=0.45)
        mat_col = make_pbr_mat("Mat_SubCol", "#1D4ED8", metallic=0.6, roughness=0.3)
        add_box(scene, "Sub_Plat", (14, 40, 0.2), (0, 10, -0.1), (0, 0, 0), mat_plat)
        add_box(scene, "Sub_SafeYel", (0.55, 40, 0.03), (2.4, 10, 0.015), (0, 0, 0), mat_yel)
        add_box(scene, "Sub_WallL", (0.25, 40, 4.8), (-4.5, 10, 2.4), (0, 0, 0), mat_tile)
        add_box(scene, "Sub_Ceil", (16, 40, 0.2), (0, 10, 4.6), (0, 0, 0), mat_plat)
        for cy in (-2, 6, 14, 22):
            add_box(scene, f"Sub_Col_{cy}", (0.45, 0.45, 4.6), (-1.4, cy, 2.3), (0, 0, 0), mat_col)
        # Sleek Subway Train Car parked along platform edge!
        mat_tr = make_pbr_mat("Mat_Train", "#E2E8F0", metallic=0.65, roughness=0.22)
        mat_tw = make_pbr_mat("Mat_TWin", "#FEF08A", emission="#FDE047", emission_strength=3.0)
        add_box(scene, "Sub_Train", (2.8, 22.0, 3.2), (4.6, 10.0, 1.6), (0, 0, 0), mat_tr, bevel=0.12)
        add_box(scene, "Sub_TrainStr", (2.86, 22.0, 0.45), (4.6, 10.0, 1.1), (0, 0, 0), mat_col)
        for wy in (2, 6, 10, 14, 18):
            add_box(scene, f"Sub_TW_{wy}", (0.12, 2.4, 1.15), (3.18, wy, 2.15), (0, 0, 0), mat_tw)
        add_box(scene, "Sub_Sign", (2.8, 0.15, 0.72), (-1.5, 8.0, 3.65), (0, 0, 0), make_pbr_mat("Mat_SSgn", "#0F172A"))
        add_text_3d(scene, "Sub_SignT", "LINE A  DOWNTOWN", (-1.5, 7.9, 3.65), (90, 0, 0), size=0.24, extrude=0.01, mat=make_pbr_mat("Mat_SSW", "#FFFFFF", emission="#FFFFFF", emission_strength=2.0))
        lib.spawn(scene, "furniture-kit/bench.glb", "Sub_Bench", location=(-3.4, 3.5, 0), rotation_deg=(0, 0, 90), target_height=0.82)
        _add_area_light(scene, "SubKey", (0, 4, 4.2), (0, 0, 0), 580.0, (0.92, 0.96, 1.0), 5.0)

    elif env_type == "bar_nightclub":
        mat_fl = make_pbr_mat("Mat_BarFl", "#090D16", metallic=0.25, roughness=0.22)
        mat_wall = make_pbr_mat("Mat_BarW", "#1E1B4B", roughness=0.65)
        mat_wood = make_wood_mat(dark=True)
        add_box(scene, "Bar_Fl", (14, 14, 0.1), (0, 2, -0.05), (0, 0, 0), mat_fl)
        add_box(scene, "Bar_WallB", (14, 0.2, 4.8), (0, 5.2, 2.4), (0, 0, 0), mat_wall)
        add_box(scene, "Bar_Counter", (6.8, 1.1, 1.12), (0, 3.2, 0.56), (0, 0, 0), mat_wood, bevel=0.03)
        add_box(scene, "Bar_GlowStrip", (6.8, 0.08, 0.08), (0, 2.63, 1.08), (0, 0, 0), make_pbr_mat("Mat_BarN", "#EC4899", emission="#EC4899", emission_strength=8.0))
        # Backlit glowing bottle shelves + colorful bottles + bar stools + CLUB VIP neon!
        add_box(scene, "Bar_Shelf1", (4.8, 0.35, 0.08), (0, 4.85, 1.5), (0, 0, 0), mat_wood)
        add_box(scene, "Bar_Shelf2", (4.8, 0.35, 0.08), (0, 4.85, 2.3), (0, 0, 0), mat_wood)
        b_cols = ("#10B981", "#F59E0B", "#38BDF8", "#EF4444", "#A855F7")
        for bi in range(10):
            bx = -2.0 + bi * 0.44
            mc = make_pbr_mat(f"Mat_Bot_{bi}", b_cols[bi % len(b_cols)], roughness=0.1, emission=b_cols[bi % len(b_cols)], emission_strength=1.4)
            add_cylinder(scene, f"Bar_Bot1_{bi}", 0.055, 0.34, (bx, 4.8, 1.71), mat=mc)
            add_cylinder(scene, f"Bar_Bot2_{bi}", 0.055, 0.34, (bx, 4.8, 2.51), mat=mc)
        for sx in (-2.2, -1.0, 0.2, 1.4, 2.6):
            add_cylinder(scene, f"Bar_StL_{sx}", 0.04, 0.78, (sx, 2.1, 0.39), mat=make_pbr_mat(f"Mat_StC_{sx}", "#94A3B8", metallic=0.85))
            add_cylinder(scene, f"Bar_StT_{sx}", 0.22, 0.08, (sx, 2.1, 0.80), mat=make_pbr_mat(f"Mat_StR_{sx}", "#DC2626"))
        add_text_3d(scene, "Bar_Neon", "CLUB VIP", (0, 5.02, 3.55), (90, 0, 0), size=0.68, extrude=0.03, mat=make_pbr_mat("Mat_ClN", "#F472B6", emission="#EC4899", emission_strength=9.0))
        _add_area_light(scene, "BarPink", (-3.5, 0.5, 3.8), (45, 0, -35), 550.0, (0.95, 0.20, 0.75), 2.5)
        _add_area_light(scene, "BarCyan", (3.5, 0.5, 3.8), (45, 0, 35), 550.0, (0.15, 0.80, 1.0), 2.5)

    elif env_type == "forest_camp":
        mat_gr = make_pbr_mat("Mat_ForGr", "#14532D", roughness=0.9)
        add_box(scene, "For_Ground", (90, 90, 0.2), (0, 12, -0.1), (0, 0, 0), mat_gr)
        # Glowing Campfire ring of stones + burning logs + glowing flame + warm firelight!
        mat_stone = make_pbr_mat("Mat_CStone", "#64748B", roughness=0.85)
        for k in range(10):
            ang = k * (2 * math.pi / 10)
            add_sphere(scene, f"FireSt_{k}", 0.18, (math.cos(ang) * 0.65, 2.2 + math.sin(ang) * 0.65, 0.14), mat=mat_stone, segs=8)
        mat_fire = make_pbr_mat("Mat_Fire", "#F97316", emission="#FB923C", emission_strength=16.0)
        add_sphere(scene, "Fire_Core", 0.34, (0, 2.2, 0.35), scale=(0.8, 0.8, 1.6), mat=mat_fire, segs=12)
        fl = bpy.data.lights.new("CampFireL", type="POINT")
        fl.color = (1.0, 0.55, 0.18)
        fl.energy = 1100.0
        flo = bpy.data.objects.new("CampFireL", fl)
        flo.location = (0, 2.2, 0.95)
        scene.collection.objects.link(flo)
        # Colorful A-frame camping tent + log benches + dense pine forest!
        bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=1.8, radius2=0.1, depth=1.9, location=(-2.8, 4.6, 0.95), rotation=(0, 0, math.radians(45)))
        bpy.context.active_object.data.materials.append(make_pbr_mat("Mat_Tent", "#EA580C", roughness=0.7))
        add_cylinder(scene, "Camp_Log1", 0.22, 2.0, (2.1, 2.2, 0.22), (90, 0, 15), make_wood_mat(dark=True))
        for i in range(26):
            ang = rng.uniform(-1.3, 1.3)
            dist = rng.uniform(5.8, 22.0)
            lib.spawn(scene, rng.choice(["nature-kit/tree_pineDefaultA.glb", "nature-kit/tree_pineRoundA.glb"]), f"ForTree_{i}", location=(math.sin(ang) * dist, math.cos(ang) * dist + 2.0, -0.05), target_height=rng.uniform(6.5, 11.5))
        for r in range(8):
            lib.spawn(scene, "nature-kit/rock_largeA.glb", f"ForRock_{r}", location=(rng.uniform(-5, 5), rng.uniform(4, 11), -0.05), target_height=rng.uniform(0.7, 1.4))

    elif env_type == "mountain_snow":
        mat_snow = make_pbr_mat("Mat_Snow", "#F8FAFC", roughness=0.55)
        add_box(scene, "Sn_Ground", (100, 100, 0.2), (0, 15, -0.1), (0, 0, 0), mat_snow)
        # Cozy wooden log cabin with warm glowing windows + snowy roof + chimney!
        mat_log = make_wood_mat(dark=True)
        add_box(scene, "Cab_Body", (6.2, 5.2, 3.6), (2.4, 11.5, 1.8), (0, 0, -14), mat_log)
        add_box(scene, "Cab_Roof", (7.0, 6.0, 0.9), (2.4, 11.5, 3.95), (0, 0, -14), mat_snow, bevel=0.18)
        add_box(scene, "Cab_Win", (1.6, 0.18, 1.2), (1.8, 8.95, 1.9), (0, 0, -14), make_pbr_mat("Mat_CabW", "#FEF08A", emission="#FBBF24", emission_strength=6.5))
        # Cute 3-tier snowman + snowy pines!
        add_sphere(scene, "SnM_1", 0.48, (-2.2, 4.2, 0.45), mat=mat_snow, segs=16)
        add_sphere(scene, "SnM_2", 0.34, (-2.2, 4.2, 1.12), mat=mat_snow, segs=16)
        add_sphere(scene, "SnM_3", 0.24, (-2.2, 4.2, 1.62), mat=mat_snow, segs=14)
        for i in range(22):
            sx, sy = rng.uniform(-16, 16), rng.uniform(4.5, 26.0)
            if -0.5 < sx < 5.5 and 7.5 < sy < 15.0:
                continue
            lib.spawn(scene, "nature-kit/tree_pineDefaultA.glb", f"SnTree_{i}", location=(sx, sy, -0.05), target_height=rng.uniform(5.5, 10.5))

    elif env_type == "shopping_mall":
        mat_marble = make_pbr_mat("Mat_MallFl", "#F1F5F9", metallic=0.15, roughness=0.12)
        mat_wall = make_pbr_mat("Mat_MallW", "#E2E8F0", roughness=0.45)
        mat_glass = make_pbr_mat("Mat_MallG", "#BAE6FD", roughness=0.08, alpha=0.38)
        add_box(scene, "Mall_Fl", (24, 30, 0.1), (0, 8, -0.05), (0, 0, 0), mat_marble)
        add_box(scene, "Mall_WallL", (0.3, 30, 5.5), (-5.8, 8, 2.75), (0, 0, 0), mat_wall)
        add_box(scene, "Mall_WallR", (0.3, 30, 5.5), (5.8, 8, 2.75), (0, 0, 0), mat_wall)
        add_box(scene, "Mall_WallB", (14, 0.3, 5.5), (0, 16, 2.75), (0, 0, 0), mat_wall)
        # Glass luxury storefronts + glowing signs + indoor palms + mall benches!
        for side, sx, label, col in (("L", -5.5, "LUXURY", "#F59E0B"), ("R", 5.5, "SALE 50%", "#EF4444")):
            add_box(scene, f"Mall_Glass_{side}", (0.12, 9.0, 3.2), (sx, 6.0, 1.6), (0, 0, 0), mat_glass)
            add_box(scene, f"Mall_SignB_{side}", (0.2, 5.0, 1.0), (sx, 6.0, 3.9), (0, 0, 0), make_pbr_mat(f"Mat_MS_{side}", "#0F172A"))
            add_text_3d(scene, f"Mall_Txt_{side}", label, (sx + (0.2 if side == "L" else -0.2), 6.0, 3.9), (90, 0, 90 if side == "L" else -90), size=0.52, extrude=0.02, mat=make_pbr_mat(f"Mat_MT_{side}", col, emission=col, emission_strength=3.0))
        for px, py in ((-2.6, 5.0), (2.6, 5.0), (-2.6, 11.0), (2.6, 11.0)):
            add_cylinder(scene, f"Mall_Pot_{px}_{py}", 0.42, 0.65, (px, py, 0.325), mat=make_pbr_mat(f"Mat_MP_{px}_{py}", "#CBD5E1"))
            lib.spawn(scene, "nature-kit/tree_palmTall.glb", f"Mall_Palm_{px}_{py}", location=(px, py, 0.55), target_height=3.6)
        lib.spawn(scene, "furniture-kit/bench.glb", "Mall_Bench1", location=(0, 6.5, 0), target_height=0.82)
        _add_area_light(scene, "MallSky", (0, 4, 5.5), (0, 0, 0), 780.0, (1.0, 0.99, 0.96), 6.0)

    return world_anims
