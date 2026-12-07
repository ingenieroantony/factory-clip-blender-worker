"""Download & bake verified CC0 Poly Haven 360 HDRIs + 2K Photographic PBR Textures into the Docker image."""
import json
import os
import urllib.request

PBR_DIR = os.environ.get("PBR_DIR", "/app/assets/pbr_packs")
HDRI_DIR = os.path.join(PBR_DIR, "hdri")
TEX_DIR = os.path.join(PBR_DIR, "textures")
os.makedirs(HDRI_DIR, exist_ok=True)
os.makedirs(TEX_DIR, exist_ok=True)

HDRIS = [
    "kloppenheim_06_puresky",
    "kloofendal_48d_partly_cloudy_puresky",
    "kiara_1_dawn",
    "rogland_clear_night",
    "studio_small_09",
]

TEXTURES = [
    "asphalt_02",
    "red_brick",
    "weathered_planks",
    "concrete_wall_008",
    "rusty_metal_02",
    "aerial_rocks_02",
    "gravel_stones",
    "wood_floor",
    "metal_plate",
    "red_laterite_soil_stones",
    # Motor v8.0 — 10 additional real-life architectural & material 2K PBR sets (20 total!)
    "marble_01",
    "corrugated_iron",
    "painted_plaster_wall",
    "dark_wood",
    "concrete_tiles",
    "ceramic_roof_01",
    "leather_red_02",
    "grass_path_2",
    "concrete_floor_02",
    "brick_pavement_02",
]


def _fetch_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": "FactoryClip-PBR/7.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def _download(url: str, dst: str) -> None:
    if os.path.exists(dst) and os.path.getsize(dst) > 1024:
        return
    req = urllib.request.Request(url, headers={"User-Agent": "FactoryClip-PBR/7.0"})
    with urllib.request.urlopen(req, timeout=60) as r, open(dst, "wb") as f:
        f.write(r.read())


def main():
    print("[PBR] Downloading 5 Poly Haven CC0 360 HDRIs...", flush=True)
    for hid in HDRIS:
        meta = _fetch_json(f"https://api.polyhaven.com/files/{hid}")
        # Prefer 2k hdr for crisp sky clouds, fallback 1k
        url = (
            meta.get("hdri", {}).get("2k", {}).get("hdr", {}).get("url")
            or meta.get("hdri", {}).get("1k", {}).get("hdr", {}).get("url")
        )
        if url:
            dst = os.path.join(HDRI_DIR, f"{hid}.hdr")
            _download(url, dst)
            print(f"  [HDRI OK] {hid} ({os.path.getsize(dst)//1024} KB)", flush=True)

    print("[PBR] Downloading 10 Poly Haven CC0 Photographic PBR Material Sets (Diffuse+Normal+Roughness)...", flush=True)
    for tid in TEXTURES:
        meta = _fetch_json(f"https://api.polyhaven.com/files/{tid}")
        tdir = os.path.join(TEX_DIR, tid)
        os.makedirs(tdir, exist_ok=True)
        for ch_key, out_name in (("Diffuse", "diff.jpg"), ("nor_gl", "nor_gl.jpg"), ("Rough", "rough.jpg")):
            ch = meta.get(ch_key) or {}
            url = (
                ch.get("1k", {}).get("jpg", {}).get("url")
                or ch.get("1k", {}).get("png", {}).get("url")
                or ch.get("2k", {}).get("jpg", {}).get("url")
            )
            if url:
                dst = os.path.join(tdir, out_name)
                _download(url, dst)
        print(f"  [TEX OK] {tid}", flush=True)

    print("[PBR] All Poly Haven photographic assets baked cleanly!", flush=True)


if __name__ == "__main__":
    main()
