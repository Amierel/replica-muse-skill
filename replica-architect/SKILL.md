---
name: replica-architect
description: >-
  Merencanakan stack, skema database, dan API untuk clone dari peta recon:
  memilih teknologi, menulis skema, dan mengurutkan pembangunan. Dipakai
  setelah replica-recon, atau saat Amir bilang "rencanakan arsitekturnya",
  "stack apa yang dipakai", "buatkan skema database-nya", atau "urutkan
  pembangunannya".
---

# replica-architect

Membaca `replica/recon.md` dan `replica/features.csv`. Menulis
`replica/architecture.md` (template: architecture.md di folder skill ini).

**Cara kerja di Muse:** skill ini dijalankan oleh divisi Coding (Kaseki).
Amir memberi perintah ke Senku, Senku mendelegasikan ke Kaseki, Kaseki
melapor ke Senku, Senku melakukan QC, lalu Senku melapor ke Amir.

## Aturan

- **Keputusan harus beralasan.** Setiap pilihan stack disertai alasan dan
  alternatif yang ditolak beserta alasannya. Jangan memilih teknologi
  karena sedang tren.
- **Sesuaikan dengan yang sudah ada.** Kalau proyek ini untuk usaha Amir
  yang sudah berjalan (misalnya GuruCerdas: web + Google Apps Script),
  utamakan stack yang sudah dipakai Amir, kecuali ada alasan kuat untuk
  pindah.
- **Jangan over-engineering.** Proyek ukuran S tidak butuh arsitektur
  ukuran L. Pilih yang paling sederhana yang masih bisa tumbuh.
- **Tebakan tetap tebakan.** Kalau model data dari recon masih berupa
  tebakan, tulis begitu dan rencanakan validasi saat build.

## Langkah 1: baca peta recon

Baca `replica/recon.md` sampai paham: core loop, daftar layar, alur,
entitas, bagian tersulit, dan ukuran proyek (S/M/L/XL). Kalau ada bagian
recon yang tidak jelas, tanyakan ke Senku — jangan menebak diam-diam.

## Langkah 2: pilih stack

Pilih dan catat:

1. **Frontend:** framework dan bahasa (misalnya React, atau HTML/CSS/JS
   polos untuk proyek kecil).
2. **Backend:** bahasa dan framework, atau serverless / Google Apps Script
   bila cocok dengan kebutuhan Amir.
3. **Database:** jenis dan layanan (relasional, dokumen, atau spreadsheet
   sebagai database untuk proyek kecil).
4. **Auth:** cara login (email + kata sandi, Google login, atau tanpa login).
5. **Pembayaran:** bila ada (misalnya Stripe, atau transfer manual untuk
   pasar lokal).
6. **Hosting dan deploy:** tempat aplikasi akan tinggal dan cara rilisnya.

Untuk setiap pilihan, tulis satu kalimat alasan dan satu alternatif yang
ditolak.

## Langkah 3: tulis skema database

Dari model data yang disimpulkan di recon, tulis tabel/koleksi, kolom,
tipe data, relasi, dan constraint penting. Contoh constraint: dua tamu
tidak boleh memesan slot yang sama; satu guru hanya punya satu profil
aktif per semester.

Tulis juga indeks yang dibutuhkan untuk query utama (misalnya cari booking
berdasarkan tanggal).

## Langkah 4: tulis API

Daftar endpoint atau fungsi utama, dengan input, output, dan siapa yang
boleh memanggilnya. Mulai dari core loop, lalu fitur pendukung. Jangan
menulis API untuk fitur yang masuk daftar `skip` di recon.

## Langkah 5: urutkan pembangunan

Tulis urutan build yang konkret:

1. Alur inti end-to-end dulu (vertical slice).
2. Lalu layar pendukung, diurutkan berdasarkan prioritas must → should →
   could dari `features.csv`.
3. Terakhir: pembayaran, integrasi, dan polesan.

Sertakan perkiraan ukuran tiap tahap (S/M/L) dan dependensi antar tahap.

## Langkah 6: catat risiko

Tulis risiko teknis utama (misalnya sinkronisasi realtime, zona waktu,
pembayaran) dan rencana mitigasinya. Tulis juga apa yang sengaja tidak
dibangun pada versi pertama.

## Output

`replica/architecture.md` yang berisi: keputusan stack beserta alasan,
skema database, daftar API, urutan build, dan risiko. Akhiri dengan
ringkasan lima baris dan langkah berikutnya: `replica-design`.

Laporkan hasil ke Senku untuk QC sebelum lanjut ke skill berikutnya.
