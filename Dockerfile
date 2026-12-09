FROM nvidia/cuda:12.4.1-runtime-ubuntu22.04

ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONUNBUFFERED=1 \
    NVIDIA_DRIVER_CAPABILITIES=all \
    BLENDER_VERSION=4.5.9 \
    BLENDER_DIR=/opt/blender \
    ASSETS_DIR=/app/assets/3d_packs \
    PATH="/opt/blender:${PATH}"

RUN apt-get update && apt-get install -y --no-install-recommends \
    python3 python3-pip wget curl xz-utils ffmpeg ca-certificates \
    libx11-6 libxi6 libxxf86vm1 libxfixes3 libxrender1 libxkbcommon0 \
    libsm6 libice6 libgl1 libglvnd0 libegl1 libgles2 libglu1-mesa \
    libvulkan1 libglib2.0-0 libgomp1 libfontconfig1 fonts-dejavu-core \
    && rm -rf /var/lib/apt/lists/*

# Install Blender 4.5.9 LTS (Linux x64)
RUN wget -q "https://download.blender.org/release/Blender4.5/blender-${BLENDER_VERSION}-linux-x64.tar.xz" -O /tmp/blender.tar.xz \
    && mkdir -p "${BLENDER_DIR}" \
    && tar -xf /tmp/blender.tar.xz -C "${BLENDER_DIR}" --strip-components=1 \
    && rm -f /tmp/blender.tar.xz \
    && blender --version

WORKDIR /app

RUN pip3 install --no-cache-dir runpod==1.7.9 playwright==1.51.0 \
    && playwright install --with-deps chromium \
    && /opt/blender/4.5/python/bin/python3.11 -m pip install --no-cache-dir Pillow

# Download and bake all 12 Kenney CC0 3D GLB kits (~1,200+ models)
COPY download_assets.py /app/download_assets.py
RUN python3 /app/download_assets.py

# Download and bake Poly Haven CC0 360 HDRIs + 2K Photographic PBR Material Sets
COPY download_pbr_assets.py /app/download_pbr_assets.py
RUN python3 /app/download_pbr_assets.py

COPY mat_utils.py /app/mat_utils.py
COPY pbr_library.py /app/pbr_library.py
COPY puppet_2d_rig.py /app/puppet_2d_rig.py
COPY stickman_v2.py /app/stickman_v2.py
COPY detailed_cars.py /app/detailed_cars.py
COPY world_sets.py /app/world_sets.py
COPY world_sets_extra.py /app/world_sets_extra.py
COPY world_sets_v5.py /app/world_sets_v5.py
COPY world_sets_v72.py /app/world_sets_v72.py
COPY world_sets_v8.py /app/world_sets_v8.py
COPY world_sets_v81.py /app/world_sets_v81.py
COPY v8_visual_props.py /app/v8_visual_props.py
COPY camera_presets.py /app/camera_presets.py
COPY blender_director.py /app/blender_director.py
COPY web3d_assets /app/web3d_assets
COPY handler.py /app/handler.py

CMD ["python3", "-u", "/app/handler.py"]
