# Preflight — [Nama Proyek Clone]

> Checklist sebelum rilis. Semua item harus lolos. Satu item gagal berarti
> rilis ditunda dan perbaikan dicatat lalu diperbaiki dulu.
> Rilis hanya setelah pengguna bilang jalan.

- [ ] Semua tes di `replica/test-plan.md` lolos
- [ ] Tidak ada bug S1/S2 terbuka di `replica/bug-report.md`
- [ ] Skor parity memenuhi ambang: semua must-have di `features.csv` selesai
- [ ] Sweep bersih: tidak ada nama, domain, atau warna aplikasi asli di codebase
- [ ] Listing lolos lint (`listing.py`)
- [ ] Harga final sudah disetujui pengguna
- [ ] Secret dan kunci tidak ada di kode maupun di log
- [ ] Backup database sudah disiapkan
- [ ] Cara rollback sudah ditulis di bawah

## Cara rollback

[Tulis langkah kembali ke versi sebelumnya bila rilis bermasalah.]

## Hasil preflight

| item | hasil | catatan |
| --- | --- | --- |
| tes | [lolos / gagal] | |
| bug S1/S2 | [tidak ada / ada] | |
| parity | [skor] | |
| sweep | [bersih / ada temuan] | |
| listing | [lolos / gagal] | |
| harga | [disetujui / belum] | |
| rollback | [ditulis / belum] | |

- **Tanggal preflight:** [YYYY-MM-DD]
- **Dikerjakan oleh:** Muse
- **Persetujuan pengguna:** [belum / sudah — tanggal]
