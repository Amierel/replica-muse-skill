---
name: replica-brand
description: >-
  Memberi nama dan brand baru untuk clone: nama, palet, brief logo, dan
  suara brand — lalu menyapu seluruh codebase sampai tidak ada nama,
  domain, atau warna aplikasi asli yang tersisa. Dipakai setelah
  replica-entrepreneur, atau saat Amir bilang "beri nama aplikasinya",
  "buatkan brand-nya", atau "pastikan tidak ada bekas aplikasi aslinya".
---

# replica-brand

Membaca `replica/fixes.md` (sudut positioning dari replica-entrepreneur),
`replica/design/tokens.json`, dan seluruh codebase clone. Menulis
`replica/brand.md`.

**Cara kerja di Muse:** skill ini dijalankan oleh divisi Desain & Video
(Yuzuriha). Amir memberi perintah ke Senku, Senku mendelegasikan ke
Yuzuriha, Yuzuriha melapor ke Senku, Senku melakukan QC, lalu Senku
melapor ke Amir.

Tool di folder skill ini:

```bash
python3 sweep.py . --avoid "Nama Aplikasi Asli"
```

Tool ini hanya memakai Python standard library dan tidak menyentuh network.
`--avoid` boleh diulang untuk beberapa istilah. Deploy tidak boleh jalan
selama sweep masih menemukan sesuatu.

## Aturan

- **Nama baru, sungguh baru.** Jangan memakai nama aplikasi asli, variasinya,
  atau nama yang membingungkan orang dengan aplikasi asli.
- **Palet baru.** Palet dari replica-design diganti menjadi palet Amir
  sendiri. Warna aplikasi asli tidak boleh tertinggal sebagai warna utama.
- **Logo dan kata-kata baru.** Brief logo ditulis fresh, suara brand
  ditulis dari sudut positioning — bukan dari copy aplikasi asli.
- **Sweep sampai bersih.** Jalankan `sweep.py` dan perbaiki semua temuan
  sampai tool melaporkan bersih. Jangan melewati temuan dengan alasan
  "tidak kelihatan pengguna".
- **Cek yang harus dijalankan.** Tulis daftar cek merek dan domain yang
  harus dijalankan Amir (atau pengacara) sebelum launch, dan jangan
  mengklaim sudah dicek kalau belum.

## Langkah 1: pilih nama

Ajukan 3–5 opsi nama, masing-masing dengan alasan (cocok dengan sudut
positioning, mudah diucapkan, mudah dieja). Untuk setiap opsi, tulis cek
yang harus dijalankan: ketersediaan domain, pencarian merek, dan bentrok
dengan aplikasi lain. Minta Amir memilih satu — Senku tidak memutuskan
nama sendiri.

## Langkah 2: palet dan logo

Tentukan palet baru (peran warna seperti di replica-design, dengan nilai
baru), lalu tulis brief logo: bentuk, gaya, apa yang harus dihindari,
dan contoh pemakaian. Logo dibuat oleh Desain dari brief ini, bukan
diambil dari mana pun.

## Langkah 3: suara brand

Tulis suara brand dalam beberapa kalimat: bagaimana aplikasi berbicara
kepada pengguna (formal/santai, singkat/detail), contoh sapaan, contoh
pesan error, dan contoh email. Semua kalimat ditulis fresh.

## Langkah 4: terapkan ke codebase

Ganti nama, palet, dan kata-kata di seluruh codebase, landing page, dan
dokumen. Perbarui `replica/design/tokens.json` ke palet baru dan catat
perubahannya.

## Langkah 5: sweep

Jalankan `sweep.py` dengan nama, domain, dan warna aplikasi asli sebagai
istilah yang dihindari. Perbaiki semua temuan — termasuk yang tersembunyi
di dalam nama identifier. Ulangi sampai bersih. Kalau ada temuan yang
tidak bisa dihapus (misalnya nama paket pihak ketiga yang memang begitu),
catat alasannya dan minta persetujuan Senku.

## Output

`replica/brand.md` (nama terpilih, palet baru, brief logo, suara brand,
daftar cek merek/domain), token desain yang diperbarui, dan hasil sweep
yang bersih. Langkah berikutnya: `replica-launch`.

Laporkan hasil ke Senku untuk QC sebelum lanjut ke skill berikutnya.
