#!/bin/bash
# One-shot environment build: sources -> textures -> kitchen.blend/glb (then bake with bake_lightmaps.py).
#   bash tools/blender/kitchen_make.sh [--bake quick|mid|full]
set -e
cd "$(dirname "$0")/../.."
python3 tools/fetch_assets.py
python3 tools/blender/kitchen_textures.py
for t in tools/blender/tex_*.py; do [ -f "$t" ] && python3 "$t"; done
blender -b -P tools/blender/kitchen_build.py
cp assets/build/kitchen.glb assets/models/kitchen.glb
case "$2" in
  quick) blender -b assets/build/kitchen.blend -P tools/blender/bake_lightmaps.py -- --quick ;;
  mid) blender -b assets/build/kitchen.blend -P tools/blender/bake_lightmaps.py -- --mid ;;
  full) blender -b assets/build/kitchen.blend -P tools/blender/bake_lightmaps.py -- ;;
esac
blender -b assets/build/kitchen.blend -P tools/blender/bake_window_reflection.py
