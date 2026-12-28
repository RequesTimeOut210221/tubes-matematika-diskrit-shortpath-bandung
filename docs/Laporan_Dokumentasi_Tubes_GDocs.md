# LAPORAN TUGAS BESAR (TUGAS APLIKATIF) MATEMATIKA DISKRIT

**Konsep Saran Sistem Informasi Kota Cerdas dan Edukasi: Optimasi Rute Ambulans Menuju Rumah Sakit Rujukan Terdekat di Kota Bandung Menggunakan Algoritma Dijkstra dengan Pembobotan Tingkat Kemacetan**

- **Mata Kuliah:** Matematika Diskrit (Kajian 3 — Short-Path)
- **Program Studi:** D3 Sistem Informasi, Fakultas Ilmu Terapan, Universitas Telkom
- **Kelompok / Kelas:** Kelompok [Nomor] | Kelas [Kelas]
- **Anggota Tim:**
  1. [NIM] — [Nama Lengkap 1]
  2. [NIM] — [Nama Lengkap 2]
  3. [NIM] — [Nama Lengkap 3]
- **Dosen Pengampu:** [Nama Dosen]
- **Semester / Tahun Akademik:** Semester Ganjil 2026/2027

---

## BAB 1 | PENDAHULUAN

### 1.1 Latar Belakang dan Studi Kasus

Kecepatan penanganan kegawatdaruratan medis (*golden period*) sangat menentukan keselamatan pasien. Di Kota Bandung, kepadatan lalu lintas pada jam sibuk menyebabkan ruas jalan dengan jarak fisik terpendek sering kali memiliki waktu tempuh yang jauh lebih lama dibanding jalur alternatif.

Proyek ini disusun sebagai **konsep saran Sistem Informasi Kota Cerdas (*Smart City*) dan media edukasi akademik** — **bukan** sebagai sistem operasional ambulans nyata, melainkan sebuah prototipe ide berbasis Teori Graf (*Weighted Graph*) yang menunjukkan bagaimana materi **Kajian 3 Matematika Diskrit (Short-Path)** dapat diterjemahkan dari teori matematis menjadi aplikasi web interaktif (*"Dari Teori Menjadi Aplikasi"*).

### 1.2 Rumusan Masalah

1. Bagaimana memodelkan jaringan jalan arteri utama dan 5 rumah sakit rujukan Kota Bandung ke dalam graf berbobot G = (V, E, w) dengan pembobotan tingkat kemacetan?
2. Bagaimana menerapkan Algoritma Dijkstra secara eksplisit untuk menentukan rekomendasi RS rujukan tercepat pada berbagai skenario kemacetan?
3. Bagaimana perbandingan hasil Algoritma Dijkstra terhadap Algoritma TKD-Hapus (*Teten Kustendi, 2009*) serta bagaimana menyajikan keduanya secara edukatif dalam prototipe aplikasi web?

### 1.3 Tujuan Proyek

- Menyusun model graf Kota Bandung berbasis koordinat geografis riil dan klasifikasi RS rujukan resmi Kemenkes RI.
- Mengimplementasikan Algoritma Dijkstra dan TKD-Hapus dari nol (*from scratch*) lengkap dengan tabel iterasi untuk verifikasi perhitungan manual.
- Membangun prototipe web interaktif (Python + Streamlit + Folium) sebagai sarana edukasi dan usulan konsep Sistem Informasi Kota Cerdas.

### 1.4 Ruang Lingkup dan Batasan

- **Sifat Sistem:** Prototipe konseptual untuk tujuan edukasi Matematika Diskrit dan saran pengembangan Sistem Informasi Kota Cerdas (belum terhubung ke layanan operasional darurat maupun API lalu lintas waktu nyata).
- **Wilayah:** Dibatasi secara tegas di dalam wilayah administratif **Kota Bandung** dengan **17 simpul utama** (5 RS Rujukan Tipe A & Tipe B serta 12 simpang jalan arteri utama) dan **29 ruas jalan arteri**.

---

## BAB 2 | LANDASAN TEORI

### 2.1 Teori Graf dan Graf Berbobot

Graf didefinisikan sebagai G = (V, E), dengan V adalah himpunan simpul (*vertices*) dan E adalah himpunan sisi (*edges*). Pada graf berbobot, setiap sisi e = (u, v) memiliki bobot numerik positif w(e) > 0 yang merepresentasikan waktu tempuh efektif dalam menit. Berdasarkan Lemma Jabat Tangan, jumlah derajat seluruh simpul memenuhi total derajat = 2 × |E|.

### 2.2 Algoritma Dijkstra

Algoritma Dijkstra menyelesaikan masalah *Single-Source Shortest Path* pada graf berbobot non-negatif dengan memilih simpul belum dikunjungi berjarak kumulatif minimum secara berulang dan melakukan relaksasi terhadap seluruh simpul tetangganya. Karena seluruh bobot waktu tempuh bernilai positif, Dijkstra menjamin solusi optimal secara global.

### 2.3 Algoritma TKD-Hapus (Teten Kustendi, 2009)

Sesuai materi Kajian 3, Algoritma TKD-Hapus mengurutkan sisi dari bobot paling besar ke paling kecil, lalu menghapus sisi berbobot tertinggi satu per satu selama simpul asal dan tujuan tetap terhubung (sisi jembatan tidak boleh dihapus). Proses berhenti ketika tidak ada lagi sisi yang dapat dihapus tanpa memutus jalur tujuan.

---

## BAB 3 | METODOLOGI DAN PEMODELAN GRAF KOTA BANDUNG

### 3.1 Dasar Pemilihan 5 Rumah Sakit Rujukan

Pemilihan 5 rumah sakit rujukan didasarkan pada 3 kriteria objektif yang diverifikasi melalui data Kemenkes RI, Dinkes Kota Bandung, dan Google Maps:

1. **Klasifikasi Resmi Kemenkes RI (RS Umum Tipe A & Tipe B):** Hanya memilih Rumah Sakit Umum (bukan RS Khusus Ibu & Anak, Mata, atau Paru) dengan kelas tertinggi (Tipe A dan Tipe B) serta layanan IGD 24 jam.
2. **Sebaran Geografis 5 Zona Kota Bandung:** Mewakili zona Utara–Barat Laut, Utara–Timur Laut, Tengah–Barat, Selatan–Barat Daya, dan Timur–Tenggara agar tidak menumpuk di satu kecamatan.
3. **Keterwakilan Kepemilikan:** Mencakup RS Rujukan Pusat Kemenkes (RSHS), RSUD Pemkot Bandung (RSUD Bandung Kiwari), dan RS Swasta utama.

| ID Simpul | Nama Rumah Sakit | Klasifikasi | Zona Kota Bandung | Koordinat (Lat, Lon) |
| :--- | :--- | :--- | :--- | :--- |
| RSHS | RSUP Dr. Hasan Sadikin | Tipe A (Kemenkes RI) | Utara - Barat Laut | -6.8982, 107.5984 |
| RS_BORROMEUS | RS Santo Borromeus | Tipe B (Swasta) | Utara - Timur Laut | -6.8940, 107.6137 |
| RS_SANTOSA | RS Santosa Bandung Central | Tipe A (Swasta) | Tengah - Barat | -6.9159, 107.6005 |
| RS_KIWARI | RSUD Bandung Kiwari | Tipe B (RSUD Pemkot) | Selatan - Barat Daya | -6.9434, 107.5916 |
| RS_ALISLAM | RS Al-Islam Bandung | Tipe B (Swasta) | Timur - Tenggara | -6.9398, 107.6688 |

**Catatan Pengecualian RS Besar Lain pada Model 5-Simpul Inti:**
- **RS Hermina Pasteur (Tipe B):** Berada satu koridor Jl. Pasteur dengan RSHS (Tipe A), sehingga diwakili RSHS untuk menghindari redundansi klaster geografis.
- **Edelweiss Hospital & RS Muhammadiyah:** Berada pada klasifikasi Tipe C.
- **RSIA Limijati & RSIA Melinda:** Merupakan RS Khusus Ibu & Anak (bukan RS Umum gawat darurat menyeluruh).
- **Mayapada Hospital Bandung & Hermina Arcamanik:** Merupakan RS besar yang sangat layak, namun tidak dimasukkan ke 5 simpul inti demi menjaga graf tetap ringkas untuk verifikasi manual. Arsitektur data berbasis JSON bersifat modular sehingga RS tambahan dapat dimasukkan kapan saja pada pengembangan lanjutan.

### 3.2 Formula Pembobotan Kemacetan dan Struktur Graf

Model graf memiliki **17 simpul** dan **29 sisi** (total derajat = 58 = 2 × 29, setiap simpul berderajat minimal 2). Bobot efektif setiap ruas jalan dihitung menggunakan rumus:

`w(e) = t_dasar(e) × k_macet(e)`

| Kondisi Lalu Lintas | Nilai Faktor Kemacetan (k_macet) | Makna pada Simulasi |
| :--- | :--- | :--- |
| Lancar | 1.0 | Kondisi lalu lintas normal (misal pukul 10.00 WIB) |
| Padat / Sedang | 1.6 | Kepadatan menengah pada ruas penghubung |
| Macet Berat | 2.5 | Kemacetan jam sibuk pagi/sore Kota Bandung |
| Jalan Ditutup / Banjir | Tak Hingga (∞) | Sisi dinonaktifkan sementara pada graf |

### 3.3 Visualisasi Model Graf Kota Bandung

*(Gambar 3.1 Model Graf Jaringan Jalan Arteri Kota Bandung disisipkan di bawah ini)*

---

## BAB 4 | IMPLEMENTASI PROTOTIPE DAN PENGUJIAN

### 4.1 Arsitektur Prototipe Web Interaktif

Prototipe dibangun menggunakan Python 3, Streamlit, dan Folium (peta interaktif Leaflet Kota Bandung). Algoritma Dijkstra dan TKD-Hapus ditulis secara eksplisit pada modul `src/algorithms.py` agar tabel iterasi setiap langkah dapat diperiksa secara transparan untuk tujuan edukasi.

### 4.2 Hasil Simulasi Skenario Lancar vs. Jam Sibuk Sore (Titik Kejadian: Simpang Buahbatu)

| Peringkat | RS Rujukan | Waktu Lancar | Waktu Jam Sibuk Sore | Jarak | Rute Optimal (Sore) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | RS Al-Islam Bandung | 11.0 mnt | 27.5 mnt | 4.6 km | BUAHBATU → KIARACONDONG → RS_ALISLAM |
| 2 | RSUD Bandung Kiwari | 12.0 mnt | 26.25 mnt | 5.3 km | BUAHBATU → LEUWIPANJANG → RS_KIWARI |
| 3 | RS Santosa Bandung Central | 19.0 mnt | 39.0 mnt | 7.6 km | BUAHBATU → LASWI → KOSAMBI → ALUN_ALUN → RS_SANTOSA |
| 4 | RS Santo Borromeus | 21.0 mnt | 32.0 mnt | 8.1 km | BUAHBATU → LASWI → KOSAMBI → GASIBU → RS_BORROMEUS |
| 5 | RSUP Dr. Hasan Sadikin | 25.0 mnt | 43.0 mnt | 10.0 km | BUAHBATU → LASWI → KOSAMBI → GASIBU → DAGO → RSHS |

*(Gambar 4.1 Perbandingan Rute Optimal Lancar vs. Jam Sibuk Sore disisipkan di bawah ini)*

### 4.3 Perbandingan Algoritma Dijkstra vs. TKD-Hapus

Pada pengujian 5 pasangan skenario uji di Kota Bandung, Algoritma Dijkstra selalu menghasilkan total waktu tempuh lebih kecil atau sama dengan TKD-Hapus. Hal ini mengonfirmasi keunggulan jaminan optimalitas global Dijkstra dibanding pendekatan greedy penghapusan sisi terberat pada TKD-Hapus.

*(Gambar 4.2 Grafik Perbandingan Dijkstra vs. TKD-Hapus disisipkan di bawah ini)*

### 4.4 Verifikasi Otomatis (Unit Testing)

Seluruh logika algoritma dan integritas graf telah diuji menggunakan `pytest` (`tests/test_algorithms.py`) dengan hasil **5/5 PASSED**:
1. `test_bandung_graph_integrity` — Validasi 17 simpul, 5 RS, dan tanpa simpul terpencil.
2. `test_dijkstra_exact_manual_graph` — Validasi kesesuaian 100% dengan hitungan manual.
3. `test_dijkstra_reroutes_under_heavy_traffic_and_blockage` — Validasi pengalihan otomatis saat Jl. Pasteur ditutup (RSHS → RS Santosa, 7.5 menit).
4. `test_tkd_hapus_preserves_connectivity_and_valid_path` — Validasi konektivitas dan perbandingan Dijkstra ≤ TKD-Hapus.
5. `test_unreachable_when_all_incident_edges_blocked` — Validasi penanganan saat seluruh akses tertutup.

---

## BAB 5 | DOKUMENTASI PENGERJAAN PROYEK

| Tahap | Aktivitas Utama | Luaran / Bukti Pengerjaan |
| :--- | :--- | :--- |
| Tahap 1 | Brainstorming 4 Opsi Kajian 3 & Analisis Referensi PRK BRIN (KOMPAK) | Penetapan topik Short-Path Kota Bandung sebagai saran Sistem Informasi Kota Cerdas & Edukasi. |
| Tahap 2 | Verifikasi Klasifikasi RS Kemenkes RI & Koordinat Google Maps | Dataset 5 RS Rujukan Tipe A & B dan 12 simpang utama Kota Bandung terverifikasi. |
| Tahap 3 | Pemodelan Graf & Implementasi Algoritma From Scratch | `data/bandung_graph.json` dan `src/algorithms.py` (Dijkstra + TKD-Hapus). |
| Tahap 4 | Pengembangan Prototipe Web Interaktif & Automated Testing | `app.py` (Streamlit + Folium) dan 5/5 unit test `pytest` lulus. |
| Tahap 5 | Penyusunan Laporan, Dokumentasi, Slide Presentasi & Poster Edukasi | Dokumen Google Docs, Laporan DOCX, Slide Presentasi Canva, dan Poster Infografis Canva. |

---

## BAB 6 | KESIMPULAN DAN SARAN

1. **Kesimpulan:** Konsep pemodelan jaringan jalan arteri Kota Bandung (17 simpul, 29 sisi) menggunakan Algoritma Dijkstra dengan pembobotan kemacetan berhasil menunjukkan secara edukatif bagaimana Teori Graf dapat menjadi fondasi rekomendasi rute darurat pada Sistem Informasi Kota Cerdas.
2. **Saran Pengembangan:** Karena sistem ini masih berupa konsep ide akademik, pengembangan menuju implementasi nyata di masa depan memerlukan integrasi data lalu lintas waktu nyata (*real-time traffic API*), pemodelan graf berarah untuk jalan satu arah di Kota Bandung, serta perluasan cakupan simpul RS rujukan melalui berkas JSON modular.

---

## DAFTAR PUSTAKA

1. Tim Dosen Matematika Diskrit D3SI Universitas Telkom. *Modul Kajian 3: Graf, Pewarnaan Graf, dan Short Path*.
2. Dijkstra, E. W. (1959). *A Note on Two Problems in Connexion with Graphs*. Numerische Mathematik, 1, 269–271.
3. Kustendi, T. (2009). *Algoritma TKD-Hapus untuk Pencarian Lintasan Terpendek*.
4. Kementerian Kesehatan RI & Dinas Kesehatan Kota Bandung. *Data Klasifikasi Rumah Sakit Umum Tipe A dan Tipe B Kota Bandung*.
5. Pusat Riset Komputasi (PRK) BRIN. *Seri KOMPAK #11: Aplikasi Berbasis Web untuk Optimalisasi Menggunakan Konsep Jarak pada Graf*.
