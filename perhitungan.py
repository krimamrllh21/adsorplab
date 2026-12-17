"""
perhitungan.py
Semua rumus adsorpsi ada di file ini (tanpa kode tampilan Streamlit).
Kalau ada input yang salah, fungsi akan memunculkan ValueError
dengan pesan yang jelas. Pesan itu nanti ditampilkan oleh app.py.
"""

import numpy as np
from scipy import stats


# ---------------------------------------------------------------
# 1. VALIDASI DAN KONVERSI SEDERHANA
# ---------------------------------------------------------------
def cek_c0_ce(c0, ce):
    """Pastikan C0 dan Ce masuk akal."""
    if c0 <= 0:
        raise ValueError("C0 harus lebih besar dari 0.")
    if ce < 0:
        raise ValueError("Ce tidak boleh negatif.")
    if ce > c0:
        raise ValueError("Ce tidak boleh lebih besar dari C0 (adsorpsi tidak mungkin menambah konsentrasi).")


def cek_volume_massa(volume_l, massa_g):
    """Pastikan volume dan massa adsorben lebih besar dari 0."""
    if volume_l <= 0:
        raise ValueError("Volume larutan harus lebih besar dari 0.")
    if massa_g <= 0:
        raise ValueError("Massa adsorben harus lebih besar dari 0.")


def ml_ke_liter(volume_ml):
    """Ubah mL menjadi L."""
    return volume_ml / 1000


# ---------------------------------------------------------------
# 2. EFISIENSI DAN KAPASITAS ADSORPSI
# ---------------------------------------------------------------
def hitung_efisiensi(c0, ce):
    """%Efisiensi = (C0 - Ce) / C0 x 100"""
    cek_c0_ce(c0, ce)
    return (c0 - ce) / c0 * 100


def hitung_qe(c0, ce, volume_l, massa_g):
    """Qe (mg/g) = (C0 - Ce) x V / m, dengan V dalam liter dan m dalam gram."""
    cek_c0_ce(c0, ce)
    cek_volume_massa(volume_l, massa_g)
    return (c0 - ce) * volume_l / massa_g


def hitung_tabel_c0_ce(df, volume_l, massa_g):
    """
    df punya kolom 'C0' dan 'Ce'. Fungsi ini menambah kolom
    'Efisiensi (%)' dan 'Qe (mg/g)' untuk setiap baris.
    """
    if df is None or len(df) == 0:
        raise ValueError("Data tidak boleh kosong.")
    hasil = df.copy()
    daftar_efisiensi = []
    daftar_qe = []
    for nomor, baris in hasil.iterrows():
        try:
            daftar_efisiensi.append(hitung_efisiensi(baris["C0"], baris["Ce"]))
            daftar_qe.append(hitung_qe(baris["C0"], baris["Ce"], volume_l, massa_g))
        except ValueError as pesan:
            raise ValueError(f"Baris ke-{nomor + 1}: {pesan}")
    hasil["Efisiensi (%)"] = daftar_efisiensi
    hasil["Qe (mg/g)"] = daftar_qe
    return hasil


# ---------------------------------------------------------------
# 3. REGRESI LINEAR (dipakai oleh semua model)
# ---------------------------------------------------------------
def regresi_linear(x, y):
    """Mengembalikan slope, intercept, dan R^2 dari garis y = slope*x + intercept."""
    x = np.array(x, dtype=float)
    y = np.array(y, dtype=float)
    if len(x) < 3:
        raise ValueError("Minimal 3 titik data diperlukan untuk regresi linear.")
    if np.all(x == x[0]):
        raise ValueError("Semua nilai x sama, regresi linear tidak bisa dihitung.")
    hasil = stats.linregress(x, y)
    return hasil.slope, hasil.intercept, hasil.rvalue ** 2


def teks_persamaan(slope, intercept):
    """Ubah slope dan intercept jadi teks persamaan garis."""
    tanda = "+" if intercept >= 0 else "-"
    return f"y = {slope:.4f}x {tanda} {abs(intercept):.4f}"


# ---------------------------------------------------------------
# 4. ISOTERM ADSORPSI
# ---------------------------------------------------------------
def analisis_langmuir(ce, qe):
    """
    Langmuir (linear): Ce/qe = (1/qmax) x Ce + 1/(qmax x KL)
    sumbu x = Ce, sumbu y = Ce/qe
    """
    ce = np.array(ce, dtype=float)
    qe = np.array(qe, dtype=float)
    if np.any(ce <= 0) or np.any(qe <= 0):
        raise ValueError("Untuk isoterm, semua nilai Ce dan qe harus lebih besar dari 0.")
    x = ce
    y = ce / qe
    slope, intercept, r2 = regresi_linear(x, y)
    if slope <= 0 or intercept <= 0:
        raise ValueError("Data tidak cocok dengan Langmuir (slope atau intercept <= 0), qmax dan KL tidak bisa dihitung.")
    qmax = 1 / slope
    kl = slope / intercept
    return {"x": x, "y": y, "slope": slope, "intercept": intercept,
            "r2": r2, "qmax": qmax, "KL": kl}


def analisis_freundlich(ce, qe):
    """
    Freundlich (linear): log qe = log KF + (1/n) x log Ce
    sumbu x = log Ce, sumbu y = log qe
    """
    ce = np.array(ce, dtype=float)
    qe = np.array(qe, dtype=float)
    if np.any(ce <= 0) or np.any(qe <= 0):
        raise ValueError("Untuk isoterm, semua nilai Ce dan qe harus lebih besar dari 0.")
    x = np.log10(ce)
    y = np.log10(qe)
    slope, intercept, r2 = regresi_linear(x, y)
    if slope <= 0:
        raise ValueError("Data tidak cocok dengan Freundlich (slope <= 0), nilai n tidak bisa dihitung.")
    n = 1 / slope
    kf = 10 ** intercept
    return {"x": x, "y": y, "slope": slope, "intercept": intercept,
            "r2": r2, "n": n, "KF": kf}


# ---------------------------------------------------------------
# 5. KINETIKA ADSORPSI
# ---------------------------------------------------------------
def analisis_pfo(waktu, qt, qe_eksperimen):
    """
    Pseudo-first-order (linear): ln(qe - qt) = ln(qe) - k1 x t
    sumbu x = t, sumbu y = ln(qe - qt)
    Titik dengan qt >= qe eksperimen dibuang karena ln-nya tidak bisa dihitung.
    """
    waktu = np.array(waktu, dtype=float)
    qt = np.array(qt, dtype=float)
    if qe_eksperimen <= 0:
        raise ValueError("qe eksperimen harus lebih besar dari 0.")
    boleh = qt < qe_eksperimen
    jumlah_dibuang = int(np.sum(~boleh))
    x = waktu[boleh]
    y = np.log(qe_eksperimen - qt[boleh])
    slope, intercept, r2 = regresi_linear(x, y)
    k1 = -slope
    if k1 <= 0:
        raise ValueError("Data tidak cocok dengan PFO (k1 <= 0).")
    qe_hitung = np.exp(intercept)
    return {"x": x, "y": y, "slope": slope, "intercept": intercept,
            "r2": r2, "k1": k1, "qe_hitung": qe_hitung, "dibuang": jumlah_dibuang}


def analisis_pso(waktu, qt):
    """
    Pseudo-second-order (linear): t/qt = 1/(k2 x qe^2) + t/qe
    sumbu x = t, sumbu y = t/qt
    """
    waktu = np.array(waktu, dtype=float)
    qt = np.array(qt, dtype=float)
    if np.any(waktu <= 0) or np.any(qt <= 0):
        raise ValueError("Untuk PSO, semua nilai waktu dan qt harus lebih besar dari 0.")
    x = waktu
    y = waktu / qt
    slope, intercept, r2 = regresi_linear(x, y)
    if slope <= 0 or intercept <= 0:
        raise ValueError("Data tidak cocok dengan PSO (slope atau intercept <= 0).")
    qe_hitung = 1 / slope
    k2 = slope ** 2 / intercept
    return {"x": x, "y": y, "slope": slope, "intercept": intercept,
            "r2": r2, "k2": k2, "qe_hitung": qe_hitung}


# ---------------------------------------------------------------
# 6. KESIMPULAN MODEL TERBAIK
# ---------------------------------------------------------------
def kesimpulan_model(nama_a, r2_a, nama_b, r2_b):
    """Model dengan R^2 lebih besar dianggap lebih cocok."""
    if r2_a > r2_b:
        terbaik, r2_terbaik, lain, r2_lain = nama_a, r2_a, nama_b, r2_b
    else:
        terbaik, r2_terbaik, lain, r2_lain = nama_b, r2_b, nama_a, r2_a
    return (f"Model **{terbaik}** lebih cocok dengan data "
            f"(R² = {r2_terbaik:.4f}) dibandingkan {lain} (R² = {r2_lain:.4f}).")
