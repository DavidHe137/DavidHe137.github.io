# Cooking FX contract (props track; SPEC §5, §7, §11, §18 Rule 0)

Owner: props track (`claude/kitchen-props`). Consumers: engine, animation/director.

## Files
- `src/world/fx.js`: `install(root, ctx)` → `{ api, update(dt, t), dispose() }`; `createFX(ctx)` for standalone use.
- `content/scene/fx.json`: the event → preset map, the presets, fallback anchor positions, and the ambient wok steam.
- `tools/web/props_fx.html`: look-dev page with a fake director that replays every event on a 6 s loop (`?cam=wok|pot|range|egg|board|scallion|sink|bowls|prep|wide&t=<s>&quality=&heat=&emit=<t0>&director=0&props=0`).

## Engine install (one line)
Put it in `src/main.js` after the characters block, so that `ctx.director` and `ctx.propsApi` are already set:
```js
await runHook(await tryImport("/src/world/fx.js"), scene, "fx");
```
`runHook` passes `ctx`. The module reads these fields from it, and every one is optional:

| ctx field | Use |
|---|---|
| `director` | the clip-event source (below). Without it, only the ambient steam and manual emits run. |
| `propsApi` (or `props` when that is the props api) | anchors: the `socket_*` and named nodes under `propsApi.object` |
| `sockets` | the kitchen sockets (name → Object3D), used as extra anchors |
| `camera` | depth-sorts the soft layer |
| `quality` | `"high"`, `"medium"` or `"low"` |
| `wokHeat` | initial ambient wok-steam level, 0..1 (default `fx.json` `ambient.wok.heat` = 1) |
| `fxConfig` / `fxConfigUrl` | override the presets |

The FX group (`fx_cooking`) is added to `root`, or to `ctx.scene` when `root` is not an Object3D. The engine's updater calls `update(dt, t)`, and it must run after `director.update`. `runHook` keeps push order, so installing after the director is enough.

## Time and determinism
- The module never simulates. Each frame it asks for `director.eventsBetween(rt − span, rt)`, where `rt = director.recipeTime` wrapped on `director.duration` (the wrap seam is queried as well). It evaluates every effect in closed form from `rt − event.t` and a seed hashed from `(rat, t, name)`. As a result, `?t=` frames and scrubbing are exact: the same t gives a pixel-identical frame. There is no `Math.random` and no state carried across frames.
- The ambient wok steam and manual emits use the engine `t` passed to `update(dt, t)`. Both are periodic or closed-form in t.
- While `director.dancing` is true, event effects are hidden, because recipe time pauses during a dance and particles would otherwise freeze mid-air. The ambient steam keeps going.
- Fallback when a director has `onEvent` but no `eventsBetween`: events are recorded as they fire. This path does **not** survive seeking, and it logs a warning.

## Events consumed (director → FX)
The director must expose the following:
- `eventsBetween(a, b)`, returning `{t, rat, clip, name, data}` with `a < t ≤ b` in recipe time
- `duration`
- `recipeTime` (or `time`)
- `schedule.segments[rat]`: `[{t0, t1, p: Vector3 | pos(t), yaw: number | yaw(t)}]`. This gives the rat's root position and facing at `e.t`. It is a pure function, so the result is memoised per event.
- `dancing` (optional)

If there are no segments, `e.pos` / `e.yaw` (as `onEvent` adds them) or the current `ratObjects[rat]` transform are used instead.

**Placement:** the hand point is `P + forward·reach + up·height`, where `forward = (sin yaw, 0, cos yaw)` and `reach`/`height` come from the preset `at`. If one of the preset's `at.anchors` lies within `at.snap` of the hand point (XZ distance), the effect snaps to that anchor (plus `anchorLift`), so splashes land in the wok or pot and pours end in the colander or bowl.

**From the thing itself:** a preset with `at.real` starts where the director saw it happen (`noteEffects`), and the table above is only the fallback:
`tip` (the end of what the rat holds: egg, salt, spoon), `lip` (the lip of the vessel it pours from, followed while it pours), `paws`, `tool`, `fell` (the middle of what it has
just let go of). `at.level` puts it on the surface under that point (water, sauce).

**Lookup order** for an event's preset: `"<clip>:<name>"`, then `"<name>:<data.what ?? data.into>"`, then `"<name>"`. Map a key to `null` to silence it.

| Event key | Payload fields used | Preset | Director emits it today? |
|---|---|---|---|
| `splash` | t, rat | `splash` (droplets + ring; orange in the wok, water elsewhere) | yes: rinse_lead, drop_in, noodle_stir_lead |
| `steam` | t, rat | `steam_burst` | yes: drop_in, tip_pot_a/b |
| `pour` | t, rat | `pour_water` (stream into the nearest colander/wok/bowl, splashes + steam at the end) | yes: tip_pot_a/b |
| `ladle_pour_lead:pour` | t, rat | `pour_sauce` (tomato sauce ribbon) | yes |
| `pour:whites` / `pour2:greens` | t, rat, data.what | `scrape_whites` / `scrape_greens` (scallion bits into the dishes) | yes: slice_scrape |
| `scoop` | t, rat | `sauce_blip` | yes: ladle_lead, scoop_lead |
| `crack` | t, rat | `crack` (shell chips + a pop) | yes: crack_lead |
| `split` | t, rat | `yolk_drip` (yolk falls, plops at the bowl surface) | yes: crack_lead. `crack_partner:split` is mapped to `null` so there is one drip per egg. |
| `drop:bowl` | t, rat, data.into | `egg_plop` | yes: crack_lead (`into: "bowl"`) |
| `drop` | t, rat | `drop_puff` (dust puff) | **no**: only `drop` with `into: "bowl"` exists. A generic drop or put-down event would light this up. |
| `sprinkle` | t, rat | `sprinkle_greens` | yes: pinch. But pinch grabs salt, so `pinch:sprinkle` maps to `sprinkle_salt`. |
| `contact:greens` | t, rat, data.what | `sprinkle_greens` | yes: the `sprinkle` clip emits `contact {what: "greens"}`, not `sprinkle` |
| `chop` | t, rat | `chop_bits` (scallion bits) | yes: slice_lead |
| `cut1`/`cut2`/`cut3` | t, rat | `chop_tomato` | yes: wedge_lead |
| `drip` | t, rat | `drip` | yes: dip_lead |
| `faucet_ride:pull` | t, rat | `tap_stream` (fixed 5 s) | yes. There is **no tap-off event**, so the stream length is a preset constant. |
| `wok_stir:contact`, `wok_fold:contact` | t, rat | `sizzle` (oil spits + a puff) | yes |
| `plate_tip:landed`, `toss:land` | t, rat | `drop_puff` | yes |

Requests to the director (add-only, all optional):
- `data.at = [x, y, z]`: the world hand or tool-tip position on FX events. When present it would beat the reach/height guess. It is not read yet.
- A tap-off event, so the stream can end with the lever.
- A generic `drop` event on put-downs and landings.
- Wok heat: fx.js subscribes to `propsApi.onBurner` and follows `setBurner("prop_wok", v)` (the director already calls it). No engine call is needed; `fx.api.setWokHeat()` still overrides manually.

## Anchors
Names are looked up first under `propsApi.object` (the base name also matches GLTFLoader's `.001` / `_1` duplicates), then in `ctx.sockets`, then by `root.getObjectByName`, and finally in `fx.json` `anchors` (fallback coordinates only).

Names in use:
- vessels: `socket_wok_center`, `socket_steam` (wok contents top, about y 0.98), `socket_pot_stir`, `socket_pot_rim`
- sink: `socket_colander`, `sink_basin`, `faucet_spout` / `socket_faucet_spout` (environment: please add one)
- bowls and boards: `egg_bowl` / `socket_egg_bowl`, `socket_bowl_contents`, `socket_plate_center`, `socket_dish_white`, `socket_dish_green`, `socket_ice_bath`

The ambient wok steam rises from `socket_steam` under `prop_wok`, falling back to (1.23, 0.98, −0.17). `api.setWokAnchor()` overrides it.

## Preset schema (`fx.json` `presets.<name>`)
| Field | Meaning |
|---|---|
| `type` | `burst` (ballistic particles), `steam` (rising puffs), `stream` (particles along a curve from the origin to a target), `ambient` (periodic steam, engine time) |
| `layer` | `bits` (alpha-cut, depth-written: droplets, greens, shells) or `soft` (premultiplied, depth-sorted: steam, dust) |
| `count` | particles at high tier (×0.6 medium, ×0.35 low; ×`data.fxScale` if given) |
| `duration` | births spread over [0, duration] s. For a stream, how long it pours. |
| `life` | per-particle life in s (each particle randomised to 70–100% of it) |
| `cells` | atlas cells, picked per particle: `puff`, `cloud`, `bead`, `drop`, `dot`, `ring`, `sliver`, `shell`, `yolk`, `chunk`, `star` |
| `colors` | sRGB hex, picked per particle. `brightness` multiplies them. `alpha` (soft layer) sets the opacity. |
| `size` | [min, max] half-size in m. `grow` is the size multiplier at end of life. |
| `speed` | [min, max] m/s for a burst, or a number (the flow speed) for a stream |
| `dir` | [right, up, forward] in the event frame. `spread` is the cone half-angle in degrees. `radius` is the spawn disc in m. |
| `gravity` | m/s² downward (negative floats) |
| `drag` | linear drag per second (closed form) |
| `spin` | rad/s |
| `stretch` | velocity stretch along the screen-projected velocity |
| `floor` | `anchor` (default: the snapped anchor's y, else the rat's ground), `ground`, or `none` |
| `bounce` | 0..1, one hop and then rest |
| `splat` | vanish on floor contact |
| `rise`, `drift` | steam/ambient: rise height and sideways wander in m |
| `fade` | [in, out] fractions of life (soft layer; bits shrink away instead) |
| `at` | `{anchors: [names], snap, reach, height, anchorLift, offset}`: where the effect starts |
| `to` | stream only: `{anchors, snap, reach, lift, drop}`. Ends at the nearest anchor, else `drop` m below the origin. |
| `arc`, `jitter` | stream shape (sag) and sideways wobble (m) |
| `byAnchor` | `{anchorName: {partial preset}}`: overrides applied when the effect snaps to that anchor (e.g. orange splashes in the wok) |
| `with` | `[{preset, delay, repeat?, until?, at?: "end" \| "floor"}]`: child effects. `at: "end"` places them at the stream target, `"floor"` at the floor below. |

`ambient.wok = {preset, anchor, heat}` configures the always-on wok steam.

## api
- `api.emit(name, {pos, dir, t0, target, floor, scale, seed}) → id`: manual trigger. `name` is a preset name or an event key. `pos`, `target` and `dir` take a Vector3 or `[x, y, z]`. `t0` is in the engine `t` (default: now). Without `pos`, the effect starts at the preset's first anchor. `pos` is kept as given; a nearby anchor is used only for the floor and the colour variant.
- `api.cancel(id)` cancels one emit; `api.clear()` cancels all.
- `api.setWokHeat(0..1)` sets the ambient steam level (fewer, fainter, lower puffs as it drops); `api.wokHeat` reads it. `api.setWokAnchor(v)` moves the steam origin.
- `api.setDirector(d)` attaches a director after install. `api.setCamera(c)` sets the sorting camera. `api.setTint(color)` multiplies every FX colour.
- `api.resolve(name, data, clip)` returns the preset an event maps to. `api.presets`, `api.config` and `api.object` expose the data and the group.
- `api.stats()` returns `{bits, soft, effects, drawCalls}`.

## Budget
- **Draw calls:** 2 in total (`fx_bits` and `fx_soft`; each is skipped when empty). All particles are instances of one camera-facing quad.
- **Atlas:** one 256×256 canvas texture (4×4 cells), drawn at install and premultiplied on upload so filtering leaves no dark fringes.
- **Pools (bits / soft):** high 1600 / 480, medium 1000 / 300, low 480 / 150. Typical busy frame on the test page: about 220 bits and 70 soft.
- **CPU:** closed-form evaluation of the live particles plus one `eventsBetween` filter per frame.
- **`dispose()`:** removes the group, disposes both geometries and materials and the atlas, and unsubscribes from `onEvent`.
