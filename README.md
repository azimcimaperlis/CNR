# Pelan atas: aras tanah dan kerja cadangan CNR

Halaman interaktif (satu fail HTML) untuk membaca laporan topografi dan saliran CNR bagi plant CIMA Bukit Keteri, Perlis.

Buka `index.html` melalui pelayan web (GitHub Pages atau `python3 -m http.server`). Ia tidak berfungsi jika dibuka terus sebagai fail, kerana halaman memuatkan `plan-data.json` dan imej di sebelahnya.

## Apa yang ada

- Pelan asas ringkas (`base-clean.webp`) yang dilukis semula daripada vektor pelan ukur: bangunan berisi rata, longkang dan kolam sedia ada, sungai, tanpa angka aras. Pelan ukur asal (`base.webp`) masih boleh dihidupkan.
- Nama tempat, anak panah arah aliran air dan petunjuk warna pada pelan.
- Ringkasan bahasa mudah (masalah, cadangan, kos) dan lawatan berpandu 8 langkah yang menyerlahkan setiap bahagian cadangan pada pelan.
- Rajah cara kolam enapan berfungsi dan senarai istilah.
- Pelan ukur sedia ada (helaian 03 dan 04/15) sebagai dasar.
- Peta warna aras tanah, dibina daripada 1,469 aras tanah yang dibaca dari pelan ukur. Tekan mana-mana tempat untuk baca aras.
- 14 zon bernama, disusun dari rendah ke tinggi.
- Kerja cadangan CNR (helaian 05, 06 dan 07/15) sebagai lapisan yang boleh ditindih dan dipilih: kolam enapan, cut-off drain, jalan konkrit, transfer drain dan lain-lain.
- Senarai soalan untuk CNR yang timbul semasa lukisan ditindih.

## Fail

- `index.html`: halaman.
- `plan-data.json`: garisan kerja cadangan, petak zon dan statistik zon.
- `base.webp`, `prop.webp`: pelan ukur dan lukisan cadangan, dicantum daripada dua helaian A1.
- `aras.png`: peta warna aras. `aras-grid.png`: grid aras 1 m untuk bacaan di bawah kursor.
- `data/aras-titik-ukur.json`: semua aras yang dibaca (z, E, N; `il` = invert longkang).
- `data/sempadan-lot.json`, `data/zon.json`: sempadan lot dan zon.
- `tools/`: skrip kerja yang menghasilkan fail di atas daripada PDF laporan. Skrip ini tidak dikemas dan bergantung pada fail perantaraan yang tidak disimpan di sini.

## Had

- Label grid Utara pada helaian utara dan selatan CNR berbeza 50 m. Halaman ini menyambung helaian mengikut bangunan yang bersambung, dan menggunakan label helaian selatan.
- Antara dua titik ukur, aras dianggar secara garis lurus. Dalam bangunan tiada titik ukur.
- Petak stor, tembok dan zon ditanda dengan tangan dan boleh lari beberapa meter.
- Ini ringkasan untuk rujukan, bukan lukisan pembinaan.

Sumber: laporan akhir CNR/NCSI/3392/2026/001 (14.10.2026). Ukur oleh Prismatic Survey.
