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

## Round 3: where the default view's time goes now (SwiftShader, 960x600, synced per pass)

| pass / group | default ms | wide ms |
|---|---:|---:|
| full frame (synced mean) | 320 | 413 |
| scene, no glass, MSAA 4x | 184 | 219 |
| ... of which MSAA (vs no MSAA) | 48 | 87 |
| ... room (baked kitchen) | 73 | 94 |
| ... batched props (gpu_batches) | 40 | 53 |
| ... rats | 21 | 30 |
| ... steam | ~0 | 25 |
| ... posters / other transparents | 7 / 7.5 | 6 / 18 |
| ... clear + resolve floor | 13 | 15 |
| rain glass | 65 | 123 |
| uber pass (tilt-shift ~40, AgX + LUT ~10, copy floor 10) | 68 | 80 |
| sky (every 2nd frame) | 32 | 46 |
| mip chain / bloom quarter-res | 4 / 3 | 4 / 3 |

Done this round: anisotropy 4 -> 2 (look diff <= 0.09% of pixels over 4/255), one NaN guard on the tilt-shift average.
Half-res steam does not pay at default (steam ~0 ms there).

MSAA 4x -> 2x: SwiftShader only offers 4 samples, so 2x was emulated (jittered 2- vs 4-sample supersampling, run
through the real post). `msaa/*_edges_3x.jpg` (3x zoom: no AA | 2 samples | 4 samples | real MSAA 4x): 2 samples leave
visible 2-level steps on near-vertical high-contrast edges (window mullions, frame, lamp rim). Kept at 4x. (Real 4x
leaves the window glass's own edge unsmoothed, since the glass writes gl_FragDepth / masks itself: a separate issue.)

Left, each with a look cost: MSAA 2x (~half of 48..87 ms on a real GPU, visible steps), tilt-shift at integer lod
(-30 ms, grain/banding in the blur), sky at 20 Hz (-5 ms avg, steppier rain streaks), high maxDpr 1.25 -> 1.0 (-36%
pixels, softer on retina). dynres already trades resolution for speed on slow GPUs.
