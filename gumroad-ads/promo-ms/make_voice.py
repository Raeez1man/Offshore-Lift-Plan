"""Malay male voice-over (espeak-ng, synthetic: nobody's real voice) and the timeline for promo.html.

Every line is one "beat". Beats are synthesised one by one, so we know exactly when each
chip, price and product name is spoken; promo.html shows things at those moments and the
robot points at the book while its name and contents are spoken.

Writes: out/voice.wav (44.1 kHz mono), timeline.js (window.TIMELINE = {...})
Usage: python3 make_voice.py
"""
import json, os, subprocess, wave, tempfile
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True)
SR = 44100
FPS = 30
VOICE = {'ms': ['-v', 'ms', '-s', '172', '-p', '45', '-g', '1', '-a', '150'],
         'en': ['-v', 'en-us', '-s', '172', '-p', '45', '-g', '1', '-a', '150']}

def B(role, show, *say):
    """beat: role, subtitle text, then spoken pieces as 'ms:...' or 'en:...'"""
    return {'role': role, 'show': show, 'say': [(s[:2], s[3:]) for s in say]}

# All words come from the shop's own pages (translated to Malay). No new numbers or claims.
SCENES = [
  {'kind': 'intro', 'label': 'KEDAI SAYA DI GUMROAD', 'title': 'Alat mudah untuk perkara yang ==betul-betul penting.==',
   'chips': ['Wang', 'Kerja pertama', 'Temu duga', 'Ramadan', 'Bisnes kecil', 'Mula semula'],
   'beats': [B('talk', 'Hai! Ini kedai saya di Gumroad: Daily Needs.', 'ms:Hai! Ini kedai saya di', 'en:Gumroad.', 'en:Daily Needs.'),
             B('point', '7 buku kerja & spreadsheet, dari $5.', 'ms:Tujuh buku kerja dan', 'en:spreadsheet,', 'ms:dari lima dolar.')]},
  {'kind': 'product', 'img': 'payday', 'label': 'WANG', 'title': 'Gaji habis sebelum ==hujung bulan?==', 'name': 'Payday Sorted', 'price': '$5',
   'chips': ['Pelan gaji 4 langkah', 'Perancang bayar hutang', 'Cabaran simpanan 10K'],
   'beats': [B('hook', 'Gaji habis sebelum hujung bulan?', 'ms:Gaji habis sebelum hujung bulan?'),
             B('name', 'Payday Sorted.', 'en:Payday Sorted.'),
             B('chip0', 'Pelan gaji 4 langkah.', 'ms:Pelan gaji empat langkah.'),
             B('chip1', 'Perancang bayar hutang.', 'ms:Perancang bayar hutang.'),
             B('price', '$5.', 'ms:Lima dolar.')]},
  {'kind': 'product', 'img': 'business', 'label': 'BISNES KECIL', 'title': 'Siapa ==berhutang== dengan anda? Ke mana ==duit== pergi?', 'name': 'Business Starter Kit', 'price': '$12',
   'chips': ['Templat invois', 'Penjejak perbelanjaan', 'Untung & rugi'],
   'beats': [B('hook', 'Siapa berhutang dengan anda? Ke mana duit pergi?', 'ms:Siapa berhutang dengan anda? Ke mana duit pergi?'),
             B('name', 'Business Starter Kit.', 'en:Business Starter Kit.'),
             B('chip0', 'Templat invois.', 'ms:Templat invois.'),
             B('chip1', 'Penjejak perbelanjaan.', 'ms:Penjejak perbelanjaan.'),
             B('price', '$12.', 'ms:Dua belas dolar.')]},
  {'kind': 'product', 'img': 'cashflow', 'label': 'BISNES KECIL', 'title': 'Ada jualan, tapi masih ==tak cukup tunai?==', 'name': 'Cash Flow Rescue', 'price': '$25',
   'chips': ['Ramalan tunai 13 minggu', '7 skrip untuk pembayar lewat', 'Spreadsheet aliran tunai'],
   'beats': [B('hook', 'Ada jualan, tapi masih tak cukup tunai?', 'ms:Ada jualan, tapi masih tak cukup tunai?'),
             B('name', 'Cash Flow Rescue.', 'en:Cash Flow Rescue.'),
             B('chip0', 'Ramalan tunai 13 minggu.', 'ms:Ramalan tunai tiga belas minggu.'),
             B('chip1', '7 skrip untuk pembayar lewat.', 'ms:Tujuh skrip untuk pembayar lewat.'),
             B('price', '$25.', 'ms:Dua puluh lima dolar.')]},
  {'kind': 'product', 'img': 'freshgrad', 'label': 'KERJA PERTAMA', 'title': 'Mohon merata-rata. ==Tiada balasan?==', 'name': 'Fresh Grad Job-Hunt Playbook', 'price': '$5',
   'chips': ['Pelan cari kerja 30 hari', 'Contoh CV penuh', '30 soalan temu duga + jawapan'],
   'beats': [B('hook', 'Mohon merata-rata. Tiada balasan?', 'ms:Mohon merata-rata. Tiada balasan?'),
             B('name', 'Fresh Grad Job-Hunt Playbook.', 'en:Fresh Grad Job-Hunt Playbook.'),
             B('chip0', 'Pelan cari kerja 30 hari.', 'ms:Pelan cari kerja tiga puluh hari.'),
             B('chip1', 'Contoh CV penuh.', 'ms:Contoh', 'en:C V', 'ms:penuh.'),
             B('price', '$5.', 'ms:Lima dolar.')]},
  {'kind': 'product', 'img': 'interview', 'label': 'TEMU DUGA', 'title': 'Dapat ==panggilan temu duga.== Lepas ni apa?', 'name': 'The Next Step After the Interview Invitation', 'price': '$11',
   'chips': ['Pelan persediaan 72 jam', '50 soalan dihuraikan', '20+ templat e-mel'],
   'beats': [B('hook', 'Dapat panggilan temu duga. Lepas ni apa?', 'ms:Dapat panggilan temu duga. Lepas ni apa?'),
             B('name', 'The Next Step After the Interview Invitation.', 'en:The Next Step After the Interview Invitation.'),
             B('chip0', 'Pelan persediaan 72 jam.', 'ms:Pelan persediaan tujuh puluh dua jam.'),
             B('chip1', '50 soalan dihuraikan.', 'ms:Lima puluh soalan dihuraikan.'),
             B('price', '$11.', 'ms:Sebelas dolar.')]},
  {'kind': 'product', 'img': 'ramadan', 'label': 'RAMADAN 1448H', 'title': 'Ramadan dijangka bermula sekitar ==8 Februari.==', 'name': 'Ramadan Planner 2027', 'price': '$5',
   'chips': ['30 halaman harian', 'Penjejak khatam al-Quran', 'Bahasa Melayu + English'],
   'beats': [B('hook', 'Ramadan dijangka bermula sekitar 8 Februari.', 'ms:Ramadan dijangka bermula sekitar lapan Februari.'),
             B('name', 'Ramadan Planner 2027.', 'en:Ramadan Planner,', 'ms:dua ribu dua puluh tujuh.'),
             B('chip0', '30 halaman harian.', 'ms:Tiga puluh halaman harian.'),
             B('chip1', 'Penjejak khatam al-Quran.', 'ms:Penjejak khatam al-Quran.'),
             B('price', '$5.', 'ms:Lima dolar.')]},
  {'kind': 'product', 'img': 'startagain', 'label': 'MULA SEMULA', 'title': 'Bila semua orang pergi, ==mula semula.==', 'name': 'When Everyone Leaves, Start Again', 'price': '$7',
   'chips': ['Pelan 5 peringkat', 'Halaman Bad Day Rescue', 'Penjejak 30 hari'],
   'beats': [B('hook', 'Bila semua orang pergi, mula semula.', 'ms:Bila semua orang pergi, mula semula.'),
             B('name', 'When Everyone Leaves, Start Again.', 'en:When Everyone Leaves, Start Again.'),
             B('chip0', 'Pelan 5 peringkat.', 'ms:Pelan lima peringkat.'),
             B('chip1', 'Halaman Bad Day Rescue.', 'ms:Halaman', 'en:Bad Day Rescue.'),
             B('price', '$7.', 'ms:Tujuh dolar.')]},
  {'kind': 'cta', 'title': 'Mana satu yang ==anda perlukan?==', 'link': 'dailyneeds11.gumroad.com',
   'chips': ['Muat turun segera', 'Dari $5', 'Pautan di bio'],
   'beats': [B('point', 'Mana satu yang anda perlukan?', 'ms:Mana satu yang anda perlukan?'),
             B('talk', 'Komen di bawah.', 'ms:Komen di bawah.'),
             B('chip0', 'Muat turun segera.', 'ms:Muat turun segera.'),
             B('chip2', 'Pautan di bio.', 'ms:Pautan di bio.')]},
]

def synth(lang, text):
    with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as f: path = f.name
    subprocess.run(['espeak-ng', *VOICE[lang], '-w', path, text], check=True)
    # clean up the voice: remove rumble, gentle compression, resample to 44.1 kHz
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', path, '-af',
                          'highpass=f=90,lowpass=f=9500,acompressor=threshold=0.2:ratio=3:attack=5:release=80,aresample=44100',
                          '-ac', '1', '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    os.unlink(path)
    a = np.frombuffer(raw, np.float32).copy()
    nz = np.nonzero(np.abs(a) > 0.01)[0]                       # trim silence
    return a[max(0, nz[0] - 200): nz[-1] + 400] if len(nz) else a

START, BEAT_GAP, PIECE_GAP, SCENE_GAP, SCENE_TAIL = 1.0, 0.2, 0.05, 0.4, 0.35
voice = []; t = START; timeline = []
for si, sc in enumerate(SCENES):
    scene = {k: v for k, v in sc.items() if k != 'beats'}
    scene['start'] = round(t - (START if si == 0 else SCENE_GAP / 2), 3)
    scene['beats'] = []
    for b in sc['beats']:
        pieces = []
        for lang, text in b['say']:
            if pieces: pieces.append(np.zeros(int(PIECE_GAP * SR), np.float32))
            pieces.append(synth(lang, text))
        audio = np.concatenate(pieces)
        voice.append((t, audio))
        d = len(audio) / SR
        scene['beats'].append({'role': b['role'], 'show': b['show'], 'start': round(t, 3), 'end': round(t + d, 3)})
        t += d + BEAT_GAP
    t += SCENE_TAIL
    scene['end'] = round(t + SCENE_GAP / 2, 3)
    timeline.append(scene)
    t += SCENE_GAP
DURATION = round(t + 1.0, 2)       # robot exits at the end

track = np.zeros(int(DURATION * SR) + SR, np.float32)
for start, a in voice:
    i = int(start * SR); track[i:i + len(a)] += a
track = track[: int(DURATION * SR)]
track = track / (np.abs(track).max() + 1e-9) * 0.9
with wave.open(os.path.join(OUT, 'voice.wav'), 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((track * 32767).astype('<i2').tobytes())

# mouth: loudness per video frame, 0..1, smoothed
hop = SR // FPS
rms = np.array([np.sqrt(np.mean(track[i:i + hop] ** 2)) for i in range(0, len(track), hop)])
rms = np.clip(rms / (np.percentile(rms[rms > 0.01], 90) + 1e-9), 0, 1)
mouth = np.convolve(rms, [0.25, 0.5, 0.25], mode='same')

with open(os.path.join(HERE, 'timeline.js'), 'w') as f:
    f.write('window.TIMELINE = ' + json.dumps({'duration': DURATION, 'fps': FPS, 'scenes': timeline,
                                                'mouth': [round(float(x), 3) for x in mouth]}, ensure_ascii=False) + ';\n')
print(f'duration {DURATION}s, {len(SCENES)} scenes, {sum(len(s["beats"]) for s in SCENES)} beats')
for s in timeline:
    print(f"  {s['kind']:8s} {s.get('name', s.get('label', ''))[:34]:34s} {s['start']:6.2f} -> {s['end']:6.2f}  ({s['end'] - s['start']:.1f}s)")
