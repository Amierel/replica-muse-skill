---
name: replica-test
description: >-
  Menguji clone dengan rencana tes dari alur pengguna: happy path dan edge
  case, mencatat bug berdasarkan severity sampai tidak ada bug S1 atau S2
  yang terbuka. Dipakai setelah replica-build dan replica-backend, atau
  saat Amir bilang "tes aplikasinya", "cari bug-nya", atau "buatkan rencana
  tes".
---

# replica-test

Membaca `replica/recon.md`, `replica/architecture.md`, dan
`replica/build-log.md`. Menulis `replica/test-plan.md` (template:
test-plan.md di folder skill ini) dan `replica/bug-report.md`
(template: bug-report.md di folder skill ini).

**Cara kerja di Muse:** skill ini dijalankan oleh divisi Coding (Kaseki)
bersama QC Senku. Amir memberi perintah ke Senku, Senku mendelegasikan
ke Kaseki, Kaseki melapor ke Senku, Senku melakukan QC, lalu Senku
melapor ke Amir.

## Aturan

- **Tes dari alur, bukan dari kode.** Rencana tes ditulis dari alur F01,
  F02, dan seterusnya di peta recon. Setiap alur punya happy path dan
  minimal dua edge case.
- **Bug dicatat dengan jujur.** Severity, langkah reproduksi, hasil yang
  diharapkan, dan hasil yang terjadi. Jangan menyembunyikan bug dengan
  mengubah definisi selesai.
- **Tidak ada S1/S2 terbuka saat rilis.** Bug severity 1 (aplikasi tidak
  bisa dipakai / data hilang) dan severity 2 (alur inti rusak) harus
  diperbaiki dulu. S3/S4 boleh ditunda dengan catatan.
- **Uji di dua lebar.** Setiap layar diuji di 390px dan 1440px.
- **Uji hanya dengan keyboard.** Alur inti harus bisa diselesaikan tanpa
  mouse.

## Langkah 1: tulis rencana tes

Dari peta recon, buat `replica/test-plan.md`: satu bagian per alur, berisi
happy path, edge case, dan kriteria lolos. Edge case yang wajib ada bila
relevan: zona waktu berbeda, slot diambil saat mengisi form, submit ganda,
input kosong, input sangat panjang, koneksi putus di tengah.

## Langkah 2: jalankan happy path

Jalankan setiap alur dari awal sampai akhir di clone yang sudah dibangun,
menggunakan browser Muse. Catat hasil tiap langkah: lolos atau gagal,
beserta screenshot bila gagal.

## Langkah 3: jalankan edge case

Jalankan edge case dari rencana tes. Untuk kasus yang sulit diuji manual
(misalnya slot diambil bersamaan), tulis skrip tes kecil yang ditulis
Kaseki untuk keperluan itu — jangan memakai skrip dari aplikasi asli.

## Langkah 4: laporkan bug

Setiap kegagalan ditulis ke `replica/bug-report.md` dengan format:

```
ID: BUG-001
Severity: S1 / S2 / S3 / S4
Alur: F01
Langkah reproduksi: 1. ... 2. ... 3. ...
Diharapkan: ...
Terjadi: ...
```

## Langkah 5: perbaiki dan uji ulang

Serahkan laporan bug ke Kaseki untuk diperbaiki, lalu uji ulang kasus
yang gagal. Ulangi sampai tidak ada S1/S2 terbuka. Catat di laporan
berapa putaran yang dibutuhkan dan bug apa yang sengaja ditunda.

## Output

`replica/test-plan.md`, `replica/bug-report.md`, dan ringkasan: alur yang
diuji, berapa lolos, berapa bug per severity, dan apa yang masih terbuka.
Langkah berikutnya: `replica-diff`.

Laporkan hasil ke Senku untuk QC sebelum lanjut ke skill berikutnya.
