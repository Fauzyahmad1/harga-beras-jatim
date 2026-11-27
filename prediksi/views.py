import json
import joblib
import pandas as pd
from django.conf import settings
from django.shortcuts import render

BASE = settings.BASE_DIR
pohon = joblib.load(BASE / "model" / "dt_beras_medium.joblib")  # muat model sekali saat server jalan
with open(BASE / "model" / "metrik.json") as f:
    metrik = json.load(f)

data = pd.read_csv(BASE / "data" / "beras_medium_fitur.csv")
data["tahun"] = data["periode_update"].str.slice(0, 4)
rata_tahunan = data.groupby("tahun")["harga_ini"].mean().round(0)
harga_tertinggi = float(rata_tahunan.max())
grafik_tahunan = [
    {"tahun": t, "harga": int(h), "persen": round(h / harga_tertinggi * 100, 1)}
    for t, h in rata_tahunan.items()
]

def halaman_utama(request):
    konteks = {
        "harga_ini": 12500,
        "harga_1bln": 12300,
        "harga_3bln": 12000,
        "bulan": 1,
        "daftar_bulan": list(range(1, 13)),
        "hasil": None,
        "pesan_error": None,
        "akurasi_uji": round(metrik["akurasi_uji"] * 100, 1),
        "akurasi_baseline": round(metrik["akurasi_baseline"] * 100, 1),
        "kelas_baseline": metrik["kelas_baseline"],
        "max_depth": metrik["max_depth"],
        "grafik_tahunan": grafik_tahunan,
    }

    if request.method == "POST":
        try:
            harga_ini = float(request.POST.get("harga_ini", 0))
            harga_1bln = float(request.POST.get("harga_1bln", 0))
            harga_3bln = float(request.POST.get("harga_3bln", 0))
            bulan = int(request.POST.get("bulan", 1))
        except ValueError:
            konteks["pesan_error"] = "Input harus berupa angka yang valid."
            return render(request, "prediksi/index.html", konteks)

        konteks["harga_ini"] = int(harga_ini)
        konteks["harga_1bln"] = int(harga_1bln)
        konteks["harga_3bln"] = int(harga_3bln)
        konteks["bulan"] = bulan

        daftar_harga = [harga_ini, harga_1bln, harga_3bln]
        if any(h <= 0 or h < 4000 or h > 20000 for h in daftar_harga):  # validasi rentang wajar
            konteks["pesan_error"] = "Semua harga harus lebih dari 0 dan berada di rentang Rp 4.000 - Rp 20.000."
        else:
            perubahan_1bln = (harga_ini - harga_1bln) / harga_1bln * 100
            perubahan_3bln = (harga_ini - harga_3bln) / harga_3bln * 100
            data_input = pd.DataFrame(
                [[harga_ini, perubahan_1bln, perubahan_3bln, bulan]],
                columns=metrik["fitur"]  # urutan kolom wajib sama dengan saat latihan
            )
            konteks["hasil"] = pohon.predict(data_input)[0]

    return render(request, "prediksi/index.html", konteks)
