import base64
import json
import os
import shutil
import subprocess
import tempfile
import time
import runpod


def _gpu_name() -> str:
    try:
        out = subprocess.check_output(
            ["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"],
            text=True,
            timeout=5,
        ).strip()
        return out
    except Exception:
        return "unknown"


def handler(job):
    t0 = time.time()
    inp = job.get("input") or {}
    if inp.get("ping"):
        return {
            "ok": True,
            "pong": True,
            "worker_version": "v3.0-zero-bug",
            "gpu": _gpu_name(),
            "assets_dir": os.environ.get("ASSETS_DIR", "/app/assets/3d_packs"),
        }

    work_dir = tempfile.mkdtemp(prefix="fc_blender_")
    try:
        spec_path = os.path.join(work_dir, "spec.json")
        out_dir = os.path.join(work_dir, "out")
        os.makedirs(out_dir, exist_ok=True)
        with open(spec_path, "w", encoding="utf-8") as f:
            json.dump(inp, f)

        script_path = "/app/blender_director.py"
        if inp.get("custom_bpy_script"):
            script_path = os.path.join(work_dir, "custom_director.py")
            src_code = inp["custom_bpy_script"]
            if inp.get("custom_bpy_b64"):
                src_code = base64.b64decode(src_code).decode("utf-8")
            with open(script_path, "w", encoding="utf-8") as sf:
                sf.write(src_code)
            inp_copy = {k: v for k, v in inp.items() if k != "custom_bpy_script"}
            with open(spec_path, "w", encoding="utf-8") as f:
                json.dump(inp_copy, f)

        cmd = [
            "blender",
            "-b",
            "--factory-startup",
            "--python-exit-code",
            "1",
            "-P",
            script_path,
            "--",
            "--spec",
            spec_path,
            "--out",
            out_dir,
        ]
        proc = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            timeout=int(inp.get("timeout_s", 540)),
        )
        log_tail = "\n".join((proc.stdout or "").splitlines()[-45:])
        if proc.returncode != 0:
            return {
                "ok": False,
                "error": f"Blender exited with code {proc.returncode}",
                "gpu": _gpu_name(),
                "log_tail": log_tail,
            }

        meta_path = os.path.join(out_dir, "result.json")
        meta = {}
        if os.path.exists(meta_path):
            with open(meta_path, "r", encoding="utf-8") as f:
                meta = json.load(f)

        # Preview mode: return base64 PNG stills
        if inp.get("preview_only"):
            stills = []
            for fn in sorted(os.listdir(out_dir)):
                if fn.endswith(".png"):
                    with open(os.path.join(out_dir, fn), "rb") as f:
                        stills.append({
                            "name": fn,
                            "png_b64": base64.b64encode(f.read()).decode("ascii"),
                        })
            return {
                "ok": True,
                "preview_only": True,
                "stills": stills,
                "meta": meta,
                "gpu": _gpu_name(),
                "elapsed_s": round(time.time() - t0, 2),
                "log_tail": log_tail,
            }

        # Encode frames -> MP4 (H.264, yuv420p)
        fps = int(inp.get("fps", 24))
        crf = int(inp.get("crf", 19))
        frames_dir = os.path.join(out_dir, "frames")
        mp4_path = os.path.join(out_dir, "render.mp4")

        # Detect rendered frame extension (jpg or png)
        frame_ext = "jpg" if os.path.exists(os.path.join(frames_dir, "frame_00001.jpg")) else "png"
        ff_cmd = [
            "ffmpeg",
            "-y",
            "-framerate",
            str(fps),
            "-i",
            os.path.join(frames_dir, f"frame_%05d.{frame_ext}"),
            "-c:v",
            "libx264",
            "-preset",
            "medium",
            "-crf",
            str(crf),
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            mp4_path,
        ]
        ff = subprocess.run(ff_cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=180)
        if ff.returncode != 0 or not os.path.exists(mp4_path):
            return {
                "ok": False,
                "error": "FFmpeg encode failed",
                "ffmpeg_log": (ff.stdout or "")[-2000:],
                "gpu": _gpu_name(),
            }

        with open(mp4_path, "rb") as f:
            mp4_bytes = f.read()

        return {
            "ok": True,
            "video_b64": base64.b64encode(mp4_bytes).decode("ascii"),
            "video_bytes": len(mp4_bytes),
            "meta": meta,
            "gpu": _gpu_name(),
            "elapsed_s": round(time.time() - t0, 2),
        }
    except Exception as e:
        return {"ok": False, "error": str(e), "gpu": _gpu_name()}
    finally:
        shutil.rmtree(work_dir, ignore_errors=True)


if __name__ == "__main__":
    runpod.serverless.start({"handler": handler})
