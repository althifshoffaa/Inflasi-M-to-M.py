import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

folder_data = Path(__file__).parent

daftar_file = {
    2021: "Inflasi Bulanan (M-to-M), 2021.csv",
    2022: "Inflasi Bulanan (M-to-M), 2022.csv",
    2023: "Inflasi Bulanan (M-to-M), 2023.csv",
    2024: "Inflasi Bulanan (M-to-M) 38 Provinsi (2022=100), 2024.csv",
    2025: "Inflasi Bulanan (M-to-M) 38 Provinsi (2022=100), 2025.csv"
}

daftar_bulan = [
    "Januari", "Februari", "Maret", "April", "Mei", "Juni",
    "Juli", "Agustus", "September", "Oktober", "November", "Desember"
]

# 1. Baca dan gabungkan data INDONESIA
hasil = []
for tahun, nama_file in daftar_file.items():
    tabel = pd.read_csv(folder_data / nama_file, skiprows=3)
    baris_indonesia = tabel[tabel.iloc[:, 0].str.strip() == "INDONESIA"].iloc[0]
    for indeks, nama_bulan in enumerate(daftar_bulan):
        hasil.append({
            "Periode": f"{nama_bulan} {tahun}",
            "Inflasi": float(str(baris_indonesia.iloc[indeks + 1]).replace(",", ".")),
            "Kategori": "Nataru" if nama_bulan in ["November", "Desember"] else "Bulan Lainnya"
        })

data = pd.DataFrame(hasil)

# 2. Ambil 5 peringkat tertinggi & 5 peringkat terendah berdasarkan nilai unik
data["Peringkat_Tinggi"] = data["Inflasi"].rank(method="dense", ascending=False)
inflasi_tertinggi = data[data["Peringkat_Tinggi"] <= 5].sort_values(["Inflasi", "Kategori"])

data["Peringkat_Rendah"] = data["Inflasi"].rank(method="dense", ascending=True)
inflasi_terendah = data[data["Peringkat_Rendah"] <= 5].sort_values("Inflasi", ascending=False)

# 3. Buat grafik berdampingan
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.4))

# Grafik Kiri: 5 Peringkat Tertinggi
warna_kiri = ["#E67E22" if kategori == "Nataru" else "#2874A6" for kategori in inflasi_tertinggi["Kategori"]]
ax1.barh(inflasi_tertinggi["Periode"], inflasi_tertinggi["Inflasi"], color=warna_kiri)
ax1.bar(0, 0, color="#2874A6", label="Bulan Lainnya (Jan–Okt)")
ax1.bar(0, 0, color="#E67E22", label="Periode Nataru (Nov–Des)")
ax1.set(title="5 Peringkat Inflasi Bulanan Tertinggi (2021–2025)", xlabel="Inflasi M-to-M (%)", xlim=(0, 1.95))
ax1.grid(axis="x", linestyle="--", alpha=0.4)
ax1.legend(loc="lower right")
for indeks, nilai in enumerate(inflasi_tertinggi["Inflasi"]):
    ax1.text(nilai + 0.03, indeks, f"{nilai:.2f}%", va="center", fontsize=9)

# Grafik Kanan: 5 Peringkat Terendah
ax2.barh(inflasi_terendah["Periode"], inflasi_terendah["Inflasi"], color="#C0392B", label="Bulan Lainnya (Jan–Okt)")
ax2.axvline(0, color="black", linewidth=0.8)
ax2.set(title="5 Peringkat Inflasi Bulanan Terendah (2021–2025)", xlabel="Inflasi M-to-M (%)", xlim=(-0.95, 0.05))
ax2.grid(axis="x", linestyle="--", alpha=0.4)
ax2.legend(loc="lower left")
for indeks, nilai in enumerate(inflasi_terendah["Inflasi"]):
    ax2.text(nilai - 0.03, indeks, f"{nilai:.2f}%", va="center", ha="right", fontsize=9)

plt.tight_layout()
plt.savefig(folder_data / "grafik_inflasi_ekstrem.png", dpi=300)
plt.show()