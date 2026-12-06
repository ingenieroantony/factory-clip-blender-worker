import io
import json
import os
import urllib.request
import zipfile

BASE = os.environ.get("ASSETS_DIR", "/app/assets/3d_packs")
os.makedirs(BASE, exist_ok=True)

KITS = [
    "car-kit",
    "nature-kit",
    "city-kit-roads",
    "city-kit-suburban",
    "city-kit-commercial",
    "furniture-kit",
    "city-kit-industrial",
    "space-kit",
    "food-kit",
    "survival-kit",
    "building-kit",
    "retro-urban-kit",
]


def main():
    total_glb = 0
    for kit in KITS:
        out_dir = os.path.join(BASE, kit)
        os.makedirs(out_dir, exist_ok=True)
        dl_id = f"assets/{kit}".encode().hex()
        try:
            req = urllib.request.Request(
                f"https://kenney.nl/download-link/{dl_id}",
                headers={"User-Agent": "Mozilla/5.0", "Referer": f"https://kenney.nl/assets/{kit}"},
            )
            info = json.loads(urllib.request.urlopen(req, timeout=30).read().decode())
            zurl = info["url"]
            zreq = urllib.request.Request(
                zurl,
                headers={"User-Agent": "Mozilla/5.0", "Referer": f"https://kenney.nl/assets/{kit}"},
            )
            zbytes = urllib.request.urlopen(zreq, timeout=90).read()
            zf = zipfile.ZipFile(io.BytesIO(zbytes))
            glb_count = 0
            tex_count = 0
            for name in zf.namelist():
                low = name.lower()
                if "glb format/" in low or (low.endswith(".glb") and "fbx" not in low and "obj" not in low):
                    if low.endswith(".glb"):
                        bn = os.path.basename(name)
                        with open(os.path.join(out_dir, bn), "wb") as f:
                            f.write(zf.read(name))
                        glb_count += 1
                    elif low.endswith(".png") and "textures/" in low:
                        td = os.path.join(out_dir, "Textures")
                        os.makedirs(td, exist_ok=True)
                        bn = os.path.basename(name)
                        with open(os.path.join(td, bn), "wb") as f:
                            f.write(zf.read(name))
                        tex_count += 1
            total_glb += glb_count
            print(f"[ASSETS] {kit}: {glb_count} glb, {tex_count} textures", flush=True)
        except Exception as e:
            print(f"[ASSETS WARN] {kit}: {e}", flush=True)
    print(f"[ASSETS] TOTAL GLB READY: {total_glb}", flush=True)


if __name__ == "__main__":
    main()
