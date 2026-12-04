---
name: replica-diff
description: >-
  Membandingkan clone dengan aplikasi asli: skor parity fitur dan layout,
  daftar yang hilang, dan keputusan layak rilis atau belum. Dipakai setelah
  replica-test, atau saat kamu bilang "bandingkan dengan aslinya",
  "seberapa mirip clone-nya", atau "sudah layak rilis belum".
---

# replica-diff

Membaca `replica/recon.md`, `replica/features.csv`, screenshot referensi
di `replica/screens/`, dan screenshot clone di `replica/clone-screens/`.
Menulis `replica/diff.md`.

**Cara kerja di Muse:** Muse menjalankan skill ini sebagai pemeriksaan
kualitas (QC) atas hasil skill sebelumnya. Hasilnya dilaporkan ke pengguna
dan bukan keputusan mutlak — keputusan akhir tetap di tangan pengguna.

Tool di folder skill ini:

```bash
python3 parity.py replica/features.csv
python3 imgdiff.py replica/screens/S07.png replica/clone-screens/S07.png --out replica/diff-S07.png
```

Kedua tool hanya memakai Python standard library dan tidak menyentuh
network.

## Aturan

- **Angka, bukan perasaan.** Skor parity dihitung dari `features.csv`,
  bukan dari kesan. Layout dinilai dari perbandingan screenshot, bukan
  dari ingatan.
- **Yang sengaja di-skip tidak dinilai.** Fitur yang masuk daftar `skip`
  di recon tidak mengurangi skor, dan fitur tambahan buatanmu tidak
  menambah skor.
- **Partial dihitung setengah.** Fitur yang baru sebagian jalan bukan
  `yes` dan bukan `no`.
- **Must-have yang hilang berarti belum bisa rilis.** Tidak ada pengecualian
  diam-diam. Kalau ada must-have yang belum selesai, tulis dengan jelas.
- **Jujur soal layout.** Layout dinilai dari struktur (posisi dan ukuran
  elemen), bukan dari warna. Warna clone memang harus berbeda — itu
  sengaja.

## Langkah 1: skor parity fitur

Jalankan `parity.py` pada `replica/features.csv`. Catat skor total, skor
per area, daftar must-have yang belum selesai, dan daftar should-have
yang hilang. Kalau ada baris yang statusnya meragukan (misalnya ditulis
`yes` padahal di test masih gagal), turunkan menjadi `partial` dan catat
alasannya.

## Langkah 2: bandingkan layout per layar

Untuk setiap layar kunci, jalankan `imgdiff.py` pada screenshot referensi
dan screenshot clone. Catat region mana yang berbeda dan seberapa besar
bedanya. Perbedaan karena warna diabaikan; perbedaan karena posisi,
ukuran, atau elemen yang hilang dicatat.

## Langkah 3: tulis diff

Tulis `replica/diff.md` berisi:

1. Skor parity total dan per area.
2. Must-have yang hilang (kalau ada).
3. Should-have dan could-have yang hilang, diurutkan berdasarkan nilai.
4. Perbandingan layout per layar kunci, dengan region yang berbeda.
5. Keputusan: layak rilis, layak rilis dengan catatan, atau belum layak —
   beserta alasan dan daftar perbaikan yang harus dikerjakan dulu.

## Langkah 4: perbaiki dulu

Kalau belum layak rilis, perbaiki daftar itu (fitur dan layout), lalu
ulangi skill ini setelah perbaikan selesai. Jangan mengubah skor supaya
terlihat bagus.

## Output

`replica/diff.md` dan ringkasan: skor parity, must-have yang hilang,
layar dengan selisih layout terbesar, dan keputusan rilis. Langkah
berikutnya: `replica-entrepreneur`.

Laporkan hasil ke pengguna — ini bahan keputusan, bukan keputusan.
