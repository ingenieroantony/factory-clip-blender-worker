"""15 Calibrated Cinema Camera Presets (Zero Cut-Off Heads, Top-Channel Storytelling Rhythm).

Instead of letting an LLM guess raw [x, y, z] coordinates that break framing, storyboards
can reference any tested preset name (`camera.preset`) with optional target override!
"""

CAMERA_PRESETS = {
    # 1. Inside enclosed car cabin looking across at driver (Dale signature opening!)
    "driver_hero_3q": {
        "start_pos": [0.52, 0.42, 1.34],
        "end_pos": [0.42, 0.36, 1.32],
        "start_target": [-0.38, -0.14, 1.18],
        "end_target": [-0.36, -0.06, 1.18],
        "lens_mm": 24,
    },
    # 2. First-person POV from driver's seat looking over glowing gauges through windshield
    "victim_pov_windshield": {
        "start_pos": [-0.30, -0.26, 1.36],
        "end_pos": [-0.26, -0.12, 1.36],
        "start_target": [-0.3, 7.5, 1.15],
        "end_target": [-0.6, 6.2, 1.15],
        "lens_mm": 26,
    },
    # 3. Dynamic side-tracking highway crash shot (frames both cars colliding cleanly!)
    "crash_side_action": {
        "start_pos": [6.2, 0.5, 2.35],
        "end_pos": [5.2, 4.2, 2.05],
        "start_target": [0.0, 2.8, 1.0],
        "end_target": [0.0, 5.4, 1.05],
        "lens_mm": 28,
        "impact_shake_p": 0.52,
    },
    # 4. Dramatic crash-zoom straight onto a shocked/talking character face!
    "shock_crash_zoom": {
        "start_pos": [0.1, -4.4, 1.55],
        "end_pos": [0.05, -2.0, 1.58],
        "start_target": [0.0, 0.0, 1.48],
        "end_target": [0.0, 0.0, 1.56],
        "lens_mm": 38,
        "dof_fstop": 2.4,
    },
    # 5. Tense Dutch-angle (tilted 9 deg) for crime, scams, twists & drama!
    "dutch_tension": {
        "start_pos": [2.2, -4.6, 1.55],
        "end_pos": [1.5, -3.5, 1.60],
        "start_target": [0.0, 0.6, 1.30],
        "end_target": [0.0, 0.6, 1.35],
        "lens_mm": 30,
        "roll_deg": 9.0,
    },
    # 6. Heroic low-angle push-in (financial success, cash mountain, boss reveal)
    "hero_low_angle": {
        "start_pos": [0.0, -4.5, 1.15],
        "end_pos": [0.0, -3.0, 1.45],
        "start_target": [0.0, 2.5, 1.95],
        "end_target": [0.0, 2.5, 2.10],
        "lens_mm": 26,
    },
    # 7. Courtroom judge & defendant wide cinematic dolly
    "court_judge_angle": {
        "start_pos": [1.4, -3.2, 1.95],
        "end_pos": [0.4, -1.8, 1.85],
        "start_target": [0.0, 3.0, 1.55],
        "end_target": [0.0, 3.0, 1.65],
        "lens_mm": 28,
        "dof_fstop": 3.2,
    },
    # 8. Bank vault dramatic reveal dolly-in
    "vault_reveal": {
        "start_pos": [1.8, -4.2, 2.1],
        "end_pos": [-1.2, -2.8, 1.95],
        "start_target": [0.0, 3.6, 1.75],
        "end_target": [0.0, 3.6, 1.85],
        "lens_mm": 26,
    },
    # 9. Prison cell moody shot looking through foreground metal bars!
    "prison_bars_dolly": {
        "start_pos": [0.4, -3.4, 1.65],
        "end_pos": [-0.3, -2.5, 1.58],
        "start_target": [0.0, 1.5, 1.35],
        "end_target": [0.0, 1.5, 1.38],
        "lens_mm": 30,
        "dof_fstop": 2.8,
    },
    # 10. Hospital ER medium clean push-in (frames Doctor + ECG Monitor + Grounded Bed!)
    "hospital_wide": {
        "start_pos": [1.4, -3.2, 1.85],
        "end_pos": [0.8, -2.3, 1.75],
        "start_target": [-0.4, 2.0, 1.25],
        "end_target": [-0.4, 2.0, 1.30],
        "lens_mm": 26,
    },
    # 11. Executive NYC skyscraper office dolly
    "office_exec_dolly": {
        "start_pos": [0.15, -3.55, 1.70],
        "end_pos": [0.15, -2.75, 1.62],
        "start_target": [0.1, 0.0, 1.32],
        "end_target": [0.1, 0.0, 1.36],
        "lens_mm": 28,
        "dof_fstop": 3.2,
    },
    # 12. Pool night medium framing stickman + rubber duck cleanly
    "pool_medium": {
        "start_pos": [0.22, -3.7, 1.78],
        "end_pos": [0.18, -3.0, 1.70],
        "start_target": [0.18, -0.2, 1.15],
        "end_target": [0.18, -0.2, 1.18],
        "lens_mm": 28,
        "dof_fstop": 2.8,
    },
    # 13. Capital Mindset / Finance 3D orbital push-in
    "finance_hero_orbit": {
        "start_pos": [2.4, -7.2, 3.2],
        "end_pos": [-1.8, -5.8, 2.8],
        "start_target": [0.0, 2.4, 2.2],
        "end_target": [0.0, 2.4, 2.4],
        "lens_mm": 28,
        "dof_fstop": 2.8,
    },
    # 14. Science / Anatomy / Space orbital showcase
    "science_orbit": {
        "start_pos": [2.6, -5.2, 2.3],
        "end_pos": [-2.2, -4.4, 2.1],
        "start_target": [0.0, 0.0, 1.8],
        "end_target": [0.0, 0.0, 1.85],
        "lens_mm": 34,
        "dof_fstop": 2.6,
    },
    # 15. Top-down 3D diagram view (traffic / strategy / explanation)
    "top_down_diagram": {
        "start_pos": [0.0, -2.0, 21.0],
        "end_pos": [0.0, 6.0, 18.0],
        "start_target": [0.0, 5.0, 0.5],
        "end_target": [0.0, 10.0, 0.5],
        "lens_mm": 30,
    },
}


def resolve_camera_cfg(cam_cfg):
    out = dict(cam_cfg or {})
    preset = out.get("preset")
    if preset and preset in CAMERA_PRESETS:
        base = dict(CAMERA_PRESETS[preset])
        base.update(out)
        return base
    return out
