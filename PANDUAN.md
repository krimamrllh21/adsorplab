# Panduan AdsorpLab

## A. Menjalankan di komputer
1. Instal Python dari python.org (centang "Add Python to PATH").
2. Buka terminal/CMD di dalam folder adsorplab.
3. (Disarankan) buat lingkungan virtual:
   - Windows: `python -m venv venv` lalu `venv\Scripts\activate`
   - Mac/Linux: `python3 -m venv venv` lalu `source venv/bin/activate`
4. `pip install -r requirements.txt`
5. `streamlit run app.py`

## B. Upload ke GitHub dari nol
1. Buat akun di github.com, instal Git dari git-scm.com.
2. Di GitHub klik New repository, nama `adsorplab`, Public, jangan centang "Add a README" (sudah ada). Klik Create.
3. Di terminal, dalam folder adsorplab (hanya sekali di awal):
   ```
   git config --global user.name "Nama Anda"
   git config --global user.email "email@anda.com"
   ```
4. Jalankan berurutan:
   ```
   git init
   git add .
   git commit -m "Versi pertama AdsorpLab"
   git branch -M main
   git remote add origin https://github.com/USERNAME/adsorplab.git
   git push -u origin main
   ```
   Ganti USERNAME dengan username GitHub Anda. Saat diminta login, gunakan akun GitHub (password diganti Personal Access Token: GitHub > Settings > Developer settings > Personal access tokens).
5. Setelah ada perubahan kode: `git add .`, `git commit -m "pesan perubahan"`, `git push`.

## C. Deploy gratis ke Streamlit Community Cloud
1. Buka share.streamlit.io, login dengan akun GitHub.
2. Klik Create app (atau New app), pilih repository `adsorplab`, branch `main`, Main file path `app.py`.
3. Klik Deploy. Tunggu beberapa menit sampai muncul link aplikasi (https://....streamlit.app).
4. Setiap kali `git push`, aplikasi ikut diperbarui otomatis.

## D. Cara menguji tiap fitur (data contoh)
Semua halaman sudah terisi data contoh, jadi tinggal dibuka.

1. Efisiensi: C0 = 100, Ce = 20 → **80.00 %**. Coba Ce = 120 → pesan error "Ce tidak boleh lebih besar dari C0". Coba C0 = 0 → error "C0 harus lebih besar dari 0".
2. Qe: C0 = 100, Ce = 20, V = 50 mL, m = 0.1 g → **40.0000 mg/g**. Ganti satuan ke L dan isi 0.05 → hasil sama.
3. Isoterm (data contoh, V = 50 mL, m = 0.1 g): Langmuir qmax ≈ **50.27 mg/g**, KL ≈ **0.0496 L/mg**, R² ≈ **0.9997**. Freundlich KF ≈ **5.08**, n ≈ **2.03**, R² ≈ **0.9715**. Kesimpulan: **Langmuir** lebih cocok.
4. Kinetika (data contoh): PSO k2 ≈ **0.0041**, qe hitung ≈ **24.90 mg/g**, R² ≈ **0.9999**. PFO k1 ≈ **0.0219 1/menit**, R² ≈ **0.9422**. Kesimpulan: **pseudo-second-order** lebih cocok.
5. Waktu kontak: grafik naik lalu landai, qt tertinggi **23.04 mg/g** pada menit ke-**120**.
6. Konsentrasi awal: efisiensi turun dari ≈ 80 % ke ≈ 50 %, Qe naik dari ≈ 10.05 ke ≈ 40.20 mg/g.
7. Perbandingan adsorben: efisiensi Bentonit 55 %, Zeolit 62 %, Karbon aktif 85 %, Nanokomposit 92 % (Qe 27.5, 31.0, 42.5, 46.0 mg/g). Tertinggi: Nanokomposit. (Data ini hanya contoh dummy.)
8. Riwayat: di halaman lain klik "Simpan ke riwayat", lalu buka menu 8. Tabel muncul, coba tombol Download CSV. Uji upload: pilih "Upload CSV" lalu unggah file dari folder data_contoh.

Uji error data: kosongkan semua baris tabel → pesan "Data tidak boleh kosong". Upload CSV dengan nama kolom salah → pesan kolom tidak ditemukan.

## E. Error umum
- `streamlit: command not found` → pakai `python -m streamlit run app.py`, atau aktifkan lingkungan virtual.
- `ModuleNotFoundError: No module named ...` → jalankan `pip install -r requirements.txt` di lingkungan yang sama.
- `FileNotFoundError: data_contoh/...` → jalankan `streamlit run app.py` dari dalam folder adsorplab, bukan dari folder lain.
- `git push` ditolak / diminta password → gunakan Personal Access Token, atau login lewat GitHub Desktop.
- `remote origin already exists` → `git remote set-url origin https://github.com/USERNAME/adsorplab.git`.
- Deploy gagal di Streamlit Cloud → cek `requirements.txt` ada di root repo dan nama file utama `app.py`.
- Grafik/hasil error "tidak cocok dengan model" → data tidak sesuai model (slope atau intercept negatif); periksa data atau jumlah titik (minimal 3).
- Riwayat hilang di Streamlit Cloud → normal; gunakan Download CSV.
