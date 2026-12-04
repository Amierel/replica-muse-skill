---
name: replica-backend
description: >-
  Menambahkan auth, database, pembayaran, dan integrasi ke clone: sign up,
  login, penyimpanan data, pembayaran, dan API pihak ketiga lewat API resmi.
  Dipakai setelah replica-build (atau bersamaan dengan vertical slice),
  atau saat Amir bilang "tambahkan login", "sambungkan database",
  "tambahkan pembayaran", atau "integrasikan kalender/email".
---

# replica-backend

Membaca `replica/recon.md`, `replica/architecture.md`, dan kode yang
sudah dibangun replica-build. Menggantikan data layer palsu dengan yang
nyata, tanpa mengubah kode layar.

**Cara kerja di Muse:** skill ini dijalankan oleh divisi Coding (Kaseki).
Amir memberi perintah ke Senku, Senku mendelegasikan ke Kaseki, Kaseki
melapor ke Senku, Senku melakukan QC, lalu Senku melapor ke Amir.

## Aturan

- **API resmi saja.** Integrasi pihak ketiga hanya lewat dokumentasi API
  resmi mereka, dengan kunci milik Amir sendiri. Jangan memakai endpoint
  privat atau tidak terdokumentasi.
- **Kunci tidak pernah masuk ke kode.** Kunci API, kata sandi, dan token
  disimpan di environment / secret store, tidak pernah di-commit dan
  tidak pernah ditulis di chat.
- **Data Amir tetap milik Amir.** Jangan mengirim data pengguna ke layanan
  yang tidak diperlukan. Tulis di laporan layanan apa saja yang menerima
  data apa.
- **Validasi di server.** Semua aturan penting (misalnya slot tidak boleh
  ganda, harga tidak boleh diubah dari client) ditegakkan di server,
  bukan hanya di layar.
- **Jangan merusak layar.** Mengganti data layer palsu dengan yang asli
  tidak boleh mengubah tanda tangan fungsi yang dipakai layar.

## Langkah 1: auth

Bangun sign up dan login sesuai keputusan di `architecture.md`: email +
kata sandi, login Google, atau tanpa login. Simpan kata sandi dengan
hash yang kuat. Atur sesi dan hak akses (siapa boleh melihat/mengubah
apa). Uji: login gagal, kata sandi salah, sesi kedaluwarsa.

## Langkah 2: database

Terapkan skema dari `architecture.md`: buat tabel/koleksi, relasi, dan
constraint. Migrasi data seed dari build ke database nyata. Uji constraint
penting (misalnya dua tamu tidak bisa memesan slot yang sama).

## Langkah 3: pembayaran

Kalau aplikasi berbayar, sambungkan penyedia pembayaran sesuai keputusan
arsitektur (misalnya Stripe, atau transfer manual untuk pasar lokal).
Alur: buat tagihan, terima pembayaran, catat status, kirim tanda terima.
Jangan pernah menyimpan nomor kartu di database sendiri. Uji dengan mode
test penyedia pembayaran sebelum menyentuh uang asli.

## Langkah 4: integrasi

Sambungkan integrasi yang ada di recon, satu per satu, dari yang paling
penting: kalender, email pengingat, penyimpanan file, dan sejenisnya.
Setiap integrasi dicatat: layanan, data yang dikirim, dan cara mematikannya.

## Langkah 5: ganti data layer palsu

Ganti implementasi palsu dengan yang nyata, dengan tanda tangan fungsi
yang sama. Jalankan ulang vertical slice end-to-end. Kalau ada layar yang
rusak, perbaiki di sini — jangan mengubah kontrak fungsi layar.

## Langkah 6: keamanan dan log

Periksa: endpoint yang butuh login benar-benar menolak tanpa login,
validasi input di semua endpoint, error tidak membocorkan isi database,
dan aktivitas penting tercatat di log. Tulis ringkasan keamanan di laporan.

## Output

Auth, database, pembayaran, dan integrasi yang sudah jalan, vertical slice
yang berjalan dengan data nyata, dan ringkasan: apa yang disambungkan,
apa yang masih palsu, dan risiko keamanan yang tersisa. Langkah
berikutnya: `replica-test`.

Laporkan hasil ke Senku untuk QC sebelum lanjut ke skill berikutnya.
