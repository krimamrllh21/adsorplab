"""
app.py
Halaman utama AdsorpLab: navigasi sidebar dan tampilan tiap fitur.
Semua rumus ada di perhitungan.py, penyimpanan riwayat ada di riwayat.py.
Jalankan dengan:  streamlit run app.py
"""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

import perhitungan as hit
import riwayat as rw

st.set_page_config(page_title="AdsorpLab")


# ---------------------------------------------------------------
# FUNGSI BANTU (dipakai di banyak halaman)
# ---------------------------------------------------------------
def ambil_tabel(data_contoh, kolom_wajib, kunci):
    """
    Menampilkan pilihan input: isi tabel langsung atau upload CSV.
    Mengembalikan DataFrame yang sudah bersih, atau None kalau data belum siap.
    """
    cara = st.radio("Cara input data", ["Isi tabel", "Upload CSV"],
                    horizontal=True, key=kunci + "_cara")

    if cara == "Upload CSV":
        file = st.file_uploader("Pilih file CSV", type="csv", key=kunci + "_file")
        if file is None:
            st.info("Silakan upload file CSV, atau pilih 'Isi tabel' untuk memakai data contoh.")
            return None
        tabel = pd.read_csv(file)
    else:
        st.caption("Klik sel untuk mengubah angka. Tambah baris lewat baris kosong paling bawah.")
        tabel = st.data_editor(data_contoh, num_rows="dynamic", key=kunci + "_tabel")

    # Cek kolom yang dibutuhkan
    kolom_hilang = [k for k in kolom_wajib if k not in tabel.columns]
    if kolom_hilang:
        st.error(f"Kolom tidak ditemukan: {', '.join(kolom_hilang)}. Kolom yang dibutuhkan: {', '.join(kolom_wajib)}.")
        return None

    # Ubah ke angka dan buang baris kosong
    tabel = tabel.copy()
    for k in kolom_wajib:
        if k != "Adsorben":
            tabel[k] = pd.to_numeric(tabel[k], errors="coerce")
    tabel = tabel.dropna(subset=kolom_wajib).reset_index(drop=True)

    if len(tabel) == 0:
        st.error("Data tidak boleh kosong. Isi minimal satu baris data.")
        return None
    return tabel


def input_volume_massa(kunci, volume_awal=50.0, massa_awal=0.1):
    """Input volume (mL atau L) dan massa (gram). Hasil volume dikembalikan dalam liter."""
    kolom1, kolom2 = st.columns(2)
    with kolom1:
        satuan = st.selectbox("Satuan volume", ["mL", "L"], key=kunci + "_satuan")
        awal = volume_awal if satuan == "mL" else volume_awal / 1000
        volume = st.number_input(f"Volume larutan V ({satuan})", min_value=0.0,
                                 value=awal, key=kunci + "_v_" + satuan)
    with kolom2:
        massa = st.number_input("Massa adsorben m (gram)", min_value=0.0,
                                value=massa_awal, format="%.4f", key=kunci + "_m")
    volume_l = hit.ml_ke_liter(volume) if satuan == "mL" else volume
    return volume_l, massa


def tombol_simpan(modul, input_teks, hasil_teks, kunci):
    """Tombol untuk menyimpan hasil ke riwayat."""
    if st.button("Simpan ke riwayat", key=kunci + "_simpan"):
        rw.simpan_riwayat(modul, input_teks, hasil_teks)
        st.success("Hasil disimpan. Lihat di menu 'Visualisasi dan Riwayat'.")


def gambar_linearisasi(x, y, slope, intercept, judul, label_x, label_y):
    """Grafik titik data dan garis regresi linear."""
    fig, ax = plt.subplots()
    ax.scatter(x, y, label="Data")
    garis_x = np.linspace(min(x), max(x), 50)
    ax.plot(garis_x, slope * garis_x + intercept, color="red", label="Regresi linear")
    ax.set_title(judul)
    ax.set_xlabel(label_x)
    ax.set_ylabel(label_y)
    ax.legend()
    return fig


def tampilkan_hasil_model(hasil, judul_grafik, label_x, label_y):
    """Menampilkan grafik linearisasi, persamaan garis, dan R²."""
    fig = gambar_linearisasi(hasil["x"], hasil["y"], hasil["slope"], hasil["intercept"],
                             judul_grafik, label_x, label_y)
    st.pyplot(fig)
    st.write(f"Persamaan garis: `{hit.teks_persamaan(hasil['slope'], hasil['intercept'])}`")
    st.write(f"R² = **{hasil['r2']:.4f}**")


# ---------------------------------------------------------------
# HALAMAN 1: KALKULATOR EFISIENSI
# ---------------------------------------------------------------
def halaman_efisiensi():
    st.header("Kalkulator Efisiensi Adsorpsi")
    st.markdown("**Rumus:** %Efisiensi = (C0 − Ce) / C0 × 100")
    st.caption("C0 = konsentrasi awal (mg/L), Ce = konsentrasi akhir/kesetimbangan (mg/L)")

    c0 = st.number_input("Konsentrasi awal C0 (mg/L)", value=100.0)
    ce = st.number_input("Konsentrasi akhir Ce (mg/L)", value=20.0)

    try:
        efisiensi = hit.hitung_efisiensi(c0, ce)
    except ValueError as pesan:
        st.error(str(pesan))
        return

    st.success(f"Efisiensi adsorpsi = {efisiensi:.2f} %")
    tombol_simpan("Efisiensi", f"C0={c0} mg/L; Ce={ce} mg/L",
                  f"Efisiensi={efisiensi:.2f} %", "efisiensi")


# ---------------------------------------------------------------
# HALAMAN 2: KALKULATOR Qe
# ---------------------------------------------------------------
def halaman_qe():
    st.header("Kalkulator Kapasitas Adsorpsi (Qe)")
    st.markdown("**Rumus:** Qe = (C0 − Ce) × V / m")
    st.caption("Qe dalam mg/g, V dalam liter, m dalam gram. Jika input dalam mL, otomatis dibagi 1000.")

    c0 = st.number_input("Konsentrasi awal C0 (mg/L)", value=100.0)
    ce = st.number_input("Konsentrasi akhir Ce (mg/L)", value=20.0)
    volume_l, massa = input_volume_massa("qe")

    try:
        qe = hit.hitung_qe(c0, ce, volume_l, massa)
    except ValueError as pesan:
        st.error(str(pesan))
        return

    st.success(f"Kapasitas adsorpsi Qe = {qe:.4f} mg/g")
    tombol_simpan("Qe", f"C0={c0} mg/L; Ce={ce} mg/L; V={volume_l:.4f} L; m={massa} g",
                  f"Qe={qe:.4f} mg/g", "qe")


# ---------------------------------------------------------------
# HALAMAN 3: ANALISIS ISOTERM
# ---------------------------------------------------------------
def halaman_isoterm():
    st.header("Analisis Isoterm Adsorpsi")
    st.markdown("""
**Rumus:**
- Qe = (C0 − Ce) × V / m
- Langmuir (linear): Ce/qe = (1/qmax)·Ce + 1/(qmax·KL)  → plot Ce/qe terhadap Ce
- Freundlich (linear): log qe = log KF + (1/n)·log Ce  → plot log qe terhadap log Ce
""")
    st.caption("Satuan: C0 dan Ce dalam mg/L, V dalam mL atau L, m dalam gram, qmax dalam mg/g, KL dalam L/mg.")

    volume_l, massa = input_volume_massa("isoterm")
    contoh = pd.read_csv("data_contoh/isoterm.csv")
    tabel = ambil_tabel(contoh, ["C0", "Ce"], "isoterm")
    if tabel is None:
        return

    try:
        tabel = hit.hitung_tabel_c0_ce(tabel, volume_l, massa)
    except ValueError as pesan:
        st.error(str(pesan))
        return
    st.write("Data dan hasil Qe:")
    st.dataframe(tabel)

    ce = tabel["Ce"]
    qe = tabel["Qe (mg/g)"]

    # Hitung kedua model. Kalau salah satu gagal, tampilkan pesan error-nya.
    langmuir = None
    freundlich = None
    kolom_l, kolom_f = st.columns(2)
    with kolom_l:
        st.subheader("Langmuir")
        try:
            langmuir = hit.analisis_langmuir(ce, qe)
            tampilkan_hasil_model(langmuir, "Linearisasi Langmuir", "Ce (mg/L)", "Ce/qe (g/L)")
            st.write(f"qmax = **{langmuir['qmax']:.4f}** mg/g")
            st.write(f"KL = **{langmuir['KL']:.4f}** L/mg")
        except ValueError as pesan:
            st.error(str(pesan))
    with kolom_f:
        st.subheader("Freundlich")
        try:
            freundlich = hit.analisis_freundlich(ce, qe)
            tampilkan_hasil_model(freundlich, "Linearisasi Freundlich", "log Ce", "log qe")
            st.write(f"KF = **{freundlich['KF']:.4f}** (mg/g)(L/mg)^(1/n)")
            st.write(f"n = **{freundlich['n']:.4f}**")
        except ValueError as pesan:
            st.error(str(pesan))

    if langmuir is not None and freundlich is not None:
        kesimpulan = hit.kesimpulan_model("Langmuir", langmuir["r2"], "Freundlich", freundlich["r2"])
        st.info(kesimpulan)
        tombol_simpan("Isoterm", f"{len(tabel)} titik data; V={volume_l:.4f} L; m={massa} g",
                      (f"Langmuir: qmax={langmuir['qmax']:.4f}, KL={langmuir['KL']:.4f}, R2={langmuir['r2']:.4f}; "
                       f"Freundlich: KF={freundlich['KF']:.4f}, n={freundlich['n']:.4f}, R2={freundlich['r2']:.4f}"),
                      "isoterm")


# ---------------------------------------------------------------
# HALAMAN 4: ANALISIS KINETIKA
# ---------------------------------------------------------------
def halaman_kinetika():
    st.header("Analisis Kinetika Adsorpsi")
    st.markdown("""
**Rumus:**
- Pseudo-first-order (PFO): ln(qe − qt) = ln qe − k1·t  → plot ln(qe − qt) terhadap t
- Pseudo-second-order (PSO): t/qt = 1/(k2·qe²) + t/qe  → plot t/qt terhadap t
""")
    st.caption("Satuan: waktu dalam menit, qt dan qe dalam mg/g, k1 dalam 1/menit, k2 dalam g/(mg·menit).")

    contoh = pd.read_csv("data_contoh/kinetika.csv")
    tabel = ambil_tabel(contoh, ["Waktu (menit)", "qt (mg/g)"], "kinetika")
    if tabel is None:
        return

    waktu = tabel["Waktu (menit)"]
    qt = tabel["qt (mg/g)"]

    # PFO butuh qe eksperimen. Secara bawaan kita pakai qt paling besar dikali 1.05
    # supaya titik terakhir tidak dibuang (ln(0) tidak bisa dihitung).
    qe_eksperimen = st.number_input("qe eksperimen untuk PFO (mg/g)",
                                    value=float(round(qt.max() * 1.05, 2)),
                                    help="Biasanya diisi qt saat kesetimbangan. Harus lebih besar dari qt yang dipakai.")

    pfo = None
    pso = None
    kolom_a, kolom_b = st.columns(2)
    with kolom_a:
        st.subheader("Pseudo-first-order")
        try:
            pfo = hit.analisis_pfo(waktu, qt, qe_eksperimen)
            tampilkan_hasil_model(pfo, "Linearisasi PFO", "t (menit)", "ln(qe − qt)")
            st.write(f"k1 = **{pfo['k1']:.5f}** 1/menit")
            st.write(f"qe hitung = **{pfo['qe_hitung']:.4f}** mg/g")
            if pfo["dibuang"] > 0:
                st.warning(f"{pfo['dibuang']} titik dibuang karena qt ≥ qe eksperimen.")
        except ValueError as pesan:
            st.error(str(pesan))
    with kolom_b:
        st.subheader("Pseudo-second-order")
        try:
            pso = hit.analisis_pso(waktu, qt)
            tampilkan_hasil_model(pso, "Linearisasi PSO", "t (menit)", "t/qt (menit·g/mg)")
            st.write(f"k2 = **{pso['k2']:.5f}** g/(mg·menit)")
            st.write(f"qe hitung = **{pso['qe_hitung']:.4f}** mg/g")
        except ValueError as pesan:
            st.error(str(pesan))

    if pfo is not None and pso is not None:
        kesimpulan = hit.kesimpulan_model("Pseudo-first-order", pfo["r2"], "Pseudo-second-order", pso["r2"])
        st.info(kesimpulan)
        tombol_simpan("Kinetika", f"{len(tabel)} titik data",
                      (f"PFO: k1={pfo['k1']:.5f}, qe={pfo['qe_hitung']:.4f}, R2={pfo['r2']:.4f}; "
                       f"PSO: k2={pso['k2']:.5f}, qe={pso['qe_hitung']:.4f}, R2={pso['r2']:.4f}"),
                      "kinetika")


# ---------------------------------------------------------------
# HALAMAN 5: PENGARUH WAKTU KONTAK
# ---------------------------------------------------------------
def halaman_waktu():
    st.header("Pengaruh Waktu Kontak")
    st.markdown("Grafik **qt (mg/g)** terhadap **waktu kontak (menit)**.")

    contoh = pd.read_csv("data_contoh/waktu_kontak.csv")
    tabel = ambil_tabel(contoh, ["Waktu (menit)", "qt (mg/g)"], "waktu")
    if tabel is None:
        return
    if (tabel["Waktu (menit)"] < 0).any() or (tabel["qt (mg/g)"] < 0).any():
        st.error("Waktu dan qt tidak boleh negatif.")
        return

    tabel = tabel.sort_values("Waktu (menit)")
    fig, ax = plt.subplots()
    ax.plot(tabel["Waktu (menit)"], tabel["qt (mg/g)"], marker="o")
    ax.set_xlabel("Waktu kontak (menit)")
    ax.set_ylabel("qt (mg/g)")
    ax.set_title("Pengaruh waktu kontak terhadap qt")
    st.pyplot(fig)

    waktu_optimum = tabel.loc[tabel["qt (mg/g)"].idxmax(), "Waktu (menit)"]
    st.write(f"qt tertinggi = **{tabel['qt (mg/g)'].max():.4f} mg/g** pada menit ke-**{waktu_optimum:g}**.")
    tombol_simpan("Waktu kontak", f"{len(tabel)} titik data",
                  f"qt maks={tabel['qt (mg/g)'].max():.4f} mg/g pada {waktu_optimum:g} menit", "waktu")


# ---------------------------------------------------------------
# HALAMAN 6: PENGARUH KONSENTRASI AWAL
# ---------------------------------------------------------------
def halaman_konsentrasi():
    st.header("Pengaruh Konsentrasi Awal")
    st.markdown("""
**Rumus:**
- %Efisiensi = (C0 − Ce) / C0 × 100
- Qe = (C0 − Ce) × V / m
""")
    volume_l, massa = input_volume_massa("konsentrasi")
    contoh = pd.read_csv("data_contoh/konsentrasi_awal.csv")
    tabel = ambil_tabel(contoh, ["C0", "Ce"], "konsentrasi")
    if tabel is None:
        return

    try:
        tabel = hit.hitung_tabel_c0_ce(tabel, volume_l, massa)
    except ValueError as pesan:
        st.error(str(pesan))
        return
    tabel = tabel.sort_values("C0")
    st.dataframe(tabel)

    # Dua grafik: efisiensi dan Qe terhadap C0
    kolom1, kolom2 = st.columns(2)
    with kolom1:
        fig1, ax1 = plt.subplots()
        ax1.plot(tabel["C0"], tabel["Efisiensi (%)"], marker="o", color="green")
        ax1.set_xlabel("C0 (mg/L)")
        ax1.set_ylabel("Efisiensi (%)")
        ax1.set_title("Efisiensi vs C0")
        st.pyplot(fig1)
    with kolom2:
        fig2, ax2 = plt.subplots()
        ax2.plot(tabel["C0"], tabel["Qe (mg/g)"], marker="o", color="blue")
        ax2.set_xlabel("C0 (mg/L)")
        ax2.set_ylabel("Qe (mg/g)")
        ax2.set_title("Qe vs C0")
        st.pyplot(fig2)

    tombol_simpan("Konsentrasi awal", f"{len(tabel)} variasi C0; V={volume_l:.4f} L; m={massa} g",
                  f"Efisiensi {tabel['Efisiensi (%)'].min():.2f}-{tabel['Efisiensi (%)'].max():.2f} %; "
                  f"Qe {tabel['Qe (mg/g)'].min():.4f}-{tabel['Qe (mg/g)'].max():.4f} mg/g",
                  "konsentrasi")


# ---------------------------------------------------------------
# HALAMAN 7: PERBANDINGAN ADSORBEN
# ---------------------------------------------------------------
def halaman_perbandingan():
    st.header("Perbandingan Adsorben")
    st.markdown("""
**Rumus:**
- %Efisiensi = (C0 − Ce) / C0 × 100
- Qe = (C0 − Ce) × V / m  (V dalam liter = V_mL / 1000)
""")
    st.caption("Kolom: Adsorben (nama bebas), C0 (mg/L), Ce (mg/L), V_mL (mL), m_g (gram).")

    contoh = pd.read_csv("data_contoh/perbandingan_adsorben.csv")
    kolom_wajib = ["Adsorben", "C0", "Ce", "V_mL", "m_g"]
    tabel = ambil_tabel(contoh, kolom_wajib, "banding")
    if tabel is None:
        return

    # Hitung efisiensi dan Qe untuk tiap adsorben
    daftar_efisiensi = []
    daftar_qe = []
    for nomor, baris in tabel.iterrows():
        try:
            daftar_efisiensi.append(hit.hitung_efisiensi(baris["C0"], baris["Ce"]))
            daftar_qe.append(hit.hitung_qe(baris["C0"], baris["Ce"],
                                           hit.ml_ke_liter(baris["V_mL"]), baris["m_g"]))
        except ValueError as pesan:
            st.error(f"Baris ke-{nomor + 1} ({baris['Adsorben']}): {pesan}")
            return
    tabel["Efisiensi (%)"] = daftar_efisiensi
    tabel["Qe (mg/g)"] = daftar_qe
    st.dataframe(tabel)

    kolom1, kolom2 = st.columns(2)
    with kolom1:
        fig1, ax1 = plt.subplots()
        ax1.bar(tabel["Adsorben"], tabel["Efisiensi (%)"], color="green")
        ax1.set_ylabel("Efisiensi (%)")
        ax1.set_title("Perbandingan efisiensi")
        plt.setp(ax1.get_xticklabels(), rotation=30, ha="right")
        st.pyplot(fig1)
    with kolom2:
        fig2, ax2 = plt.subplots()
        ax2.bar(tabel["Adsorben"], tabel["Qe (mg/g)"], color="blue")
        ax2.set_ylabel("Qe (mg/g)")
        ax2.set_title("Perbandingan Qe")
        plt.setp(ax2.get_xticklabels(), rotation=30, ha="right")
        st.pyplot(fig2)

    terbaik = tabel.loc[tabel["Efisiensi (%)"].idxmax(), "Adsorben"]
    st.info(f"Adsorben dengan efisiensi tertinggi: **{terbaik}**.")
    tombol_simpan("Perbandingan adsorben", ", ".join(tabel["Adsorben"].astype(str)),
                  "; ".join(f"{a}: {e:.2f} %, {q:.4f} mg/g" for a, e, q in
                            zip(tabel["Adsorben"], tabel["Efisiensi (%)"], tabel["Qe (mg/g)"])),
                  "banding")


# ---------------------------------------------------------------
# HALAMAN 8: VISUALISASI DAN RIWAYAT
# ---------------------------------------------------------------
def halaman_riwayat():
    st.header("Visualisasi dan Riwayat")
    data = rw.baca_riwayat()

    if len(data) == 0:
        st.info("Riwayat masih kosong. Simpan hasil dari halaman lain dengan tombol 'Simpan ke riwayat'.")
        return

    st.dataframe(data)

    # Grafik batang jumlah analisis per modul
    jumlah = data["Modul"].value_counts()
    fig, ax = plt.subplots()
    ax.bar(jumlah.index, jumlah.values)
    ax.set_ylabel("Jumlah analisis tersimpan")
    ax.set_title("Jumlah analisis per modul")
    plt.setp(ax.get_xticklabels(), rotation=30, ha="right")
    st.pyplot(fig)

    st.download_button("Download riwayat (CSV)", data.to_csv(index=False).encode("utf-8"),
                       file_name="riwayat_adsorplab.csv", mime="text/csv")

    if st.button("Hapus semua riwayat"):
        rw.hapus_riwayat()
        st.success("Riwayat dihapus. Pilih menu lain lalu kembali untuk menyegarkan tampilan.")


# ---------------------------------------------------------------
# NAVIGASI SIDEBAR
# ---------------------------------------------------------------
HALAMAN = {
    "1. Kalkulator Efisiensi": halaman_efisiensi,
    "2. Kalkulator Kapasitas (Qe)": halaman_qe,
    "3. Analisis Isoterm": halaman_isoterm,
    "4. Analisis Kinetika": halaman_kinetika,
    "5. Pengaruh Waktu Kontak": halaman_waktu,
    "6. Pengaruh Konsentrasi Awal": halaman_konsentrasi,
    "7. Perbandingan Adsorben": halaman_perbandingan,
    "8. Visualisasi dan Riwayat": halaman_riwayat,
}

st.title("AdsorpLab")
st.sidebar.title("Menu")
pilihan = st.sidebar.radio("Pilih fitur", list(HALAMAN.keys()))
HALAMAN[pilihan]()
