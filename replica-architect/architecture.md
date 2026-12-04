# Arsitektur — [Nama Proyek Clone]

> Template. Diisi oleh replica-architect dari peta recon.

- **Proyek:** [nama proyek clone]
- **Tanggal:** [YYYY-MM-DD]
- **Dikerjakan oleh:** divisi Coding (Kaseki), via Senku
- **Ukuran proyek (dari recon):** [S / M / L / XL]

## Keputusan stack

| lapisan | pilihan | alasan | alternatif yang ditolak |
| --- | --- | --- | --- |
| Frontend | [contoh: React] | [alasan singkat] | [alternatif + alasan ditolak] |
| Backend | | | |
| Database | | | |
| Auth | | | |
| Pembayaran | [bila ada] | | |
| Hosting / deploy | | | |

## Skema database

```
[Tabel/Koleksi]  [kolom: tipe]
                 relasi: [relasi ke tabel lain]
                 constraint: [aturan penting, misal slot tidak boleh ganda]
                 indeks: [kolom yang diindeks dan alasannya]
```

## API

| endpoint / fungsi | input | output | siapa boleh memanggil |
| --- | --- | --- | --- |
| [contoh: buat booking] | [field] | [hasil] | [pengguna login] |

## Urutan build

1. [Vertical slice — alur inti end-to-end] — ukuran: [S/M/L]
2. [Layar pendukung, must-have] — ukuran:
3. [Should-have] — ukuran:
4. [Pembayaran dan integrasi] — ukuran:
5. [Polesan] — ukuran:

## Risiko

| risiko | dampak | mitigasi |
| --- | --- | --- |
| [contoh: zona waktu] | [sedang] | [simpan UTC, tampilkan lokal] |

## Yang sengaja tidak dibangun di v1

- [item dan alasannya]

## Ringkasan lima baris

1. Stack: ...
2. Skema: ...
3. Urutan build: ...
4. Risiko terbesar: ...
5. Berikutnya: replica-design
