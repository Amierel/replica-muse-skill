---
name: replica-recon
description: >-
  Memetakan aplikasi yang mau dibuat ulang menjadi peta recon: inventaris
  layar, alur pengguna, daftar komponen, model data yang disimpulkan, dan
  matriks fitur — dari halaman publik, screenshot, listing toko aplikasi,
  help center, dan akun Amir sendiri. Langkah pertama paket Replica.
  Dipakai saat Amir bilang "clone aplikasi ini", "aplikasi X itu cara
  kerjanya bagaimana", "petakan aplikasi X", "aku mau bikin versiku
  sendiri dari X", atau mengirim URL / tautan toko aplikasi dan minta
  dibuat ulang.
---

# replica-recon

Semua skill lain di paket ini berdiri di atas apa yang ditulis skill ini.
Peta recon yang buruk menghasilkan clone yang buruk, jadi kerjakan langkah
ini dengan teliti dan jangan terburu-buru.

**Cara kerja di Muse:** skill ini dijalankan oleh divisi Riset (Chrome).
Amir memberi perintah ke Senku, Senku mendelegasikan ke Riset, Riset
melapor ke Senku, Senku melakukan QC, lalu Senku melapor ke Amir.

Hasil kerja disimpan di folder proyek yang dikerjakan:

```
replica/recon.md        peta recon (template: recon-map.md di folder skill ini)
replica/features.csv    matriks fitur (template: features.csv di folder skill ini)
replica/screens/        screenshot referensi aplikasi asli. Tidak pernah ikut dikirim.
```

## Aturan — dibaca dulu sebelum apa pun

Skill ini membangun ulang **fungsi dan pola UX**, dengan cara clean-room.
Ia mempelajari apa yang dilakukan aplikasi dan bagaimana pengguna bergerak
di dalamnya. Ia tidak mengambil apa pun yang dimiliki aplikasi itu.

- **Sumber publik dan akun Amir sendiri saja.** Jangan pernah login ke
  akun yang bukan milik Amir, jangan pernah meminta kata sandi, jangan
  melewati paywall atau halaman login dengan trik apa pun.
- **Membaca, bukan scraping.** Tidak ada crawler, tidak ada unduhan massal,
  tidak ada loop otomatis. Baca halaman dengan kecepatan manusia, dengan
  Amir hadir bila perlu membuka akunnya sendiri.
- **Tidak ada kode sumber, tidak ada API privat.** Jangan membaca atau
  menyimpan bundle JavaScript aplikasi, jangan decompile binary-nya, jangan
  merekam panggilan network untuk menyalin endpoint. Dokumentasi API publik
  boleh dibaca.
- **Cek syarat layanan.** Sebagian produk melarang penggunaan akun untuk
  membangun produk pesaing. Kalau akun Amir terikat syarat seperti itu,
  sampaikan ke Amir dan kerjakan hanya dari sumber publik.
- **Screenshot hanya referensi.** Screenshot disimpan di `replica/screens/`,
  dipakai untuk membandingkan layout, dan tidak pernah masuk ke clone.

## Langkah 1: tentukan scope

Tanyakan tiga hal ini, atau ajukan jawaban dan minta persetujuan Amir:

1. **Aplikasi apa, platform apa.** Web, iOS, Android, atau desktop.
2. **Slice mana.** "Seluruh aplikasi X" bukan proyek. "Fitur inti X" adalah
   proyek. Default: core loop, yaitu satu alur yang membuat pengguna membayar.
3. **Untuk siapa.** Untuk usaha Amir sendiri, untuk satu niche, atau produk
   untuk dijual.

Kalau Amir belum menjawab, jangan lanjut ke langkah 2.

## Langkah 2: daftar sumber

Susun tabel sumber dulu, setiap baris disertai URL. Urutan berdasarkan nilai:

| sumber | yang didapat |
| --- | --- |
| help center / dokumentasi | daftar fitur paling lengkap, plus pengaturan |
| halaman harga | fitur mana yang dianggap penting (yang dikunci berbayar) |
| changelog | apa yang baru ditambah, apa yang dianggap penting oleh timnya |
| listing toko aplikasi | screenshot tiap layar kunci, pitch, rating |
| video walkthrough publik | alur nyata, klik demi klik |
| situs marketing | positioning, core loop dalam kata-kata mereka |
| akun Amir sendiri | wujud aslinya, semua state, digerakkan oleh Amir |
| dokumentasi API publik | model data, hampir gratis |

Catat sumber mana yang tidak bisa diakses dan kenapa. Jangan mengarang isi
sumber yang tidak dibaca.

## Langkah 2b: cek kelengkapan situs sendiri

Sebelum memetakan pesaing lebih jauh, bandingkan halaman publik aplikasi
Amir sendiri dengan halaman publik pesaing, memakai daftar sumber yang
sama (Langkah 2):

- Apakah **daftar harga** tampil di halaman publik aplikasi Amir?
  Berapa harganya, dan apakah cara bayarnya jelas (sekali bayar,
  langganan, token)?
- Apakah **daftar fitur lengkap** tampil (untuk GuruCerdas: 17 modul)?
  Atau calon pembeli harus login / bertanya dulu untuk tahu isinya?
- Apakah ada **contoh hasil nyata** (dokumen contoh, screenshot, demo)
  seperti yang ditampilkan pesaing?

Tulis hasilnya di `replica/recon.md` sebagai temuan tersendiri, dengan
perbandingan sejajar ("pesaing menampilkan X, aplikasi Amir tidak").
Harga atau daftar fitur yang hanya berasal dari catatan Amir — dan
tidak terverifikasi di situs publik — ditandai **belum terverifikasi**,
bukan disajikan sebagai fakta publik. Temuan ini penting: recon pesaing
sekaligus mengaudit situs Amir sendiri, dan kekurangannya di sini
merugikan saat calon pembeli membandingkan.

## Langkah 3: inventaris layar

Satu baris per layar. ID stabil: S01, S02, dan seterusnya. Semua file lain
merujuk ke ID ini.

`ID | layar | rute atau cara mencapainya | tujuan | komponen kunci | state yang terlihat`

State itu penting: kosong, loading, terisi, error, izin ditolak, mobile.
State kosong yang tidak dicatat adalah state kosong yang tidak akan dibangun.

## Langkah 4: alur pengguna

F01, F02, dan seterusnya. Setiap alur adalah satu tujuan dan layar yang
dilaluinya:

```
F01 Tamu memesan janji
    S07 halaman booking -> S08 pilih waktu -> S09 isi form -> S10 terkonfirmasi
    edge: tidak ada slot minggu ini, zona waktu berbeda, slot diambil saat mengisi form
```

Hitung jumlah klik pada happy path. Angka itu menjadi angka yang harus
dikalahkan clone-nya.

## Langkah 5: komponen

Setiap bagian UI yang berulang: tombol, input, date picker, modal, tabel,
toast, navigasi. Catat nama, varian, state, dan layar yang menggunakannya.
Daftar ini menjadi daftar komponen untuk replica-design.

## Langkah 6: model data yang disimpulkan

Entitas, field, dan relasi, masing-masing disertai bukti dan tingkat
kepercayaan:

```
Booking  id, event_type_id, start_at, end_at, guest_name, guest_email,
         status (confirmed | cancelled | rescheduled), answers (json)
         bukti: field form S09, konfirmasi S10, artikel bantuan "Cancel a booking"
         kepercayaan: tinggi
```

Tandai tebakan sebagai tebakan. replica-architect akan mengubahnya menjadi
skema nyata.

## Langkah 7: matriks fitur

Tulis `replica/features.csv` (kolom: feature, area, priority, original,
clone, notes). Prioritas: must / should / could. Kolom `clone` mulai dari
`no` untuk semua baris, lalu diisi selama pembangunan. replica-diff akan
menilainya.

## Langkah 8: apa yang tidak bisa di-clone

Daftar dengan jujur sebagai baris `skip` beserta alasannya: konten berlisensi
(katalog musik, pustaka stok), jaringan dan penggunanya, data milik aplikasi,
kesepakatan partner, hardware, lisensi yang diatur (perbankan, kesehatan).
"Clone aplikasi apa pun" artinya fitur dan alurnya, bukan apa yang dimiliki
aplikasi itu.

## Langkah 9: ukur ukuran proyek

Hitung layar, alur, entitas, dan bagian sulit (realtime, sinkronisasi,
pembayaran, integrasi kalender atau email, offline). Beri ukuran: S (akhir
pekan), M (beberapa minggu), L (satu kuartal), XL (perkecil scope).
Jangan menjanjikan clone yang sempurna.

## Output

`replica/recon.md` dan `replica/features.csv`, lalu ringkasan lima baris:
core loop, jumlah layar dan alur, tiga bagian tersulit, apa yang di luar
scope, dan langkah berikutnya: `replica-architect`.

Laporkan hasil ke Senku untuk QC sebelum lanjut ke skill berikutnya.
