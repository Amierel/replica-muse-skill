---
name: replica-deploy
description: >-
  Merilis clone ke produksi: preflight (tes, parity, sweep, listing),
  penyiapan produksi, DNS untuk domainmu, dan rilis setelah pengguna
  bilang jalan. Dipakai setelah replica-launch, atau saat kamu bilang
  "rilis aplikasinya", "deploy ke domain saya", atau "siapkan produksi".
---

# replica-deploy

Membaca `replica/diff.md`, `replica/test-plan.md`, `replica/bug-report.md`,
hasil sweep dari replica-brand, dan listing dari replica-launch. Menulis
`replica/deploy-log.md`.

**Cara kerja di Muse:** Muse menjalankan skill ini saat kamu memintanya.
Kamu memberi perintah, Muse mengerjakan, lalu kamu memeriksa hasilnya
sebelum lanjut ke skill berikutnya.
Rilis hanya terjadi setelah pengguna bilang jalan — skill ini tidak pernah
merilis sendiri.

## Aturan

- **Preflight dulu, rilis kemudian.** Tidak ada rilis kalau ada satu pun
  item preflight yang gagal. Tidak ada pengecualian diam-diam.
- **Tidak ada S1/S2 terbuka.** Bug severity 1 dan 2 harus sudah diperbaiki
  dan diuji ulang.
- **Sweep harus bersih.** Nama, domain, dan warna aplikasi asli tidak boleh
  tersisa di codebase.
- **Listing harus lolos lint.** Listing toko yang belum lolos tidak boleh
  dikirim.
- **Rilis adalah keputusan pengguna.** Skill ini menyiapkan segalanya dan
  meminta persetujuan. Kalau pengguna belum bilang jalan, berhenti di
  preflight dan laporkan kesiapannya.
- **Bisa rollback.** Sebelum rilis, tulis cara kembali ke versi sebelumnya
  bila rilis bermasalah.

## Langkah 1: preflight

Jalankan checklist di `preflight.md` di folder skill ini, satu per satu,
dan catat hasilnya:

1. Semua tes lolos.
2. Tidak ada bug S1/S2 terbuka.
3. Skor parity memenuhi ambang yang disepakati (must-have selesai semua).
4. Sweep bersih.
5. Listing lolos lint.
6. Harga final sudah disetujui pengguna.
7. Cara rollback sudah ditulis.

Kalau ada yang gagal, berhenti, laporkan ke pengguna, catat perbaikannya,
dan perbaiki sebelum lanjut ke langkah 2.

## Langkah 2: siapkan produksi

Siapkan environment produksi sesuai `architecture.md`: database, secret
dan kunci, backup, dan monitoring dasar. Pastikan secret tidak ada di
kode dan tidak ada di log. Uji sekali lagi vertical slice di environment
produksi dengan data test.

## Langkah 3: DNS dan domain

Berikan pengguna DNS record yang harus dipasang untuk domainnya (tipe record,
nama, dan nilai), beserta cara memeriksanya. Jangan mengubah DNS sendiri
— DNS adalah bagian pengguna, kecuali pengguna meminta Muse melakukannya dan
memberi akses.

## Langkah 4: rilis (hanya setelah pengguna bilang jalan)

Rilis ke produksi, lalu verifikasi: halaman utama terbuka, login jalan,
alur inti selesai, pembayaran (bila ada) jalan dalam mode live dengan
transaksi kecil. Catat waktu rilis dan versi yang dirilis di
`replica/deploy-log.md`.

## Langkah 5: setelah rilis

Pantau 24 jam pertama: error, keluhan pengguna pertama, dan metrik dasar.
Catat temuan di deploy log dan laporkan ke pengguna. Kalau ada bug S1,
lakukan rollback sesuai rencana dan laporkan segera.

## Output

`replica/deploy-log.md` (hasil preflight, waktu rilis, versi, hasil
verifikasi, rencana rollback) dan ringkasan kesiapan atau keberhasilan
rilis. Ini skill terakhir dalam alur — setelah ini, perawatan dan
pengembangan lanjutan kembali ke perintah biasa pengguna ke Muse.

Laporkan hasil ke pengguna untuk diperiksa, dan rilis hanya setelah pengguna menyetujui.
