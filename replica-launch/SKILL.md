---
name: replica-launch
description: >-
  Menyiapkan peluncuran clone: landing page, harga, dan listing toko
  aplikasi yang sudah di-lint. Dipakai setelah replica-brand, atau saat
  Amir bilang "buatkan landing page-nya", "tentukan harganya", atau
  "siapkan listing toko aplikasinya".
---

# replica-launch

Membaca `replica/brand.md`, `replica/fixes.md` (sudut positioning dan
rencana perbaikan), dan halaman harga publik aplikasi asli. Menulis
`replica/launch/` berisi draf landing page, harga, dan listing.

**Cara kerja di Muse:** skill ini dijalankan oleh divisi Riset (Chrome)
bersama Desain & Video (Yuzuriha). Amir memberi perintah ke Senku, Senku
mendelegasikan ke kedua divisi, keduanya melapor ke Senku, Senku
melakukan QC, lalu Senku melapor ke Amir.

Tool di folder skill ini:

```bash
python3 listing.py replica/launch/listing.json
```

Tool ini hanya memakai Python standard library dan tidak menyentuh network.

## Aturan

- **Landing page dari sudut positioning.** Hero, manfaat, dan bukti
  semuanya berpijak pada tema keluhan teratas dari replica-entrepreneur,
  dengan bukti jumlah review dan sumber. Jangan mengarang testimoni.
- **Harga dari data publik.** Harga dibandingkan dengan halaman harga
  publik aplikasi asli dan dengan biaya menjalankan layanan Amir. Jangan
  mengarang harga pesaing yang tidak terlihat di halaman publik.
- **Kata-kata sendiri.** Semua teks landing page dan listing ditulis fresh.
  Jangan menyalin kalimat aplikasi asli, dan jangan menaruh nama aplikasi
  asli di listing.
- **Listing harus lolos lint.** Jalankan `listing.py` dan perbaiki semua
  temuan sebelum launch.
- **Tidak ada klaim ranking tanpa bukti.** Jangan menulis "#1", "terbaik",
  atau "teratas" kecuali ada bukti yang bisa ditunjukkan.

## Langkah 1: landing page

Tulis draf landing page berdasarkan sudut positioning: hero (untuk siapa,
apa yang dilakukan berbeda), tiga manfaat utama dengan bukti, cara kerja
dalam tiga langkah, harga, dan ajakan (call to action). Desain menyusun
tampilan dari draf ini dengan token dan brand yang baru.

## Langkah 2: harga

Tentukan harga dari tiga hal: harga publik aplikasi asli, biaya layanan
Amir, dan keluhan harga yang muncul di review (misalnya harga per kursi
yang melonjak). Tulis paket harga, apa yang termasuk, dan alasan tiap
paket. Minta persetujuan Amir — harga adalah keputusan Amir, bukan skill.

## Langkah 3: listing toko aplikasi

Tulis draf listing (judul, subjudul, deskripsi, kata kunci) sesuai contoh
di `listing.example.json` di folder skill ini. Perhatikan batas karakter
toko aplikasi: judul dan subjudul pendek, kata kunci hemat karakter,
deskripsi jelas di tiga baris pertama.

## Langkah 4: lint listing

Jalankan `listing.py` pada draf listing. Perbaiki: judul terlalu panjang,
klaim ranking, kata kunci terbuang, dan nama aplikasi asli yang masih
tersisa. Ulangi sampai lolos.

## Langkah 5: serahkan ke deploy

Serahkan landing page, harga, dan listing yang sudah lolos lint ke
replica-deploy, beserta daftar hal yang masih menunggu persetujuan Amir
(misalnya harga final dan tanggal rilis).

## Output

Draf landing page, paket harga, draf listing yang lolos lint, dan
ringkasan: sudut positioning yang dipakai, perbandingan harga, dan apa
yang masih menunggu keputusan Amir. Langkah berikutnya: `replica-deploy`.

Laporkan hasil ke Senku untuk QC sebelum lanjut ke skill berikutnya.
