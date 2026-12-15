# Video promosi Daily Needs (Bahasa Melayu, dengan suara)

`out/daily-needs-promo-ms.mp4`: 1080x1920 (9:16), 30 fps, 89.97 saat, untuk TikTok, Reels, Shorts dan Facebook Reels.
`out/promo-silent.mp4`: versi tanpa suara.

- **Suara:** lelaki Bahasa Melayu, espeak-ng (suara sintetik, bukan suara sesiapa). Nama produk dalam bahasa Inggeris dibaca dengan suara Inggeris.
- **Robot:** robot ialah pencerita. Mulutnya bergerak mengikut suara, dan tangannya terbang menunjuk ke buku (buku bercahaya emas) ketika nama dan isi buku itu disebut.
- **Sari kata:** baris yang sedang diucapkan, perkataan demi perkataan.
- **Muzik dan SFX:** muzik yang sama dengan carousel, diperlahankan ketika robot bercakap. Semuanya dijana dengan kod, bebas hak cipta.
- **Isi:** semua isi dan angka diambil dari halaman produk Gumroad. Tukar babak Ramadan selepas Ramadan bermula.

## Bina semula (urutan)
    python3 gumroad-ads/promo-ms/make_voice.py        # suara + timeline.js (teks ada dalam SCENES)
    node gumroad-ads/promo-ms/check.cjs               # semak tata letak
    python3 gumroad-ads/promo-ms/mix_audio.py         # muzik + suara + SFX
    node gumroad-ads/render.cjs gumroad-ads/promo-ms/promo.html gumroad-ads/promo-ms/out/promo-silent.mp4
    ffmpeg -i gumroad-ads/promo-ms/out/promo-silent.mp4 -i gumroad-ads/promo-ms/out/promo-audio.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest gumroad-ads/promo-ms/out/daily-needs-promo-ms.mp4
Perlu: espeak-ng (apt install espeak-ng), numpy, ffmpeg, Playwright.
