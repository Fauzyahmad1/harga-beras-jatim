# Sistem Prediksi Arah Harga Beras Medium Jawa Timur

## Masalah yang diselesaikan
Harga beras medium di kabupaten/kota Jawa Timur berubah setiap bulan, namun sulit mengetahui apakah bulan depan harga cenderung naik, stabil, atau turun hanya dengan melihat angka mentah. Aplikasi ini memprediksi arah perubahan harga beras medium bulan depan (`NAIK`, `STABIL`, atau `TURUN`) dari pola data historis harga bulanan.

## Dataset
- **Sumber:** BPS Provinsi Jawa Timur via Kaggle (rakafal)
- **Lisensi:** Tidak dinyatakan
- **Jumlah data:** 2.546 baris awal kategori `BERAS MEDIUM` (2020-01 sampai 2025-07), menjadi 1.943 baris setelah merapikan 29 kabupaten/kota per bulan (membuang `KOTA SURABAYA` dan `KOTA BATU`), dan **1.671 baris bersih** siap pakai setelah membuang 5 baris lonjakan >30% serta nilai kosong (`NaN`).

## Metode
- **Algoritma:** Klasifikasi `DecisionTreeClassifier` (`max_depth=3`, `random_state=42`).
- **Fitur (4 kolom):** `harga_ini`, `perubahan_1bln` (% dibanding 1 bulan lalu), `perubahan_3bln` (% dibanding 3 bulan lalu), dan `bulan` (1–12).
- **Target (`kelas`):** arah perubahan harga bulan depan terhadap bulan ini (`> +1%` = `NAIK`, `< -1%` = `TURUN`, selain itu = `STABIL`).
- **Pembagian data:** split berbasis waktu agar tidak "mengintip masa depan" — data latih `<= 2024-05` (1.343 baris) dan data uji `>= 2024-06` (328 baris).
- **Antarmuka:** Aplikasi web Django (`web_beras` + app `prediksi`) yang memuat model tersimpan (`model/dt_beras_medium.joblib`) dan ringkasan metrik (`model/metrik.json`).

## Hasil & evaluasi
- **Akurasi Latih (`max_depth=3`):** `52.6%` (`0.5257`)
- **Akurasi Uji (`max_depth=3`):** `34.5%` (`0.3445`)
- **Akurasi Baseline (selalu menebak `STABIL`):** `43.3%` (`0.4329`)
- **Kurva overfitting (`max_depth` 1–8):** akurasi latih terus naik dari `44.8%` hingga `71.9%`, sedangkan akurasi uji tidak ikut membaik (menunjukkan gejala overfitting pada kedalaman besar).
- **Confusion Matrix (Data Uji, baris = asli, kolom = prediksi):**
  - `NAIK`: benar `28`, salah tebak `STABIL` `21`, salah tebak `TURUN` `65`
  - `STABIL`: benar `60`, salah tebak `NAIK` `16`, salah tebak `TURUN` `66`
  - `TURUN`: benar `25`, salah tebak `NAIK` `15`, salah tebak `STABIL` `32`

## Cara menjalankan
1. **Menjalankan aplikasi web Django:**
   ```powershell
   .\.venv\Scripts\python.exe manage.py runserver
   ```
   Lalu buka browser di `http://127.0.0.1:8000`.
2. **Menjalankan ulang notebook pelatihan model:**
   Buka `latih_model.ipynb` di VS Code dengan kernel `.venv`, lalu pilih **Restart & Run All** untuk menghasilkan ulang `data/beras_medium_fitur.csv`, `model/`, dan `gambar/`.

## Refleksi singkat
- **Yang berhasil:** Alur lengkap dari data mentah BPS yang kotor (angka 0 sebagai data kosong, kota duplikat dalam satu bulan, dan lonjakan >30%) berhasil dibersihkan, dilatih menggunakan Decision Tree dengan split berbasis waktu, dievaluasi secara transparan, lalu dijalankan dalam aplikasi web Django lengkap dengan validasi input, grafik historis, dan visualisasi pohon keputusan.
- **Keterbatasan:** Akurasi uji model (`34.5%`) masih di bawah baseline (`43.3%`). Penyebab utamanya adalah pergeseran level harga beras pada periode uji 2024–2025 yang jauh lebih tinggi dibanding rata-rata 2020–2023, serta belum adanya fitur faktor eksternal seperti musim panen, cuaca, stok gabah, atau kebijakan pangan. Selain itu, pemilihan `max_depth` yang melihat kurva data uji membuat hasil evaluasi sedikit optimis.
- **Rencana perbaikan:** Menambahkan fitur eksternal yang relevan (misalnya harga gabah kering panen/giling dari dataset yang sama atau indikator musim panen), menggunakan data validasi terpisah saat memilih `max_depth`, dan mencoba algoritma pembanding seperti Random Forest.
