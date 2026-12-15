"""Makes royalty-free music and sound effects in code (numpy only) for each carousel slide.

The music is one continuous track cut at the slide boundaries, so the slides flow into each other.
Sound effects are placed at the times carousel.html reports (out/events.json).
Usage: python3 make_audio.py out/events.json out/audio/
"""
import json, sys, os, wave
import numpy as np

SR = 44100
rng = np.random.default_rng(7)

def note(n):            # MIDI note -> Hz
    return 440.0 * 2 ** ((n - 69) / 12)

def env(n, attack, release):
    e = np.ones(n)
    a = min(n, int(attack * SR)); r = min(n - a, int(release * SR))
    if a: e[:a] = np.linspace(0, 1, a)
    if r: e[n - r:] = np.linspace(1, 0, r)
    return e

def lowpass(x, cutoff):  # one-pole low-pass; cutoff may be an array (Hz)
    cutoff = np.broadcast_to(cutoff, x.shape)
    a = 1 - np.exp(-2 * np.pi * cutoff / SR)
    y = np.zeros_like(x); s = 0.0
    for i in range(len(x)):
        s += a[i] * (x[i] - s); y[i] = s
    return y

def add(buf, sig, start, pan=0.0):   # pan -1 (left) .. 1 (right)
    i = int(start * SR)
    if i >= buf.shape[1]: return
    sig = sig[: buf.shape[1] - i]
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    buf[0, i:i + len(sig)] += sig * l * 1.414 / 2 * 2 ** .5
    buf[1, i:i + len(sig)] += sig * r * 1.414 / 2 * 2 ** .5

# ---------------- music ----------------
BPM = 96; BEAT = 60 / BPM; BAR = 4 * BEAT
CHORDS = [  # F major: Fmaj7, Dm7, Bbmaj7, C(add9)
    (41, [53, 57, 60, 64]),
    (38, [50, 53, 57, 60]),
    (46, [50, 53, 57, 58]),
    (36, [52, 55, 60, 62]),
]
ARP = [0, 1, 2, 3, 2, 1, 2, 3]

def music(seconds):
    n = int(seconds * SR) + SR
    buf = np.zeros((2, n))
    bars = int(seconds / BAR) + 2
    for b in range(bars):
        root, tones = CHORDS[b % 4]
        t0 = b * BAR
        # warm pad
        L = int((BAR + 0.4) * SR); tt = np.arange(L) / SR
        pad = sum(np.sin(2 * np.pi * note(m) * tt) + 0.25 * np.sin(4 * np.pi * note(m) * tt) for m in tones)
        add(buf, pad * env(L, 0.5, 0.6) * 0.028, t0, pan=-0.2)
        add(buf, pad * env(L, 0.5, 0.6) * 0.028, t0 + 0.01, pan=0.2)
        # plucked arpeggio (eighth notes), one octave up
        for k in range(8):
            f = note(tones[ARP[k]] + 12); L = int(0.6 * SR); tt = np.arange(L) / SR
            pl = (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(4 * np.pi * f * tt)) * np.exp(-tt / 0.22)
            vel = 0.075 if k % 2 == 0 else 0.055
            add(buf, pl * vel, t0 + k * BEAT / 2, pan=0.35 if k % 2 else -0.35)
        # bass on beats 1 and 3
        for k in (0, 2):
            f = note(root); L = int(BEAT * 1.8 * SR); tt = np.arange(L) / SR
            bs = (np.sin(2 * np.pi * f * tt) + 0.2 * np.sin(4 * np.pi * f * tt)) * np.exp(-tt / 0.7) * env(L, 0.01, 0.1)
            add(buf, bs * 0.16, t0 + k * BEAT)
        # soft kick (1, 3), clap (2, 4), hats on off-beats
        for k in range(4):
            if k in (0, 2):
                L = int(0.2 * SR); tt = np.arange(L) / SR
                ph = 2 * np.pi * np.cumsum(50 + 70 * np.exp(-tt / 0.03)) / SR
                add(buf, np.sin(ph) * np.exp(-tt / 0.07) * 0.32, t0 + k * BEAT)
            else:
                L = int(0.15 * SR); nz = rng.standard_normal(L)
                cl = (nz - lowpass(nz, 900)) * np.exp(-np.arange(L) / SR / 0.04)
                add(buf, cl * 0.05, t0 + k * BEAT)
            L = int(0.05 * SR); nz = rng.standard_normal(L)
            hat = np.diff(nz, prepend=0) * np.exp(-np.arange(L) / SR / 0.012)
            add(buf, hat * 0.025, t0 + k * BEAT + BEAT / 2, pan=0.3)
    # simple echo for warmth
    d = int(BEAT * 0.75 * SR)
    for c in range(2):
        buf[c, d:] += 0.22 * buf[c, :-d]
    return buf

# ---------------- sound effects ----------------
def whoosh(length=0.8, gain=0.3):
    L = int(length * SR); tt = np.linspace(0, 1, L)
    nz = rng.standard_normal(L)
    cut = 250 + 2600 * np.sin(np.pi * tt) ** 2
    s = lowpass(nz, cut) * np.sin(np.pi * tt) ** 1.5
    hum = np.sin(2 * np.pi * (90 + 40 * tt) * np.arange(L) / SR) * 0.15 * np.sin(np.pi * tt)   # thruster
    s = s + hum
    return s / (np.abs(s).max() + 1e-9) * gain

def pop(gain=0.22):
    L = int(0.09 * SR); tt = np.arange(L) / SR
    ph = 2 * np.pi * np.cumsum(650 + 700 * (tt / tt[-1])) / SR
    return np.sin(ph) * np.exp(-tt / 0.025) * gain

def ding(gain=0.17):
    L = int(1.0 * SR); tt = np.arange(L) / SR
    return (np.sin(2 * np.pi * note(84) * tt) + 0.6 * np.sin(2 * np.pi * note(91) * tt)) * np.exp(-tt / 0.3) * gain

def swish(gain=0.09):
    L = int(0.22 * SR); tt = np.linspace(0, 1, L); nz = rng.standard_normal(L)
    s = nz - lowpass(nz, 2500 + 3000 * tt)
    return s * np.sin(np.pi * tt) / (np.abs(s).max() + 1e-9) * gain

def tick(gain=0.035):
    L = int(0.012 * SR); nz = rng.standard_normal(L)
    return np.diff(nz, prepend=0) * np.exp(-np.arange(L) / SR / 0.003) * gain

def main(events_path, out_dir):
    meta = json.load(open(events_path))
    os.makedirs(out_dir, exist_ok=True)
    total = sum(m['duration'] for m in meta)
    bed = music(total + 1)
    tracks, pos = [], 0.0
    for m in meta:
        D = m['duration']; n = int(round(D * SR))
        buf = bed[:, int(pos * SR): int(pos * SR) + n].copy() * 0.9
        for t, kind in m['events']:
            if kind == 'whoosh':
                entering = t < 1
                w = whoosh(0.9 if entering else 0.85)
                # pan follows the robot: left -> centre on entry, centre -> right on exit
                half = len(w) // 2
                add(buf, w[:half], t, pan=-0.7 if entering else 0.1)
                add(buf, w[half:], t + half / SR, pan=-0.1 if entering else 0.7)
            elif kind == 'whoosh_small': add(buf, whoosh(0.45, 0.14), t, pan=0.4)
            elif kind == 'pop': add(buf, pop(), t, pan=-0.2)
            elif kind == 'ding': add(buf, ding(), t, pan=0.4)
            elif kind == 'swish': add(buf, swish(), t)
            elif kind == 'tick': add(buf, tick(), t)
        fi, fo = int(0.06 * SR), int(0.12 * SR)        # click-free edges
        buf[:, :fi] *= np.linspace(0, 1, fi); buf[:, n - fo:] *= np.linspace(1, 0, fo)
        tracks.append(buf); pos += D
    peak = max(np.abs(b).max() for b in tracks)
    g = 0.72 / peak
    for m, b in zip(meta, tracks):
        b = np.tanh(b * g * 1.1) / np.tanh(1.1)          # gentle limiter, same gain on every slide
        pcm = (np.clip(b.T, -1, 1) * 32767).astype('<i2')
        with wave.open(os.path.join(out_dir, f"slide-{m['slide']:02d}.wav"), 'wb') as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
        print(f"slide {m['slide']}: {m['duration']}s audio, {len(m['events'])} effects")

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
