// Convert review PNGs to ~1600px JPEG (q85) for docs/shots/animation/.  node tools/web/anim_jpeg.mjs in.png out.jpg [width]
import { createRequire } from "node:module";
const require = createRequire(new URL("../package.json", import.meta.url));
const sharp = require("sharp");
const [, , src, dst, w = 1600] = process.argv;
await sharp(src).resize({ width: Number(w), withoutEnlargement: true }).jpeg({ quality: 85, mozjpeg: true }).toFile(dst);
