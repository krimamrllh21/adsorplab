# AdsorpLab

Aplikasi web sederhana (Python + Streamlit) untuk menganalisis dan mengevaluasi efektivitas serta karakteristik proses adsorpsi suatu material. Dibuat sebagai tugas project semester 3, Nanoteknologi Pangan.

## Fitur
1. Kalkulator Efisiensi Adsorpsi
2. Kalkulator Kapasitas Adsorpsi (Qe)
3. Analisis Isoterm (Langmuir dan Freundlich)
4. Analisis Kinetika (pseudo-first-order dan pseudo-second-order)
5. Pengaruh Waktu Kontak
6. Pengaruh Konsentrasi Awal
7. Perbandingan Adsorben
8. Visualisasi dan Riwayat (simpan CSV, download CSV)

## Rumus
- %Efisiensi = (C0 - Ce) / C0 x 100
- Qe (mg/g) = (C0 - Ce) x V / m
- Langmuir: Ce/qe = (1/qmax) Ce + 1/(qmax KL)
- Freundlich: log qe = log KF + (1/n) log Ce
- PFO: ln(qe - qt) = ln qe - k1 t
- PSO: t/qt = 1/(k2 qe^2) + t/qe

## Cara instal
Pastikan Python 3.9 atau lebih baru sudah terpasang.

```
git clone https://github.com/USERNAME/adsorplab.git
cd adsorplab
pip install -r requirements.txt
```

## Cara menjalankan
```
streamlit run app.py
```
Browser akan terbuka otomatis di http://localhost:8501.

## Struktur folder
```
adsorplab/
├── app.py            # halaman utama dan navigasi
├── perhitungan.py    # semua fungsi rumus
├── riwayat.py        # simpan dan baca riwayat (CSV)
├── data_contoh/      # file CSV contoh
├── requirements.txt
├── README.md
└── .gitignore
```

## Catatan
Data riwayat disimpan di `riwayat.csv`. Di Streamlit Community Cloud file ini dapat hilang saat aplikasi restart, jadi gunakan tombol Download CSV.
