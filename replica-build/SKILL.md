---
name: replica-build
description: >-
  Membangun ulang aplikasi layar demi layar dari peta recon: shell dulu,
  lalu alur inti sebagai vertical slice, lalu setiap layar dengan semua
  state-nya, sambil mencentang matriks fitur. Dipakai setelah
  replica-design, atau saat Amir bilang "bangun clone-nya", "bangun layar
  ini", "mulai coding", atau "implementasikan halaman ini".
---

# replica-build

Membaca `replica/recon.md`, `replica/architecture.md`, dan
`replica/design/`. Memperbarui `replica/features.csv` (kolom `clone`) dan
menulis `replica/build-log.md`.

**Cara kerja di Muse:** skill ini dijalankan oleh divisi Coding (Kaseki).
Amir memberi perintah ke Senku, Senku mendelegasikan ke Kaseki, Kaseki
melapor ke Senku, Senku melakukan QC, lalu Senku melapor ke Amir.

## Aturan

- **Clean room.** Setiap baris kode ditulis di sini, dari peta recon dan
  spesifikasi. Jangan pernah menempel HTML, CSS, JavaScript, SVG, atau
  gambar dari aplikasi asli, jangan memuat apa pun dari domain atau CDN-nya,
  jangan "lihat source lalu sesuaikan".
- **Kata-kata sendiri.** Tulis setiap label, tombol, empty state, dan email
  dengan kata-kata baru. Meniru apa yang dilakukan tombol adalah parity.
  Meniru kalimatnya adalah menyalin.
- **Token saja.** Tidak ada nilai hex atau piksel mentah di komponen. Kalau
  ada nilai yang hilang, tambahkan ke token.
- **Kode bersih dan siap jalan.** Tanpa placeholder yang terpotong, sesuai
  standar kerja Kaseki: kode modular, komentar singkat pada logika utama.

## Langkah 1: shell

Buat routing untuk semua layar di inventaris (halaman stub tidak apa-apa),
layout (navigasi, header, sidebar), token yang sudah terhubung, komponen
primitif dari replica-design, dan data seed agar layar punya sesuatu yang
nyata untuk ditampilkan. Commit pertama.

## Langkah 2: vertical slice

Bangun core loop dari peta recon secara end-to-end sebelum yang lain.
Contoh untuk aplikasi booking: buat tipe acara, buka halaman publik,
pesan slot, lihat di dashboard. Jelek tidak apa-apa. Yang penting jalan.
Kalau replica-backend belum jalan, pakai data layer palsu dengan
tanda tangan fungsi yang sama, supaya menggantinya dengan yang asli
tidak mengubah kode layar.

## Langkah 3: layar demi layar

Kerjakan sesuai urutan di `architecture.md`. Untuk setiap layar:

1. Baca barisnya di peta recon: tujuan, komponen, state, alur yang lewat.
2. Lihat screenshot referensi untuk layout dan hierarki. Bukan untuk piksel.
3. Bangun dengan komponen primitif. Data nyata dari data layer.
4. **Semua state:** kosong, loading (skeleton, bukan spinner, kalau
   aplikasi asli begitu), terisi, error, tanpa izin, konten panjang
   (nama 60 karakter), lebar mobile.
5. Dasar-dasar, setiap kali: HTML semantik, label pada input, bisa
   dijangkau keyboard, fokus terlihat, gambar dengan alt text.
6. Set baris yang cocok di `features.csv` menjadi `yes` atau `partial`
   (dengan catatan).
7. Screenshot layar di viewport yang sama dengan referensi ke
   `replica/clone-screens/S07.png` untuk replica-diff.
8. Satu commit per layar.

## Definisi selesai, per layar

- [ ] semua state dari peta recon, plus kosong, error, dan loading
- [ ] bekerja di lebar 390px dan 1440px
- [ ] hanya dengan keyboard: alur bisa diselesaikan
- [ ] tidak ada error di console
- [ ] tidak ada teks yang dipinjam dari aplikasi asli
- [ ] features.csv diperbarui
- [ ] screenshot disimpan untuk diff

## Langkah 4: build log

Tulis `replica/build-log.md`, satu baris per layar: ID, tanggal, selesai
atau partial, apa yang kurang, apa yang ternyata lebih sulit dari dugaan.
Kalau ada fitur yang ternyata lebih besar dari perkiraan, tulis di log
dan di chat. Jangan diam-diam mengirim setengahnya.

## Kalau mentok soal cara kerja sesuatu

Kembali ke aplikasi asli sebagai pengguna: baca artikel bantuannya, tonton
video walkthrough publiknya, pakai akun Amir sendiri. Jangan menggali
kode atau panggilan network-nya. Lalu bangun versi sendiri dari perilaku
itu.

## Output

Layar yang dibangun, matriks fitur yang diperbarui, screenshot yang
disimpan, dan ringkasan: layar selesai dari total, must-have selesai
dari total, apa berikutnya. Lalu `replica-backend` kalau data layer
masih palsu, atau `replica-test` kalau sudah nyata.

Laporkan hasil ke Senku untuk QC sebelum lanjut ke skill berikutnya.
