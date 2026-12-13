#!/bin/bash
# One-shot environment build: sources -> textures -> kitchen.blend/glb (then bake with bake_lightmaps.py).
#   bash tools/blender/kitchen_make.sh [--bake quick|mid|full]
set -e
cd "$(dirname "$0")/../.."
python3 tools/fetch_assets.py
python3 tools/blender/kitchen_textures.py
for t in tools/blender/tex_*.py; do [ -f "$t" ] && python3 "$t"; done
blender -b -P tools/blender/kitchen_build.py
node tools/.optimize_engine.mjs assets/build/kitchen.glb assets/models/kitchen.glb --tex 1024 --hero 2048 --hero-match "butcher|brick|walnut|floor" 2>/dev/null || cp assets/build/kitchen.glb assets/models/kitchen.glb  # engine's tools/optimize.mjs (git show origin/claude/kitchen-engine:tools/optimize.mjs > tools/.optimize_engine.mjs)
case "$2" in
  quick) blender -b assets/build/kitchen.blend -P tools/blender/bake_lightmaps.py -- --quick ;;
  mid) blender -b assets/build/kitchen.blend -P tools/blender/bake_lightmaps.py -- --mid ;;
  full) blender -b assets/build/kitchen.blend -P tools/blender/bake_lightmaps.py -- ;;
esac
[ -n "$2" ] && blender -b -P tools/blender/bake_encode.py   # EXR -> 8-bit sqrt WebP + manifest
blender -b assets/build/kitchen.blend -P tools/blender/bake_window_reflection.py
blender -b assets/build/kitchen.blend -P tools/blender/kitchen_verify.py   # sockets on their surfaces (§23a)
