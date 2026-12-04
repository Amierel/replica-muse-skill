---
name: replica-entrepreneur
description: >-
  Membaca apa yang dikatakan pengguna asli aplikasi di review publik
  (toko aplikasi, G2, Capterra, Trustpilot, Reddit, Hacker News, papan
  permintaan fitur), meranking apa yang mereka benci dan apa yang hilang,
  lalu mengubahnya menjadi rencana perbaikan dan sudut positioning yang
  bisa dijual. Dipakai setelah replica-diff, atau saat Amir bilang "apa
  yang dibenci pengguna X", "baca review-nya", "cari celahnya", "bagaimana
  supaya versiku lebih bagus", atau "apakah aplikasi ini layak di-clone".
---

# replica-entrepreneur

Clone yang sama persis dengan aslinya tidak punya alasan untuk ada.
Skill ini mencari alasannya: apa yang dibenci pengguna aplikasi asli,
dengan kata-kata mereka sendiri, lalu memperbaikinya di versi Amir.

**Cara kerja di Muse:** skill ini dijalankan oleh divisi Riset (Chrome).
Amir memberi perintah ke Senku, Senku mendelegasikan ke Riset, Riset
melapor ke Senku, Senku melakukan QC, lalu Senku melapor ke Amir.

Tool di folder skill ini:

```bash
python3 reviews.py replica/reviews.csv --out replica/feedback.md
```

Tool ini hanya memakai Python standard library dan tidak menyentuh network.
Tema pengelompokan dibaca dari `themes.json` di folder skill ini — sesuaikan
temanya dengan kategori aplikasi sebelum menjalankan tool.

## Aturan — tidak bisa ditawar

- **Jangan pernah mengarang.** Tidak ada review, kutipan, rating, jumlah,
  pengguna, atau sumber yang dibuat-buat. Kalau ada sumber yang tidak bisa
  dijangkau, sampaikan dan lanjut ke sumber lain. Kalau hanya ada 14
  review, tulis 14.
- **Setiap kutipan verbatim dan bertautan.** Disalin persis dari halaman,
  disertai URL review atau thread-nya. `reviews.py` membuang baris tanpa
  tautan.
- **Membaca, bukan scraping.** Baca halaman review seperti orang biasa,
  lewat browser, dan salin barisnya ke sheet. Tidak ada library scraping
  terhadap toko atau situs review yang syaratnya melarang. Feed dan API
  publik resmi boleh dipakai sesuai syaratnya.
- **Tidak ada review palsu, selamanya.** Bukan untuk aplikasi Amir, bukan
  untuk menjatuhkan aplikasi lain. Di banyak negara hal itu melanggar hukum.
- **Review bukan testimoni.** Kata-kata reviewer adalah bahan riset.
  Jangan menaruhnya di landing page.

## Langkah 1: kumpulkan

Targetkan 100+ review dari minimal 3 sumber, yang terbaru dulu:

| sumber | tempat |
| --- | --- |
| App Store | halaman aplikasi, Ratings and Reviews, See All; atau feed RSS resmi |
| Google Play | listing, See all reviews, urutkan terbaru |
| G2, Capterra, Trustpilot | halaman review produk, sertakan rating 1–3 juga |
| Reddit | cari "X alternative", "switched from X", "X sucks", "X vs" |
| Hacker News | pencarian situs atau API publiknya, query yang sama |
| papan permintaan fitur aplikasi asli | roadmap atau board publik dan jumlah vote-nya |
| changelog aplikasi asli | apa yang sudah mereka kirim, supaya Amir tidak "memperbaiki" yang sudah diperbaiki |

Setiap baris di `replica/reviews.csv`: `source,url,date,rating,text`,
teks disalin persis. Baca juga review bintang 3 dan 4. "Suka, tapi..."
adalah tempat perbaikan terbaik bersembunyi.

## Langkah 1b: jalur "tidak ada review"

Kalau setelah mencari di 3+ sumber total review yang terkumpul **kurang
dari 10**, berhenti di sini — jangan lanjut ke ranking keluhan.

1. Tulis di `replica/fixes.md`: **"Tidak ada bukti keluhan"** — sebutkan
   jumlah review yang ditemukan, sumber yang sudah dicari, dan tanggal
   pencarian. Jangan mengarang keluhan untuk mengisi kekosongan.
2. Beralih ke **analisis model bisnis pesaing** sebagai pengganti, dari
   sumber publik yang sama: harga dan cara bayarnya (sekali bayar,
   langganan, token, gratis), batasan (kuota, jumlah dokumen, jumlah
   pengguna), dan syarat (butuh API key sendiri, butuh akun tertentu,
   batasan perangkat). Setiap poin diberi label **INFERENSI** — ini
   dugaan dari model bisnisnya, bukan keluhan pengguna — dan disertai
   sumbernya.
3. Lanjutkan ke Langkah 5 (sudut positioning) hanya dari inferensi itu,
   dengan kelemahan buktinya ditulis jujur. Langkah 3 (tiga daftar) dan
   Langkah 4 (rencana perbaikan) dilewati karena tidak ada bukti
   keluhan yang bisa diranking. Laporkan hasilnya ke Senku untuk QC
   seperti biasa.

Testimoni di situs pesaing sendiri bukan review independen dan tidak
boleh dipakai sebagai bukti keluhan — paling jauh sebagai bahan
pujian pesaing, dan itu pun ditandai sumbernya.

## Langkah 2: ranking

Jalankan `reviews.py` pada `replica/reviews.csv`. Tool mengelompokkan
review ke tema, memberi bobot lebih pada rating rendah dan review terbaru,
menandai tema dengan kurang dari 3 review atau hanya dari satu sumber
sebagai tipis, dan menampilkan rating rendah yang tidak cocok dengan tema
apa pun. Baris yang isinya pujian (kata positif, tanpa kata keluhan)
dilaporkan terpisah sebagai **pujian**, bukan keluhan. Baris dengan kata
negasi dalam kalimat yang juga memuji (mis. "tidak bisa berpindah tab"
sebagai pujian anti-curang) tidak dihitung sebagai keluhan, tapi ditandai
untuk ditinjau manual — baca daftar itu dengan tangan.

## Langkah 3: tiga daftar

Dari `feedback.md`, tulis tiga daftar terurut. Setiap item: masalah dalam
satu baris, berapa review, berapa sumber, satu atau dua kutipan bertautan.

1. **Yang mereka benci.** Keluhan tentang hal yang dilakukan aplikasi.
2. **Yang hilang.** Fitur yang diminta orang dengan menyebut namanya.
3. **Yang belum terpecahkan.** Pekerjaan atau kelompok yang diabaikan
   aplikasi ("tidak dibuat untuk tim", "tidak berguna untuk terapis").
   Ini menjadi positioning.

Tema tipis ditulis sebagai tipis. Jangan menyajikan tiga komentar marah
di Reddit sebagai tren.

## Langkah 4: rencana perbaikan

Pilih 5–8 teratas berdasarkan bukti dikali murahnya memperbaikinya.
Untuk setiap item: apa yang dibangun atau diubah, ukuran (S/M/L), skill
mana yang mengerjakannya, dan buktinya. Tambahkan setiap item ke
`replica/features.csv` sebagai baris baru dengan `original` diisi `no`.
Keluhan harga dan penagihan diteruskan ke `replica-launch`.

## Langkah 5: sudut positioning

Tiga opsi positioning, masing-masing berpijak pada tema teratas:

```
Untuk {{siapa}} yang {{membenci hal ini tentang aplikasi asli, dengan kata sederhana}},
{{aplikasi Amir}} {{melakukan hal ini sebagai gantinya}}.
Bukti: {{tema}}, {{n}} review dari {{n}} sumber.
```

Rekomendasikan satu. Sudut ini menggerakkan nama dan suara di
replica-brand dan hero di replica-launch. Jangan menaruh nama aplikasi
asli di nama aplikasi, iklan, atau listing Amir. Halaman perbandingan
faktual adalah pertanyaan hukum untuk pengacara di negara Amir.

## Output

`replica/reviews.csv`, `replica/feedback.md`, `replica/fixes.md` (tiga
daftar, rencana perbaikan, sudut positioning), baris baru di
`features.csv`, dan ringkasan yang menyebutkan ukuran sampel. Langkah
berikutnya: `replica-brand`.

Laporkan hasil ke Senku untuk QC sebelum lanjut ke skill berikutnya.
