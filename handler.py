import base64
import concurrent.futures
import functools
import http.server
import json
import math
import os
import shutil
import socketserver
import subprocess
import tempfile
import threading
import time
import runpod


def _start_static_server(directory: str):
    handler_cls = functools.partial(http.server.SimpleHTTPRequestHandler, directory=directory)

    class _QuietTCP(socketserver.TCPServer):
        allow_reuse_address = True
        def log_message(self, *args): pass

    httpd = _QuietTCP(("127.0.0.1", 0), handler_cls)
    port = httpd.server_address[1]
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd, port


def _handle_webgl_3dcg(inp: dict, t0: float) -> dict:
    """Run hardware-accelerated multi-worker Playwright WebGL 3DCG renderer isolated from RunPod's asyncio loop."""
    with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
        return pool.submit(_handle_webgl_3dcg_thread, inp, t0).result()


def _detect_best_webgl_backend(port: int, width: int, height: int) -> tuple[str, list[str], str]:
    """Probe NVIDIA hardware GPU WebGL backends first; only accept SwiftShader if no GPU backend exposes NVIDIA."""
    from playwright.sync_api import sync_playwright

    candidates = [
        ("nvidia_gl_egl", ["--use-gl=angle", "--use-angle=gl-egl", "--use-cmd-decoder=passthrough", "--enable-gpu-rasterization", "--enable-webgl", "--ignore-gpu-blocklist"]),
        ("nvidia_vulkan", ["--use-gl=angle", "--use-angle=vulkan", "--enable-features=Vulkan", "--enable-gpu-rasterization", "--enable-webgl", "--ignore-gpu-blocklist"]),
        ("nvidia_egl",    ["--use-gl=egl", "--enable-gpu-rasterization", "--enable-webgl", "--ignore-gpu-blocklist"]),
        ("swiftshader_cpu", ["--use-gl=angle", "--use-angle=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"]),
    ]
    fallback = None
    with sync_playwright() as p:
        for b_name, b_flags in candidates:
            br = None
            try:
                br = p.chromium.launch(
                    headless=True,
                    args=["--no-sandbox", "--disable-dev-shm-usage", "--disable-setuid-sandbox", *b_flags],
                )
                pg = br.new_page(viewport={"width": width, "height": height}, device_scale_factor=1)
                pg.goto(f"http://127.0.0.1:{port}/index.html", wait_until="domcontentloaded", timeout=45000)
                pg.wait_for_function(
                    "() => (window.__hf && window.__hf.buildReady && window.__hf.buildReady.main) || window.__READY__ === true",
                    timeout=45000,
                )
                pg.evaluate("async () => { if (window.__hf && window.__hf.buildReady && window.__hf.buildReady.main) await window.__hf.buildReady.main; }")
                gl_info = str(pg.evaluate("""() => {
                    const c = document.getElementById('c3d');
                    if (!c) return 'no-canvas';
                    const gl = c.getContext('webgl2') || c.getContext('webgl');
                    if (!gl) return 'no-gl';
                    const ext = gl.getExtension('WEBGL_debug_renderer_info');
                    return ext ? gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER);
                }""") or "")
                br.close()
                if gl_info and gl_info not in ("no-canvas", "no-gl"):
                    low = gl_info.lower()
                    if any(k in low for k in ("nvidia", "rtx", "geforce", "ada", "quadro", "tesla")):
                        return b_name, b_flags, gl_info
                    if fallback is None:
                        fallback = (b_name, b_flags, gl_info)
            except Exception:
                try:
                    if br:
                        br.close()
                except Exception:
                    pass
    if fallback:
        return fallback
    raise RuntimeError("No WebGL backend worked in Chromium")


def _handle_webgl_3dcg_thread(inp: dict, t0: float) -> dict:
    """Parallel multi-worker GPU WebGL 3DCG renderer (Ormuz + Marianas engine) on RTX 4090."""
    from playwright.sync_api import sync_playwright

    shm_base = "/dev/shm" if os.path.isdir("/dev/shm") else None
    work_dir = tempfile.mkdtemp(prefix="fc_webgl_")
    frames_dir = tempfile.mkdtemp(prefix="fc_wframes_", dir=shm_base)
    httpd = None
    try:
        assets_dir = os.path.join(work_dir, "assets")
        os.makedirs(os.path.join(assets_dir, "textures"), exist_ok=True)

        baked = "/app/web3d_assets"
        for sub in ("vendor", "glb"):
            src_sub = os.path.join(baked, sub)
            if os.path.isdir(src_sub):
                os.symlink(src_sub, os.path.join(assets_dir, sub))
        wn_src = os.path.join(baked, "textures", "waternormals.jpg")
        if os.path.isfile(wn_src):
            os.symlink(wn_src, os.path.join(assets_dir, "textures", "waternormals.jpg"))

        for rel_path, b64_data in (inp.get("extra_files") or {}).items():
            safe_rel = rel_path.lstrip("/").replace("..", "")
            dst = os.path.join(work_dir, safe_rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            with open(dst, "wb") as f:
                f.write(base64.b64decode(b64_data))

        html_src = inp.get("html") or ""
        if inp.get("html_b64"):
            html_src = base64.b64decode(inp["html_b64"]).decode("utf-8")
        if not html_src:
            return {"ok": False, "error": "Missing html or html_b64", "gpu": _gpu_name()}
        with open(os.path.join(work_dir, "index.html"), "w", encoding="utf-8") as f:
            f.write(html_src)

        width = int(inp.get("width", 1920))
        height = int(inp.get("height", 1080))
        fps = int(inp.get("fps", 30))
        crf = int(inp.get("crf", 18))
        start_s = float(inp.get("start_s", 0.0))
        duration_s = float(inp.get("duration_s", 30.0))
        maxrate = str(inp.get("maxrate", "3800k"))
        n_frames = max(1, int(math.ceil(duration_s * fps)))

        httpd, port = _start_static_server(work_dir)
        used_backend, b_flags, webgl_renderer = _detect_best_webgl_backend(port, width, height)

        # Spawn up to 4 parallel Chromium GPU workers inside the RTX 4090 container!
        n_workers = 1 if n_frames < 12 else min(4, max(2, (os.cpu_count() or 4) // 2))
        chunk = (n_frames + n_workers - 1) // n_workers
        ranges = [(w * chunk, min(n_frames, (w + 1) * chunk)) for w in range(n_workers) if w * chunk < n_frames]

        def _capture_slice(rng: tuple[int, int]) -> None:
            i0, i1 = rng
            with sync_playwright() as p:
                br = p.chromium.launch(
                    headless=True,
                    args=["--no-sandbox", "--disable-dev-shm-usage", "--disable-setuid-sandbox", *b_flags],
                )
                try:
                    pg = br.new_page(viewport={"width": width, "height": height}, device_scale_factor=1)
                    pg.goto(f"http://127.0.0.1:{port}/index.html", wait_until="domcontentloaded", timeout=60000)
                    pg.wait_for_function(
                        "() => (window.__hf && window.__hf.buildReady && window.__hf.buildReady.main) || window.__READY__ === true",
                        timeout=60000,
                    )
                    pg.evaluate("async () => { if (window.__hf && window.__hf.buildReady && window.__hf.buildReady.main) await window.__hf.buildReady.main; }")
                    for i in range(i0, i1):
                        ts = start_s + (i / float(fps))
                        pg.evaluate("(t) => { if (window.__hf && window.__hf.seek) window.__hf.seek(t); else if (window.__renderAt) window.__renderAt(t); }", ts)
                        pg.screenshot(path=os.path.join(frames_dir, f"f_{i:05d}.jpg"), type="jpeg", quality=91)
                finally:
                    br.close()

        t_cap = time.time()
        with concurrent.futures.ThreadPoolExecutor(max_workers=len(ranges)) as pool:
            list(pool.map(_capture_slice, ranges))
        cap_s = max(0.01, time.time() - t_cap)

        out_mp4 = os.path.join(work_dir, "render.mp4")
        ff_cmd = [
            "ffmpeg", "-y",
            "-framerate", str(fps),
            "-i", os.path.join(frames_dir, "f_%05d.jpg"),
            "-c:v", "libx264", "-preset", "fast", "-crf", str(crf),
            "-maxrate", maxrate, "-bufsize", "7600k",
            "-pix_fmt", "yuv420p", "-movflags", "+faststart",
            out_mp4,
        ]
        ff = subprocess.run(ff_cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=180)
        if ff.returncode != 0 or not os.path.isfile(out_mp4):
            return {"ok": False, "error": f"FFmpeg encode failed: {(ff.stdout or '')[-500:]}", "gpu": _gpu_name()}

        with open(out_mp4, "rb") as f:
            mp4_bytes = f.read()

        return {
            "ok": True,
            "mode": "webgl_3dcg",
            "video_b64": base64.b64encode(mp4_bytes).decode("ascii"),
            "video_bytes": len(mp4_bytes),
            "frames": n_frames,
            "workers": len(ranges),
            "fps_avg": round(n_frames / cap_s, 2),
            "gl_backend": used_backend,
            "webgl_renderer": webgl_renderer,
            "gpu": _gpu_name(),
            "elapsed_s": round(time.time() - t0, 2),
        }
    except Exception as exc:
        return {"ok": False, "error": str(exc), "gpu": _gpu_name()}
    finally:
        if httpd:
            try:
                httpd.shutdown()
            except Exception:
                pass
        shutil.rmtree(frames_dir, ignore_errors=True)
        shutil.rmtree(work_dir, ignore_errors=True)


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
            "worker_version": "v4.2-gpu-webgl-turbo",
            "gpu": _gpu_name(),
            "assets_dir": os.environ.get("ASSETS_DIR", "/app/assets/3d_packs"),
            "webgl_3dcg_ready": os.path.isdir("/app/web3d_assets"),
        }

    if inp.get("mode") == "webgl_3dcg":
        return _handle_webgl_3dcg(inp, t0)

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
