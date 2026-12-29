# Pelan atas: aras tanah dan kerja cadangan CNR

Halaman interaktif (satu fail HTML) untuk membaca laporan topografi dan saliran CNR bagi plant CIMA Bukit Keteri, Perlis.

Buka `index.html` melalui pelayan web (GitHub Pages atau `python3 -m http.server`). Ia tidak berfungsi jika dibuka terus sebagai fail, kerana halaman memuatkan `plan-data.json` dan imej di sebelahnya.

## Apa yang ada

- Pelan asas ringkas (`base-clean.webp`) yang dilukis semula daripada vektor pelan ukur: bangunan berisi rata, longkang dan kolam sedia ada, sungai, tanpa angka aras. Pelan ukur asal (`base.webp`) masih boleh dihidupkan.
- Nama tempat, anak panah arah aliran air dan petunjuk warna pada pelan.
- Ringkasan bahasa mudah (masalah, cadangan, kos) dan lawatan berpandu 8 langkah yang menyerlahkan setiap bahagian cadangan pada pelan.
- Rajah cara kolam enapan berfungsi dan senarai istilah.
- Pelan ukur sedia ada (helaian 03 dan 04/17) sebagai dasar.
- Peta warna aras tanah, dibina daripada 1,469 aras tanah yang dibaca dari pelan ukur. Tekan mana-mana tempat untuk baca aras.
- 14 zon bernama, disusun dari rendah ke tinggi.
- Kerja cadangan CNR versi 09.12.2026 (helaian 05 hingga 10/17) sebagai lapisan yang boleh ditindih dan dipilih: dua kolam enapan, cut-off drain, longkang keluar, jalan konkrit, transfer drain dan lain-lain.
- Senarai perubahan berbanding versi 14.10.2026.
- Senarai soalan untuk CNR yang timbul semasa lukisan ditindih.

## Fail

- `index.html`: halaman.
- `plan-data.json`: garisan kerja cadangan, petak zon dan statistik zon.
- `base.webp`, `prop.webp`: pelan ukur dan lukisan cadangan, dicantum daripada dua helaian A1.
- `aras.png`: peta warna aras. `aras-grid.png`: grid aras 1 m untuk bacaan di bawah kursor.
- `data/aras-titik-ukur.json`: semua aras yang dibaca (z, E, N; `il` = invert longkang).
- `data/sempadan-lot.json`, `data/zon.json`: sempadan lot dan zon.
- `tools/*-v2.py`: skrip untuk versi 09.12.2026 (geometri daripada DWG).
- `tools/`: skrip kerja yang menghasilkan fail di atas daripada PDF laporan. Skrip ini tidak dikemas dan bergantung pada fail perantaraan yang tidak disimpan di sini.

## Had

- Label grid Utara pada helaian utara dan selatan CNR berbeza 50 m. Halaman ini menyambung helaian mengikut bangunan yang bersambung, dan menggunakan label helaian selatan.
- Antara dua titik ukur, aras dianggar secara garis lurus. Dalam bangunan tiada titik ukur.
- Zon dan titik bernombor ditanda dengan tangan. Kedudukan orifice mengikut teks report, kerana ia tidak ditanda pada lukisan.
- Cut-off drain dan longkang keluar yang selari dilukis renggang sedikit supaya kedua-duanya nampak.
- Ini ringkasan untuk rujukan, bukan lukisan pembinaan.

Sumber: laporan akhir CNR/NCSI/3392/2026/001 dan lukisan CNR/CIMA/3392/01–17/17 (09.12.2026). Ukur oleh Prismatic Survey.

## Model 3D

`3d/` ialah model 3D ikut kedudukan lukisan 09.12.2026 dan aras tanah ukur. Tinggi bangunan sedia ada, tangki dan tandas anggaran sahaja. Dibina dengan `tools/viewer3d-data.py` dan `tools/viewer3d-page.html`.

Butang Satelit memuatkan imej Esri World Imagery terus dari pelayan Esri. Tiada imej satelit disimpan dalam repo ini.
