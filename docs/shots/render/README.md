# Lean render: GPU cost cut (2026-12-16)

GPU-work proxy: SwiftShader (CPU rasteriser, time ~ pixel/vertex work), `node tools/render_bench.mjs --reps 2`:
960x600, `?nointro=1&dynres=0&quality=high`, median of 12 rAF frame deltas 2.5 s after ready (rAF deltas are
quantised to 16.7 ms). Before = main b11bea9.

| bookmark | before ms | after ms | change |
|---|---:|---:|---:|
| default | 433 | 350 | -19% |
| wide    | 600 | 467 | -22% |
| counter | 433 | 350 | -19% |
| chef    | 333 | 300 | -10% |
| posters | 333 | 267 | -20% |
| window  | 1183 | 950 | -20% |
| glass   | 867 | 667 | -23% |

Shader programs: 29 -> 29 (sky-copy program gone, bloom program added). Draw calls unchanged (+1 quarter-res pass).

What changed
- LeanPost: the full-screen sky copy into the scene target is gone: the far city is only visible through the window
  glass, which samples skyRT itself and writes opaque colour (pixel-identical). `?skycopy=1` restores it.
- Bloom: the 4 coarse-mip trilinear taps per full-res pixel are summed once at quarter res (mip-2 size); the uber pass
  reads one bilinear tap (uber 108 -> ~75 ms at wide).
- rain.js (window glass, the largest single cost at the window framings): exact early-outs only. Bead layers whose
  biggest drop is under a pixel are skipped (consider() fades those to m = 0), per-drop radius/reach bounds before the
  cluster noise, clearAt and nearBig work, and the 10-tap light-pinpoint gather fetches only the taps whose pinpoint
  covers the pixel. Glass alone: wide 177 -> 120 ms, window 531 -> 417 ms.
- quality high: anisotropy 8 -> 4 (scene pass -12..15 ms).
- dynres (main.js): time.realDt is capped at 100 ms, so under 10 fps no frame ever fed the old average and the scale
  never dropped (verified: main stays at scale 1.0 forever in SwiftShader). Now a wall-clock window checked every
  0.5 s (or 3 frames past 1.2 s) from the start, stepping toward scale*sqrt(16.7/avg), at most 0.25 per step:
  1.0 -> 0.75 -> 0.6 within ~4.5 s at 2.5 fps. Up-steps keep the old slow, sticky rule.

Look check: `*_before_after.jpg` here (before | after | |diff| x8), shots at 1200x750, t=30, `noiseframe=7` (pins the
dither / tilt-shift tap rotation, which otherwise depends on how many frames ran before the capture).
Full-res diff stats (0-255):

```
chef.png           mean 0.002  p99.9   1.0  max   8  >4:  0.00%  >16:  0.00%  lum 106.87->106.87
counter.png        mean 0.006  p99.9   1.0  max  42  >4:  0.02%  >16:  0.00%  lum 117.34->117.34
default.png        mean 0.007  p99.9   2.0  max  15  >4:  0.04%  >16:  0.00%  lum 96.23->96.24
diorama_front.png  mean 0.007  p99.9   2.0  max  30  >4:  0.05%  >16:  0.00%  lum 94.89->94.90
glass.png          mean 0.001  p99.9   1.0  max   4  >4:  0.00%  >16:  0.00%  lum 66.25->66.25
lookout.png        mean 0.009  p99.9   2.0  max  36  >4:  0.05%  >16:  0.00%  lum 112.87->112.87
posters.png        mean 0.005  p99.9   1.0  max  26  >4:  0.01%  >16:  0.00%  lum 130.60->130.60
wide.png           mean 0.011  p99.9   2.0  max  26  >4:  0.05%  >16:  0.00%  lum 78.55->78.55
window.png         mean 0.003  p99.9   1.0  max  10  >4:  0.01%  >16:  0.00%  lum 82.28->82.28
```
The residue is isolated pixels from the bloom resample (bilinear from the quarter-res sum instead of per-pixel mips 3..5)
and anisotropy 4 on grazing textures.

Considered, not done (visible or not measurable here): MSAA 4x -> off/2x (-65..100 ms here, but visible aliasing; 2x
costs the same as 4x in SwiftShader), RGBA16F -> R11G11B10F (no gain in SwiftShader; 5-bit blue mantissa risks banding
in the night sky), tilt-shift at integer lod (-30 ms, but grain/banding in the blur), sky scissor to the window
(drops refract from far outside it), no gl_FragDepth on the glass (it is what masks clear glass to where nothing is
behind it: visible), steam (src/world/props.js fx_steam: 308 ms of the window framing's scene pass, ~90% of it the
two 5-octave 3D fbm per fragment; exact early-outs gained nothing, cheaper noise would change the plume).
