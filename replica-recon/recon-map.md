# Peta Recon — [Nama Aplikasi Asli]

> Template. Isi dari sumber yang dibaca. Jangan mengarang isi sumber yang
> tidak dibaca. Semua tebakan ditandai sebagai tebakan.

- **Aplikasi:** [nama aplikasi asli]
- **Platform:** [web / iOS / Android / desktop]
- **Slice:** [bagian yang di-clone, misalnya alur inti saja]
- **Untuk siapa:** [pengguna target versi Amir]
- **Tanggal recon:** [YYYY-MM-DD]
- **Dikerjakan oleh:** divisi Riset (Chrome), via Senku

## Core loop

[Tulis dalam 2–3 kalimat: apa yang dilakukan pengguna berulang kali dan
mengapa mereka membayar.]

## Sumber

| sumber | URL | yang didapat | bisa diakses? |
| --- | --- | --- | --- |
| help center | | | ya / tidak — alasan |
| halaman harga | | | |
| changelog | | | |
| listing toko aplikasi | | | |
| video walkthrough publik | | | |
| situs marketing | | | |
| akun Amir sendiri | — | | |
| dokumentasi API publik | | | |

## Inventaris layar

| ID | layar | rute / cara mencapai | tujuan | komponen kunci | state yang terlihat |
| --- | --- | --- | --- | --- | --- |
| S01 | [contoh: halaman masuk] | [/login] | [masuk ke akun] | [form email, tombol masuk] | [kosong, error] |
| S02 | | | | | |

## Alur pengguna

```
F01 [contoh: tamu memesan janji]
    S07 -> S08 -> S09 -> S10
    edge: [tidak ada slot, zona waktu berbeda]
```

## Komponen

| nama | varian | state | dipakai di layar |
| --- | --- | --- | --- |
| [contoh: tombol utama] | [primer] | [normal, hover, disabled] | [S01, S07] |

## Model data yang disimpulkan

```
[Entitas]  [field, tipe]
           bukti: [sumber bukti]
           kepercayaan: [tinggi / sedang / rendah — tebakan ditandai]
```

## Matriks fitur

Lihat `features.csv` di folder yang sama.

## Yang tidak bisa di-clone

| item | alasan |
| --- | --- |
| [contoh: katalog berlisensi] | [milik aplikasi asli] |

## Ukuran proyek

- Layar: [n]
- Alur: [n]
- Entitas: [n]
- Bagian tersulit: [1. ... 2. ... 3. ...]
- Ukuran: [S / M / L / XL]

## Ringkasan lima baris

1. Core loop: ...
2. Layar dan alur: ...
3. Tiga bagian tersulit: ...
4. Di luar scope: ...
5. Berikutnya: replica-architect
