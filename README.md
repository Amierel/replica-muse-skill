# Replica untuk Muse

Sebelas skill Muse yang membantu membuat ulang aplikasi — memetakan
aplikasi yang sudah ada, membaca keluhan nyata penggunanya, lalu
membangun versi sendiri yang lebih baik, menguji, memberi brand baru,
dan meluncurkan.

Gratis, lisensi MIT, tanpa signup, tanpa API key, tanpa pip install.
Tool Python-nya hanya memakai Python standard library dan tidak
menyentuh network (butuh Python 3.8+).

> **Terinspirasi dari** replica-skill karya Jake Schincariol (MIT).
> Paket ini adalah tulis-ulang bersih (clean-room) untuk Muse: semua
> teks skill dan semua kode tool ditulis ulang dari nol berdasarkan
> metode yang sama, disesuaikan dengan cara kerja Muse dan tim
> Kerajaan Sains. Bukan salinan repo aslinya.

---

## Cara instal di Muse

1. Salin folder `replica-*` ke `~/workspace/custom-skills/`:

```bash
cp -r replica-muse/replica-* ~/workspace/custom-skills/
```

2. Beri tahu Senku bahwa skill baru sudah terpasang, supaya Senku
   mendelegasikannya ke divisi yang tepat.
3. Tidak ada langkah lain. Tidak ada pip install, tidak ada API key.

> Catatan: skill ini **belum** terpasang otomatis. Pemasangan ke
> `~/workspace/custom-skills/` adalah langkah terpisah setelah QC Senku.

## Cara pakai

Jalankan skill berurutan. Setiap skill membaca hasil skill sebelumnya
dari folder `replica/` di proyek yang dikerjakan.

```
recon -> architect -> design -> build -> backend -> test -> diff
  -> entrepreneur -> brand -> launch -> deploy
```

| skill | yang dilakukan | divisi |
| --- | --- | --- |
| replica-recon | Memetakan layar, alur, komponen, model data, matriks fitur | Riset (Chrome) |
| replica-architect | Memilih stack, skema database, API, urutan build | Coding (Kaseki) |
| replica-design | Sistem desain: token warna, tipografi, spacing, komponen | Desain (Yuzuriha) |
| replica-build | Membangun layar demi layar dari peta recon | Coding (Kaseki) |
| replica-backend | Auth, database, pembayaran, integrasi | Coding (Kaseki) |
| replica-test | Rencana tes, jalankan alur, laporkan bug | Coding + QC Senku |
| replica-diff | Skor parity fitur dan layout vs aplikasi asli | Senku (QC) |
| replica-entrepreneur | Baca review asli, ranking keluhan, sudut positioning | Riset (Chrome) |
| replica-brand | Nama, palet, logo brief, sapu nama asli | Desain (Yuzuriha) |
| replica-launch | Landing page, harga, listing toko aplikasi | Riset + Desain |
| replica-deploy | Preflight, DNS, rilis ke domain Amir | Coding (Kaseki) |

Skill boleh juga dijalankan sendiri. Misalnya hanya
`replica-entrepreneur` pada aplikasi yang sedang dipertimbangkan
adalah cara yang bagus untuk menilai apakah aplikasi itu layak di-clone.

Alur perintah mengikuti SOP Kerajaan Sains: Amir → Senku → divisi →
lapor ke Senku → QC Senku → lapor ke Amir. Keputusan akhir selalu di
tangan Amir.

## Contoh pemakaian (contoh saja, bukan riset sungguhan)

**GuruCerdas vs aplikasi admin guru pesaing:**

1. `replica-recon` memetakan aplikasi pesaing dari halaman publiknya:
   layar apa saja, alur apa saja, fitur apa yang dikunci berbayar.
2. `replica-entrepreneur` membaca review guru di toko aplikasi dan
   menemukan keluhan terbanyak — misalnya harga per guru yang melonjak
   dan modul ajar yang harus diketik manual.
3. `replica-brand` dan `replica-launch` mengubah temuan itu menjadi
   sudut positioning GuruCerdas: dokumen dinas yang jadi otomatis
   dari satu form, dengan harga yang jelas.

Contoh ini hanya ilustrasi alur kerja. Tidak ada riset sungguhan yang
dilakukan untuk menulis contoh ini, dan tidak ada data review asli
yang dipakai di repo ini.

## Tool Python

Enam tool, semuanya standard library saja:

| tool | fungsi |
| --- | --- |
| `replica-diff/parity.py` | Skor parity dari `features.csv` (must/should/could, partial setengah, skip tidak dinilai) |
| `replica-diff/imgdiff.py` | Bandingkan layout dua screenshot PNG lewat edge map (warna diabaikan) |
| `replica-entrepreneur/reviews.py` | Kelompokkan review ke tema dan ranking keluhannya |
| `replica-design/contrast.py` | Cek kontras WCAG dari `tokens.json` |
| `replica-brand/sweep.py` | Cari nama/domain aplikasi asli di codebase, termasuk di dalam identifier |
| `replica-launch/listing.py` | Cek batas toko aplikasi dan nama asli di listing |

Setiap tool punya `--help`. Jalankan tesnya dengan:

```bash
python3 -m unittest discover -s tests -v
```

## Aturan clean-room (baca dulu sebelum memakai)

Paket ini membangun ulang **fungsi dan pola UX**, bukan milik aplikasi
asli. Yang tidak boleh dilakukan:

- Menyalin kode sumber, logo, teks, gambar, atau aset aplikasi asli.
- Login ke akun orang lain, melewati paywall, atau membaca bundle JS
  dan panggilan network aplikasi asli.
- Mengarang review, kutipan, rating, atau jumlah. Setiap kutipan harus
  verbatim dan bertautan ke sumbernya.
- Merilis tanpa rebrand: nama, palet, logo, dan kata-kata harus baru,
  dan sweep harus bersih.

"Clone aplikasi apa pun" artinya fitur dan alurnya — bukan konten,
jaringan pengguna, atau lisensi yang dimiliki aplikasi itu.

## Peringatan hukum

Jalankan cek merek dan domain yang tercantum di `replica-brand`,
baca syarat layanan dari semua yang dipakai, dan konsultasikan dengan
pengacara sebelum menjual bila ada uang yang dipertaruhkan. Ini bukan
nasihat hukum.

Hasil clone tergantung kompleksitas aplikasi: aplikasi booking mungkin
hitungan minggu, mesin spreadsheet bukan proyek clone. `replica-recon`
mengukur ukuran dengan jujur sebelum mulai, dan `replica-diff` memberi
angka nyata, bukan kesan.

## File

```
replica-recon/         SKILL.md, recon-map.md, features.csv
replica-architect/     SKILL.md, architecture.md
replica-design/        SKILL.md, tokens.json, contrast.py
replica-build/         SKILL.md
replica-backend/       SKILL.md
replica-test/          SKILL.md, test-plan.md, bug-report.md
replica-diff/          SKILL.md, imgdiff.py, parity.py
replica-entrepreneur/  SKILL.md, reviews.py, themes.json
replica-brand/         SKILL.md, sweep.py
replica-launch/        SKILL.md, listing.py, listing.example.json
replica-deploy/        SKILL.md, preflight.md
tests/                 tes untuk setiap tool
```

File kerja Amir sendiri tinggal di `replica/` di proyek yang dikerjakan.
Skill-skill ini saling membaca dari folder itu.

## Lisensi

MIT. Lihat file `LICENSE`. Pemegang hak cipta: Amierel.

---

## English summary (short)

Eleven Muse skills that clone any app, clean-room style: reverse-engineer
it, rebuild it, test it, fix what its users hate, rebrand it, and ship it.
A clean-room rewrite for Muse, inspired by replica-skill by Jake
Schincariol (MIT). Free, MIT licensed, no signup, no API key. Python
tools use only the standard library. Install by copying the `replica-*`
folders into Muse's custom-skills directory.
