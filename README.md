# FMIPA AirSense — Python Interactive Dashboard

Dashboard interaktif **Streamlit + Plotly** berdasarkan **data gabungan asli 2021–2024 (1.461 tanggal)**. Disertakan file CSV sumber di folder `data/`, sehingga aplikasi dapat berjalan tanpa upload data tambahan.

## Fitur

- **Overview**: KPI, rata-rata indeks, tren, perbandingan tahunan, dan kategori indikatif tiga polutan.
- **Tren & Musiman**: harian/mingguan/bulanan, moving average, heatmap bulan × tahun.
- **Relasi Variabel**: scatter interaktif dan matriks korelasi Pearson/Spearman.
- **Risk Explorer**: peluang empiris indeks PM2.5 melewati ambang pilihan, interval Wilson, frequency–severity, serta uji sensitivitas nilai nol.
- **Data Quality & Explorer**: cakupan observasi, kalender missing values, jumlah nilai nol, data asli terfilter, dan unduh CSV.
- Filter tahun, tanggal, serta pilihan upload file CSV/XLSX baru.

## Cara termudah menjalankan (laptop, VS Code / Terminal)

1. Ekstrak file ZIP proyek.
2. Buka terminal pada folder `FMIPA_AirSense_Streamlit`.
3. Jalankan:

   ```bash
   python -m pip install -r requirements.txt
   python -m streamlit run streamlit_app.py
   ```

4. Dashboard akan terbuka melalui browser, biasanya `http://localhost:8501`.

**Catatan:** Google Colab tidak menampilkan server Streamlit seperti notebook biasa. Untuk pengalaman mudah, jalankan lokal di VS Code atau *deploy* melalui Streamlit Community Cloud.

## Deploy agar bisa dibagikan ke kelompok

1. Upload isi folder ini ke repo GitHub (termasuk `streamlit_app.py`, `requirements.txt`, `.streamlit/config.toml`, dan `data/...csv`).
2. Login ke [Streamlit Community Cloud](https://share.streamlit.io/) dengan akun GitHub.
3. Buat app baru, pilih repo dan branch, set **main file path: `streamlit_app.py`**, kemudian deploy.
4. Bagikan URL yang dibuat Streamlit kepada anggota kelompok. **Hindari memasukkan data privat ke repo publik.** Dataset ini diperlakukan sebagai data proyek yang memang ingin kalian bagikan.

## Penting secara metodologis

- **Missing data polutan tetap kosong (`NaN`)**, bukan diisi 0 dan bukan dihapus dari tanggal kalender.
- Observasi 0 tetap 0; opsi mengabaikannya hanya ada di halaman Risk Explorer sebagai **skenario sensitivitas**.
- Indikator kategori memakai **maksimum PM10, PM2.5, CO** jika semuanya valid; ini **bukan kategori ISPU keseluruhan resmi**.
- **Tahun 2021:** agregasi indeks per jam yang tidak setara sepenuhnya dengan indeks harian 2022–2024. Gunakan kehati-hatian untuk tren antartahun.
- Cuaca berbasis grid Open-Meteo sekitar Sleman, sehingga tidak mewakili pengukuran meteorologi tepat pada sensor ISPU.
- Probabilitas yang ditampilkan bersifat **empiris historis**, **bukan ramalan**. CI Wilson mengasumsikan independensi hari.
- Jika menggunakan filter tanggal yang tidak mencakup satu bulan penuh, persentase cakupan dihitung atas hari dalam filter tersebut.

## Struktur berkas

```
FMIPA_AirSense_Streamlit/
├── streamlit_app.py
├── requirements.txt
├── .streamlit/
│   └── config.toml
├── data/
│   └── FMIPA_AirSense_Data_Gabungan_2021_2024.csv
└── README.md
```
