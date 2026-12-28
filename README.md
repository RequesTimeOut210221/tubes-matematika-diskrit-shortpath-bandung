# Optimasi Rute Ambulans Menuju RS Rujukan Terdekat di Kota Bandung (Short-Path)

Aplikasi web interaktif untuk **Tugas Besar / Tugas Aplikatif Matematika Diskrit (Kajian 3 — Short-Path)** menggunakan **Algoritma Dijkstra** dan **Algoritma TKD-Hapus** (*Teten Kustendi, 2009*) dengan pembobotan tingkat kemacetan.

## Fitur Utama
- **Pemodelan Graf Kota Bandung:** 17 simpul (5 RS Rujukan Tipe A & Tipe B terverifikasi Kemenkes RI & Google Maps + 12 simpang arteri utama) dan 29 ruas jalan arteri.
- **Pembobotan Kemacetan Dinamis:** $w(e) = t_{\text{dasar}}(e) \times k_{\text{macet}}(e)$ dengan preset *Lancar*, *Jam Sibuk Pagi*, *Jam Sibuk Sore*, serta simulasi ruas macet berat & jalan ditutup ($\infty$).
- **Peta Interaktif Folium:** Visualisasi jaringan jalan berwarna sesuai kemacetan dan sorotan rute optimal ambulans.
- **Verifikasi Matematis:** Tabel iterasi langkah-demi-langkah Dijkstra dan tab perbandingan langsung dengan **Algoritma TKD-Hapus**.

## Cara Menjalankan Secara Lokal
```powershell
pip install -r requirements.txt
pytest tests/test_algorithms.py -v
streamlit run app.py
```
