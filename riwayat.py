"""
riwayat.py
Menyimpan dan membaca riwayat analisis dalam file CSV (riwayat.csv).
Catatan: di Streamlit Community Cloud file ini bisa hilang saat aplikasi
restart, jadi gunakan tombol Download CSV untuk menyimpan salinan.
"""

import os
from datetime import datetime

import pandas as pd

NAMA_FILE = "riwayat.csv"
KOLOM = ["Waktu", "Modul", "Input", "Hasil"]


def simpan_riwayat(modul, input_teks, hasil_teks):
    """Tambahkan satu baris riwayat ke file CSV."""
    baris_baru = pd.DataFrame([{
        "Waktu": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "Modul": modul,
        "Input": input_teks,
        "Hasil": hasil_teks,
    }])
    # Kalau file belum ada, tulis dengan header. Kalau sudah ada, tambahkan di bawahnya.
    sudah_ada = os.path.exists(NAMA_FILE)
    baris_baru.to_csv(NAMA_FILE, mode="a", header=not sudah_ada, index=False)


def baca_riwayat():
    """Baca seluruh riwayat. Kalau belum ada, kembalikan tabel kosong."""
    if not os.path.exists(NAMA_FILE):
        return pd.DataFrame(columns=KOLOM)
    return pd.read_csv(NAMA_FILE)


def hapus_riwayat():
    """Hapus file riwayat."""
    if os.path.exists(NAMA_FILE):
        os.remove(NAMA_FILE)
