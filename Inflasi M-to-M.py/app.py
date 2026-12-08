import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# ==========================================
# 1. PENGATURAN HALAMAN
# ==========================================

st.set_page_config(
    page_title="Analisis Inflasi Nataru",
    page_icon="📊",
    layout="wide"
)
# Kode warna
st.markdown("""
<style>
/* Membuat header paling atas transparan agar gradasi penuh sampai atas */
header[data-testid="stHeader"] { background: transparent !important; }

/* Latar belakang utama: Gradasi Stitch's Sky */
.stApp { background: linear-gradient(135deg, #B2DDF7 0%, #3ABEFF 50%, #26547C 100%) !important; }
.stApp h1, .stApp h2, .stApp h3, .stApp p, .stApp span, .stApp label, .stApp div { color: #FFFFFF !important; }

/* Sidebar: Gradasi Pastel Biru Muda & Pink */
section[data-testid="stSidebar"] { background: linear-gradient(180deg, #D6EEFF 0%, #FCE1F2 100%) !important; }
section[data-testid="stSidebar"] * { color: #13294B !important; }

/* Kotak Metrik: Kuning Menyala & Teks Coklat Tua */
[data-testid="stMetric"] { background-color: #FFD600 !important; border-radius: 10px; padding: 10px; }
[data-testid="stMetric"] p, [data-testid="stMetric"] span, [data-testid="stMetric"] div, [data-testid="stMetric"] label {
    color: #4A2C2A !important;
}

/* Kotak Notifikasi: Gradasi Pastel Biru Muda - Pink */
[data-testid="stAlert"] > div {
    background: linear-gradient(90deg, #D6EEFF 0%, #FCE1F2 100%) !important;
    border-radius: 10px !important;
}
[data-testid="stAlert"] p, [data-testid="stAlert"] span, [data-testid="stAlert"] div {
    color: #13294B !important;
    font-weight: 600 !important;
}

/* Ikon Fullscreen, Search, & tombol toolbar jadi Biru Tua */
[data-testid="stElementToolbar"] svg, [data-testid="StyledFullScreenButton"] svg, button svg {
    fill: #13294B !important;
    color: #13294B !important;
}
</style>
""", unsafe_allow_html=True)
# ==========================================
# 2. JUDUL DASHBOARD
# ==========================================

st.title("📊 ANALISIS INFLASI NATARU DI INDONESIA")

st.write(
    "Analisis perkembangan inflasi Indonesia "
    "periode 2021–2025 dengan fokus pada "
    "pengaruh periode Natal dan Tahun Baru."
)

st.divider()

# ==========================================
# 3. NAMA FILE DATA
# ==========================================

files = {
    2021: "Inflasi Bulanan (M-to-M), 2021.csv",
    2022: "Inflasi Bulanan (M-to-M), 2022.csv",
    2023: "Inflasi Bulanan (M-to-M), 2023.csv",
    2024: "Inflasi Bulanan (M-to-M) 38 Provinsi (2022=100), 2024.csv",
    2025: "Inflasi Bulanan (M-to-M) 38 Provinsi (2022=100), 2025.csv"
}

bulan = [
    "Januari", "Februari", "Maret",
    "April", "Mei", "Juni",
    "Juli", "Agustus", "September",
    "Oktober", "November", "Desember"
]

# ==========================================
# 4. MEMBACA DAN MENGGABUNGKAN DATA
# ==========================================

@st.cache_data
def membaca_data():

    hasil = []

    for tahun, nama_file in files.items():

        lokasi_file = Path(__file__).parent / nama_file

        if not lokasi_file.exists():
            raise FileNotFoundError(
                f"File tidak ditemukan: {nama_file}"
            )

        df = pd.read_csv(
            lokasi_file,
            header=None,
            dtype=str,
            sep=None,
            engine="python",
            encoding="utf-8-sig"
        )

        # Mencari baris INDONESIA
        baris = df[
            df.astype(str).apply(
                lambda kolom: kolom.str.contains(
                    "INDONESIA",
                    case=False,
                    na=False
                ).any(),
                axis=1
            )
        ]

        if baris.empty:
            raise ValueError(
                f"Baris INDONESIA tidak ditemukan pada {nama_file}"
            )

        # Mengambil data Januari sampai Desember
        nilai = baris.iloc[0, 1:13]

        if len(nilai) != 12:
            raise ValueError(
                f"Jumlah data bulan tidak sesuai pada {nama_file}"
            )

        for i, angka in enumerate(nilai):

            angka = str(angka).strip().replace(",", ".")

            inflasi = pd.to_numeric(
                angka,
                errors="coerce"
            )

            if pd.notna(inflasi):

                hasil.append({
                    "Tahun": tahun,
                    "Bulan": bulan[i],
                    "Nomor Bulan": i + 1,
                    "Inflasi": inflasi
                })

    data = pd.DataFrame(hasil)

    if data.empty:
        raise ValueError("Data inflasi kosong.")

    return data


# ==========================================
# 5. MENJALANKAN PENGOLAHAN DATA
# ==========================================

try:

    data = membaca_data()

    st.success("Kelima file data berhasil dibaca!")

    # ======================================
    # 6. SIDEBAR DAN SLIDER
    # ======================================

    st.sidebar.title("⚙️ Pengaturan Analisis")

    st.sidebar.subheader("Pilih Rentang Tahun")

    rentang_tahun = st.sidebar.slider(
        "Tahun",
        min_value=2021,
        max_value=2025,
        value=(2021, 2025),
        step=1
    )

    # Filter berdasarkan tahun
    data_tahun = data[
        (data["Tahun"] >= rentang_tahun[0]) &
        (data["Tahun"] <= rentang_tahun[1])
    ].copy()

    st.sidebar.divider()

    st.sidebar.subheader("Pilih Periode")

    pilihan_periode = st.sidebar.selectbox(
        "Tampilkan data",
        [
            "Semua Bulan",
            "Nataru (November–Desember)",
            "Bulan Lainnya (Januari–Oktober)"
        ]
    )

    # Filter periode
    if pilihan_periode == "Nataru (November–Desember)":

        data_tampil = data_tahun[
            data_tahun["Nomor Bulan"].isin([11, 12])
        ]

    elif pilihan_periode == "Bulan Lainnya (Januari–Oktober)":

        data_tampil = data_tahun[
            ~data_tahun["Nomor Bulan"].isin([11, 12])
        ]

    else:

        data_tampil = data_tahun.copy()

    # ======================================
    # 7. RINGKASAN DATA
    # ======================================

    st.header("Ringkasan Data")

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Jumlah Observasi",
        len(data_tampil)
    )

    c2.metric(
        "Rata-rata Inflasi",
        f"{data_tampil['Inflasi'].mean():.3f}%"
    )

    c3.metric(
        "Rentang Tahun",
        f"{rentang_tahun[0]}–{rentang_tahun[1]}"
    )

    # ======================================
    # 8. TABEL DATA
    # ======================================

    st.divider()

    st.header("Data Inflasi Indonesia")

    st.dataframe(
        data_tampil[
            ["Tahun", "Bulan", "Inflasi"]
        ],
        use_container_width=True,
        hide_index=True
    )

    # ======================================
    # 9. GRAFIK PERKEMBANGAN INFLASI
    # ======================================

    st.divider()

    st.header("Grafik Perkembangan Inflasi")

    fig, ax = plt.subplots(figsize=(12, 5))

    for tahun in sorted(data_tampil["Tahun"].unique()):

        bagian = data_tampil[
            data_tampil["Tahun"] == tahun
        ].sort_values("Nomor Bulan")

        ax.plot(
            bagian["Bulan"],
            bagian["Inflasi"],
            marker="o",
            label=str(tahun)
        )

    ax.set_xlabel("Bulan")
    ax.set_ylabel("Inflasi (%)")
    ax.set_title("Perkembangan Inflasi Indonesia")
    ax.legend(title="Tahun")
    ax.grid(alpha=0.3)

    plt.xticks(rotation=45)
    plt.tight_layout()

    st.pyplot(fig)
    plt.close(fig)

    # ======================================
    # 10. PERBANDINGAN NATARU
    # ======================================

    st.divider()

    st.header("Analisis Perbandingan Inflasi Nataru")

    nataru = data_tahun[
        data_tahun["Nomor Bulan"].isin([11, 12])
    ]

    bulan_lain = data_tahun[
        ~data_tahun["Nomor Bulan"].isin([11, 12])
    ]

    rata_nataru = nataru["Inflasi"].mean()
    rata_lain = bulan_lain["Inflasi"].mean()

    a, b = st.columns(2)

    a.metric(
        "Rata-rata Inflasi Nataru",
        f"{rata_nataru:.3f}%"
    )

    b.metric(
        "Rata-rata Bulan Lainnya",
        f"{rata_lain:.3f}%"
    )

    # ======================================
    # 11. GRAFIK PERBANDINGAN
    # ======================================

    st.subheader("Grafik Perbandingan Nataru")

    fig, ax = plt.subplots(figsize=(8, 4))

    ax.bar(
        ["Nataru", "Bulan Lainnya"],
        [rata_nataru, rata_lain]
    )

    ax.set_ylabel("Rata-rata Inflasi (%)")
    ax.set_title("Perbandingan Rata-rata Inflasi")
    ax.grid(axis="y", alpha=0.3)

    plt.tight_layout()

    st.pyplot(fig)
    plt.close(fig)

    # ======================================
    # 12. KESIMPULAN
    # ======================================

    st.divider()

    st.header("Kesimpulan Analisis")

    if pd.isna(rata_nataru) or pd.isna(rata_lain):

        st.warning(
            "Data belum cukup untuk melakukan perbandingan."
        )

    else:

        selisih = rata_nataru - rata_lain

        if selisih > 0:

            st.write(
                f"Rata-rata inflasi pada periode Nataru "
                f"lebih tinggi sebesar {selisih:.3f} "
                "poin persentase dibandingkan bulan lainnya."
            )

        elif selisih < 0:

            st.write(
                f"Rata-rata inflasi pada periode Nataru "
                f"lebih rendah sebesar {abs(selisih):.3f} "
                "poin persentase dibandingkan bulan lainnya."
            )

        else:

            st.write(
                "Rata-rata inflasi Nataru sama "
                "dengan rata-rata bulan lainnya."
            )

    st.caption(
        "Catatan: Analisis ini bersifat deskriptif. "
        "Perbedaan rata-rata tidak secara langsung "
        "membuktikan bahwa Nataru menyebabkan inflasi."
    )

except Exception as e:

    st.error(f"Terjadi kesalahan: {e}")
