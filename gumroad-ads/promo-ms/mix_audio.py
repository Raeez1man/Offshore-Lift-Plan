"""Mixes the promo sound track: voice-over + the carousel music (ducked under the voice) + sound effects.
All music and effects are generated in code (royalty-free). Usage: python3 mix_audio.py
Reads out/voice.wav and timeline.js; writes out/promo-audio.wav (44.1 kHz stereo).
"""
import importlib.util, json, os, wave
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('carousel_audio', os.path.join(HERE, '..', 'carousel-ms', 'make_audio.py'))
A = importlib.util.module_from_spec(spec); spec.loader.exec_module(A)
SR = A.SR

TL = json.loads(open(os.path.join(HERE, 'timeline.js')).read().split('=', 1)[1].rstrip(';\n'))
D = TL['duration']; n = int(D * SR)
with wave.open(os.path.join(HERE, 'out', 'voice.wav')) as w:
    voice = np.frombuffer(w.readframes(w.getnframes()), '<i2').astype(np.float32) / 32767
voice = np.pad(voice, (0, max(0, n - len(voice))))[:n]

# music bed, ducked while the robot speaks
music = A.music(D + 1)[:, :n] * 0.55
env = np.abs(voice); hop = SR // 100
lvl = np.array([env[i:i + hop].max() for i in range(0, n, hop)])
duck = np.zeros_like(lvl); g = 0.0
for i, v in enumerate(lvl):                       # fast attack, slow release
    target = min(1.0, v * 4)
    g = g + (target - g) * (0.5 if target > g else 0.04); duck[i] = g
gain = 1 - 0.65 * np.repeat(duck, hop)[:n]
music *= gain

mix = music.copy()
mix += np.stack([voice, voice]) * 1.0

def beat(sc, role): return next((b for b in sc['beats'] if b['role'] == role), None)
A.add(mix, A.whoosh(0.9), 0.0, pan=-0.6)
A.add(mix, A.whoosh(0.9), D - 1.0, pan=0.6)
for i, sc in enumerate(TL['scenes']):
    if i: A.add(mix, A.whoosh(0.45, 0.12), sc['start'])
    hb = beat(sc, 'hook')
    if hb: A.add(mix, A.swish(), hb['end'] + 0.1)
    pb = beat(sc, 'price')
    if pb: A.add(mix, A.ding(), pb['start'], pan=0.4)
    # chip pops: same rule as promo.html
    times = []
    for k in range(len(sc['chips'])):
        if sc['kind'] == 'intro': times.append(sc['beats'][0]['start'] + 0.6 + k * 0.22); continue
        b = beat(sc, f'chip{k}')
        if b: times.append(b['start'])
        else:
            prev = beat(sc, f'chip{k - 1}')
            times.append((prev['end'] if prev else times[-1] + 0.5) + 0.3)
    for tt in times: A.add(mix, A.pop(0.16), tt, pan=-0.2)
    if sc['kind'] == 'cta':
        for k in range(7): A.add(mix, A.pop(0.1), sc['start'] + 0.3 + k * 0.15, pan=0.2)

fi, fo = int(0.05 * SR), int(0.6 * SR)
mix[:, :fi] *= np.linspace(0, 1, fi); mix[:, n - fo:] *= np.linspace(1, 0, fo)
mix = np.tanh(mix / np.abs(mix).max() * 0.8 * 1.1) / np.tanh(1.1)   # peak about -2 dB
pcm = (np.clip(mix.T, -1, 1) * 32767).astype('<i2')
with wave.open(os.path.join(HERE, 'out', 'promo-audio.wav'), 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print(f'wrote out/promo-audio.wav, {D}s')
