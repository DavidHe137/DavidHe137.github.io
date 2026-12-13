#!/usr/bin/env python3
"""Beat map analysis and refinement for the dance break (music unit).

Two entry points, one shared refinement pass:

  # full analysis from an audio file (kept OUTSIDE the repo; never commit audio)
  python3 -I tools/music_analyze.py analyze /path/to/audio.m4a \
      --base content/music/worlds_end_rhapsody.beats.json \
      --out  content/music/worlds_end_rhapsody.beats.json

  # refinement of an existing map, no audio needed (what produced the committed map)
  python3 -I tools/music_analyze.py refine content/music/worlds_end_rhapsody.beats.json \
      --out content/music/worlds_end_rhapsody.beats.json

`analyze` needs numpy + librosa (pip install librosa soundfile). `refine` needs numpy only.

What refine does (all deterministic; schema is backward compatible, keys are only added):
  * beats: the raw tracker beats are quantised to the analysis hop (~23 ms) and jitter by
    ~8 ms. The song is programmed at a constant tempo (windowed residuals of a linear fit
    stay within +-6 ms over 5.5 min), so beats are replaced by a linear fit plus a slow
    residual (64-beat moving average) to keep any genuine drift. Originals -> beats_raw.
  * downbeats: phase is chosen by voting with the section boundaries (structure changes
    land on bar 1). Originals -> downbeats_raw, downbeat_phase_raw.
  * sections: names, bars, energy -> section_names[], sections[].
  * phrases: 8-bar phrase starts restarted at each section start -> phrases[] (seconds),
    phrase_beats[] (beat indices).
  * accents: drops (section starts), fills (last beat before a section), stabs (energy
    spikes against the local 8-beat context) -> accents[] {t, beat, kind, strength}.
  * energy_curve: per-beat energy, smoothed and normalised 0..1 (5th..95th pct), blended
    with section energy so the choreography gets usable contrast. clockAt() prefers it.
"""
import argparse
import json
import math
import sys

import numpy as np

PHRASE_BARS = 8
BEATS_PER_BAR = 4


# ----------------------------------------------------------------------------- helpers
def moving_average(x, n):
    if n <= 1:
        return x.copy()
    pad = n // 2
    xp = np.pad(x, (pad, n - 1 - pad), mode="edge")
    return np.convolve(xp, np.ones(n) / n, mode="valid")


def nearest_beat(beats, t):
    return int(np.argmin(np.abs(beats - t)))


def r3(x):
    return float(round(float(x), 3))


# ----------------------------------------------------------------------------- refine
def refine_beats(raw):
    raw = np.asarray(raw, float)
    idx = np.arange(len(raw))
    slope, icpt = np.polyfit(idx, raw, 1)
    lin = slope * idx + icpt
    resid = raw - lin
    slow = moving_average(resid, 64)
    beats = lin + slow
    jitter_ms = float(np.std(raw - beats) * 1000)
    drift_ms = float((slow.max() - slow.min()) * 1000)
    return beats, slope, jitter_ms, drift_ms


def choose_downbeat_phase(beats, section_starts, onset_by_phase=None):
    """Vote bar-1 phase (0..3) with section boundaries (+ optional audio evidence)."""
    votes = np.zeros(4)
    for s in section_starts:
        i = nearest_beat(beats, s)
        if abs(beats[i] - s) > 0.6 or i == 0 or i >= len(beats) - 1:
            continue
        # boundary detectors often lag by up to one beat: split the vote with the beat before
        frac = (s - beats[i - 1]) / max(1e-6, beats[i] - beats[i - 1]) if s < beats[i] else 0.0
        votes[i % 4] += 1.0
        votes[(i - 1) % 4] += 0.5 * frac
    if onset_by_phase is not None:
        o = np.asarray(onset_by_phase, float)
        votes += 2.0 * (o - o.mean()) / (o.std() + 1e-9)
    return int(np.argmax(votes)), votes


def section_label_plan(secs):
    """Name sections from structure (energy is too flat in this map to decide; see notes).

    first musical section -> intro, last -> outro, short (< 8 bars) -> break, the longest
    remaining section and the first long one after a break -> peak, the long section right
    before the first peak -> build (unless it is the first verse), everything else -> verse.
    Zero-beat sections (lead-in, ring-out) take intro/outro.
    """
    n = len(secs)
    musical = [k for k, s in enumerate(secs) if s["beats"] >= 4]
    if not musical:
        return ["intro"] * n
    first, last = musical[0], musical[-1]
    names = ["intro" if k <= first else "outro" if k >= last else "verse" for k in range(n)]
    mid = [k for k in musical if first < k < last]
    for k in mid:
        if secs[k]["bars"] < PHRASE_BARS:
            names[k] = "break"
    long_mid = [k for k in mid if names[k] == "verse"]
    if long_mid:
        peaks = {max(long_mid, key=lambda k: (secs[k]["bars"], secs[k]["energy"]))}
        for k in mid:
            if names[k] == "break":
                after = [j for j in long_mid if j > k]
                if after:
                    peaks.add(after[0])
        if len(peaks) == len(long_mid) and len(long_mid) > 1:
            peaks.discard(long_mid[0])
        for k in peaks:
            names[k] = "peak"
        pre = min(peaks) - 1
        if pre in long_mid and pre != long_mid[0] and names[pre] == "verse":
            names[pre] = "build"
    return names


# base energy per section name; build/outro ramp across the section
NAME_ENERGY = {"intro": (0.3, 0.4), "verse": (0.55, 0.6), "build": (0.6, 0.82),
               "peak": (0.88, 0.95), "break": (0.3, 0.35), "outro": (0.55, 0.15)}


def refine(m, onset_by_phase=None, section_starts=None):
    m = dict(m)
    raw_beats = m.get("beats_raw", m["beats"])
    beats, period, jitter_ms, drift_ms = refine_beats(raw_beats)
    nb = len(beats)
    energy_raw = np.asarray(m["beat_energy"], float)
    if section_starts is None:
        section_starts = list(m["section_starts"])
    dur = float(m.get("duration", beats[-1] + 1))

    phase, votes = choose_downbeat_phase(beats, section_starts, onset_by_phase)
    m.setdefault("beats_raw", [r3(x) for x in raw_beats])
    m.setdefault("downbeats_raw", m.get("downbeats"))
    m.setdefault("downbeat_phase_raw", m.get("downbeat_phase"))
    m["beats"] = [r3(x) for x in beats]
    m["downbeat_phase"] = phase
    m["downbeat_phase_confidence"] = (
        "audio: low-band onset by bar phase + section-boundary vote" if onset_by_phase is not None
        else "inferred from section boundaries (no audio); not confirmed by ear")
    m["downbeats"] = [r3(beats[i]) for i in range(phase, nb, BEATS_PER_BAR)]
    m["bpm_measured"] = float(round(60.0 / period, 2))
    m["section_starts"] = [r3(s) for s in section_starts]

    # --- sections: snap musical boundaries to bar 1 of the nearest bar
    secs = []
    starts = list(section_starts) + [dur]
    for k in range(len(section_starts)):
        a, b = starts[k], starts[k + 1]
        bi = [i for i in range(nb) if a - 0.25 <= beats[i] < b - 0.25]
        if k == 0:
            bi = [i for i in range(nb) if beats[i] < b - 0.25]
        e = float(energy_raw[bi].mean()) if bi else 0.0
        first = bi[0] if bi else None
        snap = None
        if first is not None:
            # nearest downbeat index to the boundary
            cand = np.arange(phase, nb, BEATS_PER_BAR)
            j = cand[np.argmin(np.abs(beats[cand] - a))]
            snap = int(j) if abs(beats[j] - a) < 2.1 * period else int(first)
        secs.append({"start": r3(a), "end": r3(b), "beats": len(bi),
                     "bars": round(len(bi) / BEATS_PER_BAR, 2), "energy": e,
                     "first_beat": first, "bar1_beat": snap})
    names = section_label_plan(secs)
    for s, nm in zip(secs, names):
        s["name"] = nm
        s["energy"] = r3(s["energy"])
    # human-readable labels with letters for repeated names (verse A, verse B, ...)
    counts = {}
    for s in secs:
        if not s["beats"]:
            continue
        c = counts.get(s["name"], 0)
        counts[s["name"]] = c + 1
    seen = {}
    for s in secs:
        if s["beats"] and counts[s["name"]] > 1:
            seen[s["name"]] = seen.get(s["name"], 0) + 1
            s["label"] = f'{s["name"]} {chr(64 + seen[s["name"]])}'
        else:
            s["label"] = s["name"]
    m["section_names"] = names
    m["sections"] = secs

    # --- phrases: 8 bars from each section's bar 1
    phrase_beats = []
    for k, s in enumerate(secs):
        if s["bar1_beat"] is None:
            continue
        end_beat = secs[k + 1]["bar1_beat"] if k + 1 < len(secs) and secs[k + 1]["bar1_beat"] is not None else nb
        i = s["bar1_beat"]
        while i < end_beat:
            if not phrase_beats or i > phrase_beats[-1]:
                phrase_beats.append(int(i))
            i += PHRASE_BARS * BEATS_PER_BAR
    m["phrase_beats"] = phrase_beats
    m["phrases"] = [r3(beats[i]) for i in phrase_beats]

    # --- energy curve (0..1): section arc from the names + per-beat detail (+-0.08)
    lo, hi = np.percentile(energy_raw, [5, 95])
    en = np.clip((energy_raw - lo) / (hi - lo + 1e-9), 0, 1)
    en = moving_average(en, 4) - 0.5
    curve = np.full(nb, 0.4)
    for s in secs:
        idx = [i for i in range(nb) if s["start"] - 0.25 <= beats[i] < s["end"] - 0.25]
        if not idx:
            continue
        e0, e1 = NAME_ENERGY.get(s["name"], (0.5, 0.5))
        ramp = np.linspace(e0, e1, len(idx))
        curve[idx] = ramp
    curve = np.clip(moving_average(curve, 8) + 0.16 * en, 0, 1)
    for s in secs:
        idx = [i for i in range(nb) if s["start"] - 0.25 <= beats[i] < s["end"] - 0.25]
        s["energy_level"] = r3(curve[idx].mean()) if idx else 0.0
    m["energy_curve"] = [r3(x) for x in curve]

    # --- accents
    acc = {}
    def add(i, kind, strength):
        if 0 <= i < nb:
            prev = acc.get(i)
            if prev is None or strength > prev["strength"]:
                acc[i] = {"t": r3(beats[i]), "beat": int(i), "kind": kind, "strength": r3(strength)}
    for k, s in enumerate(secs):
        if s["bar1_beat"] is not None and s["bar1_beat"] > 0 and s["beats"] >= 4:
            add(s["bar1_beat"], "drop", 1.0 if s["name"] == "peak" else 0.8)
            add(s["bar1_beat"] - 1, "fill", 0.7)
    ctx = moving_average(energy_raw, 8)
    spike = energy_raw - ctx
    thr = np.percentile(spike, 97)
    for i in np.where(spike >= thr)[0]:
        if i % 2 == 0 or (i - phase) % 4 in (0, 2):  # stabs on strong beats only
            add(int(i), "stab", float(np.clip(0.4 + spike[i] * 3, 0.4, 0.9)))
    # thin stabs: at least 2 beats apart, keep the stronger
    out = []
    for i in sorted(acc):
        a = acc[i]
        if out and a["kind"] == "stab" and i - out[-1]["beat"] < 2:
            continue
        out.append(a)
    m["accents"] = out

    m["refinement"] = {
        "tool": "tools/music_analyze.py refine",
        "beat_period_s": float(round(period, 6)),
        "jitter_removed_ms": round(jitter_ms, 1),
        "slow_drift_ms": round(drift_ms, 1),
        "downbeat_votes": [round(float(v), 2) for v in votes],
        "note": "beats = linear fit + 64-beat residual average; downbeat phase voted by "
                "section boundaries; section names heuristic from structure+energy.",
    }
    return m


# ----------------------------------------------------------------------------- analyze
def analyze(path, base=None):
    import librosa  # noqa: local import so `refine` works without it

    y, sr = librosa.load(path, sr=22050, mono=True)
    hop = 256
    dur = len(y) / sr
    onset = librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop, aggregate=np.median)
    tempo, frames = librosa.beat.beat_track(onset_envelope=onset, sr=sr, hop_length=hop,
                                            start_bpm=122, tightness=400, trim=False,
                                            units="frames")
    beats = librosa.frames_to_time(frames, sr=sr, hop_length=hop)
    # per-beat energy: RMS around each beat
    rms = librosa.feature.rms(y=y, hop_length=hop)[0]
    rt = librosa.frames_to_time(np.arange(len(rms)), sr=sr, hop_length=hop)
    be = np.array([rms[(rt >= b - 0.05) & (rt < b + 0.2)].mean() for b in beats])
    be = be / (be.max() + 1e-9)
    # low-band onset per beat position (kick tends to sit on bar 1 in this groove)
    S = np.abs(librosa.stft(y, hop_length=hop))
    freqs = librosa.fft_frequencies(sr=sr)
    low = librosa.onset.onset_strength(S=librosa.amplitude_to_db(S[freqs < 150]), sr=sr, hop_length=hop)
    w = max(1, int(0.05 * sr / hop))  # max within +-50 ms of each beat
    lowb = np.array([low[max(0, f - w): f + w + 1].max() for f in np.clip(frames, 0, len(low) - 1)])
    by_phase = [float(lowb[p::4].mean()) for p in range(4)]
    # sections: agglomerative segmentation on beat-synchronous chroma + mfcc
    chroma = librosa.feature.chroma_cqt(y=y, sr=sr, hop_length=hop)
    mfcc = librosa.feature.mfcc(y=y, sr=sr, hop_length=hop, n_mfcc=13)
    feat = np.vstack([librosa.util.sync(chroma, frames), librosa.util.sync(mfcc, frames)])
    k = int(np.clip(round(dur / 32), 3, 10))
    bounds = sorted(int(b) for b in librosa.segment.agglomerative(feat, k) if b > 0)
    # drop boundaries closer than 4 bars to the previous one (or to the end)
    kept = []
    for b in bounds:
        if (not kept and b >= 16) or (kept and b - kept[-1] >= 16):
            if len(beats) - b >= 16:
                kept.append(b)
    bt = [0.0] + [float(beats[min(b, len(beats) - 1)]) for b in kept] + [dur]
    m = dict(base or {})
    m.update({
        "duration": r3(dur), "bpm": m.get("bpm", float(np.atleast_1d(tempo)[0])),
        "beats": [r3(b) for b in beats], "beat_energy": [r3(e) for e in be],
        "section_starts": sorted(set(r3(b) for b in bt)),
    })
    m.pop("beats_raw", None)
    m.pop("downbeats_raw", None)
    m.pop("downbeat_phase_raw", None)
    m["analysis"] = {"tool": "tools/music_analyze.py analyze (librosa %s)" % librosa.__version__,
                     "low_onset_by_phase": [round(x, 4) for x in by_phase]}
    return refine(m, onset_by_phase=by_phase)


# ----------------------------------------------------------------------------- main
def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("analyze")
    a.add_argument("audio")
    a.add_argument("--base", help="existing map to carry metadata (audio_source, track, notes)")
    a.add_argument("--out", required=True)
    r = sub.add_parser("refine")
    r.add_argument("map")
    r.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    if args.cmd == "analyze":
        base = json.load(open(args.base)) if args.base else None
        m = analyze(args.audio, base)
    else:
        m = refine(json.load(open(args.map)))
    with open(args.out, "w") as f:
        json.dump(m, f, ensure_ascii=False)
        f.write("\n")
    s = m["refinement"]
    print(f'beats {len(m["beats"])}  bpm_measured {m["bpm_measured"]}  downbeat_phase {m["downbeat_phase"]} '
          f'(raw {m.get("downbeat_phase_raw")})  jitter removed {s["jitter_removed_ms"]} ms  '
          f'drift {s["slow_drift_ms"]} ms', file=sys.stderr)
    for sec in m["sections"]:
        print(f'  {sec["start"]:7.2f}-{sec["end"]:7.2f}  {sec["label"]:9s} bars {sec["bars"]:5}  '
              f'energy raw {sec["energy"]:.3f}  level {sec.get("energy_level", 0):.2f}', file=sys.stderr)
    print(f'  phrases {len(m["phrases"])}  accents {len(m["accents"])}', file=sys.stderr)


if __name__ == "__main__":
    main()
