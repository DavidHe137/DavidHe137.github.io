#!/bin/bash
# Web delivery of kitchen.glb (environment track):
#   assets/models/kitchen.glb       WebP textures (768 px, 2K hero: butcher block + window brick), meshopt  -> download size
#   assets/models/kitchen.ktx2.glb  KTX2/Basis (ETC1S colour/ORM, UASTC normals), meshopt                  -> GPU memory
# Needs: tools/.optimize_engine.mjs (= origin/claude/kitchen-engine:tools/optimize.mjs) and KTX-Software 4.4.2 (toktx) on PATH:
#   mkdir -p /opt/ktx && curl -sL https://github.com/KhronosGroup/KTX-Software/releases/download/v4.4.2/KTX-Software-4.4.2-Linux-x86_64.tar.bz2 | tar xj -C /opt/ktx
set -e
cd "$(dirname "$0")/../.."
K=/opt/ktx/KTX-Software-4.4.2-Linux-x86_64; export PATH=$K/bin:$PATH LD_LIBRARY_PATH=$K/lib:$LD_LIBRARY_PATH
OPT="--tex 768 --hero 2048 --hero-match butcher|window_brick_col"
node tools/.optimize_engine.mjs assets/build/kitchen.glb assets/models/kitchen.glb --quality 80 $OPT
(cd tools && node blender/bake_decode.mjs ../assets/build/kitchen.glb)            # webp -> png so toktx can read them
node tools/.optimize_engine.mjs assets/build/kitchen.plain.glb assets/build/kitchen.resized.glb --no-webp --no-meshopt $OPT
cd tools
npx gltf-transform etc1s ../assets/build/kitchen.resized.glb ../assets/build/kitchen.u.glb --slots "normalTexture" --quality 255 --rdo-threshold 1.25
npx gltf-transform etc1s ../assets/build/kitchen.u.glb ../assets/build/kitchen.k.glb --slots "{baseColorTexture,metallicRoughnessTexture,occlusionTexture,emissiveTexture,sheenColorTexture}" --quality 160
npx gltf-transform quantize ../assets/build/kitchen.k.glb ../assets/build/kitchen.q.glb --quantize-position 16
npx gltf-transform meshopt ../assets/build/kitchen.q.glb ../assets/models/kitchen.ktx2.glb --level medium
ls -la ../assets/models/kitchen*.glb
