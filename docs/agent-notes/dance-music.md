# Dance track, music unit: notes

Branch `claude/kitchen-dance-music`. Owns `src/world/music.js`, `tools/music_*`, `tools/web/dance_music*.html`,
`docs/shots/dance/music/`, this file, and beat-map refinement of `content/music/worlds_end_rhapsody.beats.json`
(the lead merges it).

## API summary (`src/world/music.js`)

| Export | What it does |
|---|---|
| `loadBeatMap(url)` | Fetches and prepares the map (caches typed arrays on a non-enumerable `__prepared`). |
| `prepareMap(json)` | Same as above, but for JSON you already parsed. Idempotent. |
| `clockAt(map, t, {playing=true, state})` | Pure beat clock at song time `t`. |
| `timeToBeat`, `beatToTime`, `nextBeatTime(map, t, {downbeat})` | Lookahead helpers for scheduling on future beats. |
| `songParam(location.search)` | Reads `?song=<s>` as a number, or `null`. |
| `createMusic({ map, container, onState, song, offset, videoId, YT, apiTimeoutMs, startTimeoutMs, toast, gestureWarmup })` | The hidden YouTube player. Returns `{ play, stop, toggle, clock(nowSeconds), setOffset, state, offset, warm, dispose, lastError, frozen }`. |

The clock object has the §1 contract keys plus these additions: `beatInBar` (0..3), `barPhase`, `phrase`
(8-bar phrase index, −1 before the first), `phrasePhase`, `sectionLabel` ("verse A"…), `sectionPhase` and `duration`.

The engine wiring is described in the header of `music.js`. In short, call `toggle()` inside the record player's click
handler and `clock(wallSeconds)` each frame. When `playing` becomes true, call `director.enterDance(clock)`.
When it becomes false, call `exitDance()`, except while `state === "loading"` (mid-song buffering).

States: `off → loading → playing ⇄ paused | loading`. On a failure the state goes `blocked` (0.6 s) and then `skipping`.
`toggle()` returns it to `off`. `playing` is true only in `playing`, so the rats never dance to silence.

### Clock smoothing (the PLL)
- `getCurrentTime()` is polled inside `clock(now)` at most every 250 ms, so it shares a time base with the engine's
  wall clock and needs no timers. It is modelled as `media = now + off`.
- The target `off` is the upper envelope of `media − now` over the last 0.6 s. Stale reports only ever lag, so the
  freshest one wins.
- Corrections are slewed with τ = 0.2 s and the visual rate clamped to [0.75, 1.25]. A 0.1 s error closes in about 0.5 s and
  the clock never runs backwards.
- An error above 0.75 s is treated as a seek and snaps. Resuming after buffering or pause also snaps, to the paused
  position, so nothing visibly jumps.

## Beat map refinement (results)

Run with `python3 -I tools/music_analyze.py refine content/music/worlds_end_rhapsody.beats.json --out <same>`.
The run is idempotent and only adds keys. The originals are kept as `beats_raw`, `downbeats_raw` and `downbeat_phase_raw`.

| Finding | Value |
|---|---|
| Measured tempo of the beat list | **121.50 BPM** (period 0.493828 s). `bpm` (123.05) was left untouched; the new key is `bpm_measured`. |
| Drift | Residuals of a linear fit stay within ±6 ms per 68-beat window over the whole song, so the song is programmed at a constant tempo. |
| Jitter removed | 8.0 ms rms. Raw beats were quantised to the ~23 ms analysis hop. New beats = linear fit + a 64-beat moving average of the residual (12 ms of slow wander kept). |
| Downbeat phase | **2 → 0.** The section boundaries vote [5.8, 2.0, 0.0, 1.6] across phases 0–3, and the old phase 2 gets no votes. Five of the seven interior boundaries land on index ≡ 0 (mod 4), and the other two land one beat later (a boundary-detector lag). The old phase looks like a half-bar tracker error, which is common with a half-time snare. *Not yet confirmed by ear* (see roadblocks). |
| Sections | intro (8 bars) · verse A (21) · build (23) · **peak A** (39) · verse B (21) · break (6) · **peak B** (36) · outro (16), plus zero-length lead-in and tail entries, so `section_starts` keeps its 11 entries. The new keys are `section_names[11]` and `sections[11]` `{start,end,beats,bars,energy,energy_level,first_beat,bar1_beat,name,label}`. |
| Phrases | 23 eight-bar phrase starts, restarted at each section's bar 1: `phrases` (s) and `phrase_beats`. |
| Accents | 28 in `accents` `{t, beat, kind, strength}`: 7 `drop` (section bar 1; 1.0 into a peak), 7 `fill` (the beat before) and 14 `stab` (energy spikes against the 8-beat context, on strong beats). |
| Energy | Raw `beat_energy` is flat (0.65–1.0, 95% within 0.72–0.91), so sections can't be told apart by it. The new `energy_curve` (0..1) uses a section arc (intro 0.3–0.4, verse 0.55–0.6, build ramps 0.6→0.82, peak 0.88–0.95, break 0.3, outro ramps 0.55→0.15) with ±0.08 of per-beat detail, smoothed over 8 beats. `clockAt` prefers it. |

The section *names* are structural heuristics: the first and last musical sections are intro and outro, short sections
are breaks, and the longest section plus the first long one after the break are peaks. The section before the first
peak is the build. They have not been checked by ear. If they are relabelled after listening, edit `section_names` and
`sections[].name/label` only.

`calibration_offset_s` stays **0.0**. The map was analysed from the official upload's audio, so map time equals media time
by construction. What remains is output latency (typically 10–40 ms on desktop and up to ~150 ms on Bluetooth). Measure it by
ear on the debug page (below) and set it in the map.

`analyze` mode (with audio) runs librosa beat tracking (start 122 BPM, tight, untrimmed), per-beat RMS energy,
low-band onset per bar phase (an extra downbeat vote) and agglomerative segmentation on beat-synced chroma and MFCC,
then the same `refine` pass. It was checked on a synthetic 121.5 BPM click track with two textural changes: it found
181/181 beats, phase 0, and section boundaries within one beat.

## Debug page and tests

- `tools/web/dance_music.html` shows a big beat flash (brighter on beat 1), beat dots, bar, phrase, section, an energy
  meter, the state, and a section timeline with phrase and accent ticks.
  - **Play** uses the real YouTube player. **Simulate** uses an in-page fake player.
  - Optional **metronome** (generated WebAudio click, high on beat 1, scheduled against `outputLatency`).
  - Offset slider and ±10 ms nudges (`[` `]`). The value is remembered per browser in localStorage.
  - **Tap calibration**: press T on the kick for 8 or more beats and it suggests and applies an offset.
  - URL params: `?song=` freezes the clock, `?fake=play|error150|never` fakes the player, `?video=<id>` and
    `?ythost=` choose the upload and host, and `?apitimeout=` sets the API timeout.
- `node tools/music_test.mjs` runs 30 pure and state-machine tests in Node, with a fake YT API. They cover known times,
  extrapolation, bars, the ±40 ms downbeat window, energy interpolation, sections and phrases, map invariants, the
  PLL slew and seek snap, buffering freeze, pause, error codes 2/5/100/101/150, autoplay refusal and API absence.
- `node tools/music_web_test.mjs [--real] [--shots docs/shots/dance/music]` runs 16 Chromium checks: frozen mode,
  the fake playback rate (1.000 s per s, about 2.02 beats per s), seek, stop, error 150 → blocked → skipping with the
  toast, never-start → blocked, YouTube routes aborted → blocked in under 3 s, and, with `--real`, a live attempt.

### To calibrate (needs a real browser with sound)
1. Open `/tools/web/dance_music.html` from the served site, press **Play** and turn on **metronome**.
2. Nudge with `[` / `]` until the clicks sit on the kick, or tap T along the kick and press apply.
3. Put the value in `audio_source.calibration_offset_s`.
4. Check bar 1. With downbeats-only clicks, the high click should land where the groove "turns over" at 0:16.3
   (verse A) and 1:43 (peak A). If it lands two beats off, set `downbeat_phase` back to 2: restore `downbeats` from
   `downbeats_raw` and re-run `refine` after deleting the vote, or ask the music unit.

## Roadblocks (Problem → Workaround → Where it applies)

- **yt-dlp from the container gets "Sign in to confirm you're not a bot" (HTTP 429 on the watch page).** Getting past
  that check is not permitted, so there's no audio here. → Refine from the existing map's timing data
  (`refine` mode). `analyze` mode is ready for when someone has the audio locally (keep it outside the repo).
  Calibration is done by ear on the debug page. → Any unit that needs the audio.
- **The YouTube IFrame player returns error 150 in headless Chromium from the container for every video**, including
  YouTube's own API sample `M7lc1UVf-VE`, on both youtube.com and youtube-nocookie.com hosts. oEmbed for
  `0XJFSTYryv4` returns an iframe, so the upload *is* embeddable. → The 150 comes from this environment, which YouTube treats as a bot,
  and not from the video. Real-playback timing can't be tested here. The state machine is tested with an injected fake
  `YT` (`createMusic({ YT })`, `?fake=`), and the live attempt confirms that the fallback engages cleanly
  (`blocked → skipping`, toast, `playing=false`). → Engine/record-player tests: use `?fake=play` or `?song=`.
- **Error 150/153 can also happen in real browsers when the page sends no Referer.** → Don't set
  `referrerpolicy="no-referrer"` on the site. GitHub Pages' default (`strict-origin-when-cross-origin`) is fine. → engine.
- **Pausing the player inside `fail()` fired a synchronous PAUSED event that overwrote `blocked` with `paused`.**
  → Set the state before pausing, and ignore player events while blocked or skipping. → music.js.
- **Safari/iOS can refuse `playVideo()` when the API loads after the click (the gesture has expired).** → The API and player
  are warmed on the first pointerdown or keydown anywhere, `play()` calls `playVideo()` synchronously when the player is ready,
  and refusal is detected (no PLAYING within 5 s) → skipping. The next click retries with a ready player. → engine
  click wiring.
