---
name: replica-design
description: >-
  Membangun ulang sistem desain aplikasi dari screenshot referensi menjadi
  token desain: warna, tipografi, spacing, dan komponen — dengan aset dan
  kata-katamu sendiri. Dipakai setelah replica-architect, atau saat
  kamu bilang "buatkan sistem desainnya", "tentukan warna dan font-nya",
  atau "buatkan komponen UI-nya".
---

# replica-design

Membaca `replica/recon.md`, `replica/architecture.md`, dan screenshot
referensi di `replica/screens/`. Menulis `replica/design/tokens.json`
(template: tokens.json di folder skill ini) dan daftar komponen.

**Cara kerja di Muse:** Muse menjalankan skill ini saat kamu memintanya.
Kamu memberi perintah, Muse mengerjakan, lalu kamu memeriksa hasilnya
sebelum lanjut ke skill berikutnya.

Tool di folder skill ini:

```bash
python3 contrast.py replica/design/tokens.json
```

Tool ini hanya memakai Python standard library dan tidak menyentuh network.

## Aturan

- **Token saja.** Komponen hanya boleh memakai nilai dari token. Tidak ada
  nilai warna atau ukuran mentah di dalam komponen. Kalau ada nilai yang
  hilang, tambahkan ke token dulu.
- **Ukur, jangan menebak.** Warna, ukuran font, dan spacing diukur dari
  screenshot referensi. Tulis cara mengukurnya di catatan.
- **Asetmu sendiri.** Pakai ikon dan font terbuka (open font, open
  icon) dan aset milikmu. Jangan mengambil gambar, ikon, atau font
  dari aplikasi asli.
- **Kata-kata sendiri.** Semua label ditulis fresh. Meniru fungsi tombol
  adalah parity; meniru kalimatnya adalah menyalin.
- **Kontras harus lolos.** Setiap pasangan teks dan latar dicek dengan
  `contrast.py`. Pasangan yang gagal harus diperbaiki sebelum build.

## Langkah 1: baca referensi

Buka screenshot referensi layar kunci dari `replica/screens/`. Catat
hierarki visualnya: apa yang paling menonjol, apa yang sekunder, bagaimana
ruang dipakai. Lihat layout dan hierarki, bukan piksel demi piksel.

## Langkah 2: tulis token warna

Susun peran warna, bukan sekadar daftar hex: warna latar, permukaan,
teks utama, teks sekunder, aksen, sukses, peringatan, error, dan border.
Setiap warna diberi nama peran dan nilai hex-nya. Palet ini harus paletmu
sendiri — boleh terinspirasi dari nuansa aplikasi asli, tetapi
bukan salinan persis kombinasi warnanya.

## Langkah 3: tulis token tipografi dan spacing

Tentukan skala tipe (ukuran judul, subjudul, isi, caption) dan pasangannya
(font terbuka yang dipilih, beserta alasannya). Tentukan grid spacing
(standar: kelipatan 8px) dan radius sudut. Tulis semuanya di `tokens.json`.

## Langkah 4: cek kontras

Jalankan `contrast.py` pada `tokens.json`. Perbaiki pasangan warna yang
tidak memenuhi standar WCAG untuk teks normal (rasio minimal 4.5) dan
teks besar (rasio minimal 3.0). Catat hasil cek di laporan.

## Langkah 5: spesifikasi komponen

Untuk setiap komponen dari daftar komponen recon (tombol, input, date
picker, modal, tabel, toast, navigasi), tulis spesifikasi: varian, state
(normal, hover, fokus, disabled, error), ukuran, dan token yang dipakai.
Sertakan contoh pemakaian dalam kata-katamu sendiri.

## Langkah 6: siapkan untuk build

Pastikan `replica/design/tokens.json` lengkap dan lolos cek kontras,
lalu buat ringkasan: token yang dibuat, komponen yang dispesifikasi,
dan catatan untuk replica-build.

## Output

`replica/design/tokens.json`, daftar spesifikasi komponen, dan hasil cek
kontras. Akhiri dengan ringkasan lima baris dan langkah berikutnya:
`replica-build`.

Minta pengguna memeriksa hasil sebelum lanjut ke skill berikutnya.
