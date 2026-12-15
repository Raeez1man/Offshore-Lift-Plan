# Carousel Daily Needs (Bahasa Melayu)

9 slaid, setiap satu video MP4 sendiri: 1080x1080, 30 fps, 6.5–7.5 saat.

- `out/sound/slide-01.mp4` … `slide-09.mp4`: dengan muzik + SFX (dijana dengan kod, bebas hak cipta)
- `out/silent/slide-01.mp4` … `slide-09.mp4`: tanpa suara

| Slaid | Isi | Tempoh |
|---|---|---|
| 1 | Hook: "Alat mudah untuk perkara yang betul-betul penting." + 6 topik + 7 kulit produk | 7.5 s |
| 2 | Payday Sorted ($5): "Gaji habis sebelum hujung bulan?" | 6.5 s |
| 3 | Business Starter Kit ($12): "Siapa berhutang dengan anda? Ke mana duit pergi?" | 7 s |
| 4 | Cash Flow Rescue ($25): "Ada jualan, tapi masih tak cukup tunai?" | 7 s |
| 5 | Fresh Grad Job-Hunt Playbook ($5): "Mohon merata-rata. Tiada balasan?" | 7 s |
| 6 | The Next Step After the Interview Invitation ($11): "Dapat panggilan temu duga. Lepas ni apa?" | 7 s |
| 7 | Ramadan Planner 2027 ($5): "Ramadan dijangka bermula sekitar 8 Februari." | 7 s |
| 8 | When Everyone Leaves, Start Again ($7): "Bila semua orang pergi, mula semula." | 6.5 s |
| 9 | CTA: "Mana satu yang anda perlukan? Komen nombor slaid di bawah." | 6.5 s |

Semua angka dan isi diambil dari halaman produk Gumroad sendiri. Tukar slaid 7 selepas Ramadan bermula.

## Kapsyen (tampal semasa siar)
7 buku kerja & spreadsheet untuk perkara yang datang setiap bulan: gaji, kerja pertama, temu duga, bisnes kecil, Ramadan dan mula semula. Dari $5, muat turun segera. Mana satu yang anda perlukan? Komen nombor slaid. Pautan di bio.

## Bina semula
    node gumroad-ads/carousel-ms/check.cjs                           # semak tata letak semua slaid
    node gumroad-ads/carousel-ms/build.cjs gumroad-ads/carousel-ms/out   # rakam video tanpa suara + masa SFX
    python3 gumroad-ads/carousel-ms/make_audio.py gumroad-ads/carousel-ms/out/events.json gumroad-ads/carousel-ms/out/audio
Kemudian gabungkan audio dengan ffmpeg (lihat sejarah sesi). Teks slaid ada dalam `carousel.html` (SLIDES).
