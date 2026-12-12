#!/bin/sh
# Data-unit verification shots: top-down plots + grey massing renders -> docs/shots/skyline/data/*.jpg
set -e
cd "$(dirname "$0")/../.."
python3 tools/skyline/plot_topdown.py
python3 tools/skyline/plot_topdown.py --near --out docs/shots/skyline/data/topdown_near.jpg
mkdir -p .shots
for c in window wide default out tele left right top; do
  node tools/shoot.mjs "/tools/skyline/massing.html?cam=$c" .shots/massing_$c.png --w 1600 --h 1000 --wait 300 > /dev/null
  python3 -c "from PIL import Image; Image.open('.shots/massing_$c.png').convert('RGB').save('docs/shots/skyline/data/massing_$c.jpg', quality=85)"
done
ls -la docs/shots/skyline/data
