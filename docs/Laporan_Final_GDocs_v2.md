# LAPORAN TUGAS BESAR (TUGAS APLIKATIF)

## MATA KULIAH: MATEMATIKA DISKRIT (KAJIAN 3 — SHORT-PATH)

### OPTIMASI RUTE AMBULANS MENUJU RUMAH SAKIT RUJUKAN TERDEKAT DI KOTA BANDUNG MENGGUNAKAN ALGORITMA DIJKSTRA DENGAN PEMBOBOTAN TINGKAT KEMACETAN
*(Konsep Saran Sistem Informasi Kota Cerdas dan Edukasi)*

**Disusun oleh:**

| No. | NIM | Nama Mahasiswa |
| :-: | :--- | :--- |
| 1 | 607012400051 | Mas'ud Ibnu Zarnuji |
| 2 | 607012500001 | Rifa Nur Alifa |
| 3 | [NIM Rio Dimas Afrizal] | Rio Dimas Afrizal |

**Dosen Pengampu:** Furqon Hensan Muttaqien, S.Kom., M.Kom.

**PROGRAM STUDI D3 SISTEM INFORMASI**  
**FAKULTAS ILMU TERAPAN**  
**UNIVERSITAS TELKOM**  
**Semester Ganjil 2026/2027**

---

## BAB 1 | PENDAHULUAN

### 1.1 Latar Belakang dan Studi Kasus

Kecepatan penanganan kegawatdaruratan medis (*golden period*) sangat menentukan tingkat keselamatan pasien. Di Kota Bandung, kemacetan pada jam sibuk pagi maupun sore menyebabkan jalur dengan jarak fisik terpendek sering kali memiliki waktu tempuh yang jauh lebih lama dibanding jalur alternatif.

Proyek ini disusun sebagai **konsep saran Sistem Informasi Kota Cerdas (*Smart City*) dan media edukasi akademik** — **bukan** sebagai sistem operasional ambulans nyata, melainkan prototipe ide yang menunjukkan bagaimana teori **Kajian 3 Matematika Diskrit (Short-Path)** diterjemahkan dari konsep matematis menjadi aplikasi web interaktif (*"Dari Teori Menjadi Aplikasi"*).

### 1.2 Rumusan Masalah

1. Bagaimana memodelkan jaringan jalan arteri utama dan 5 rumah sakit rujukan Kota Bandung ke dalam graf berbobot G = (V, E, w) dengan pembobotan kemacetan?
2. Bagaimana menerapkan dan memvisualisasikan proses langkah-demi-langkah Algoritma Dijkstra serta Algoritma TKD-Hapus (*Teten Kustendi, 2009*) secara edukatif?
3. Bagaimana hasil evaluasi performa rute pada 36 skenario uji (12 titik kejadian × 3 kondisi kemacetan) di Kota Bandung?

### 1.3 Ruang Lingkup dan Batasan

- **Sifat Sistem:** Konsep ide akademik untuk saran Sistem Informasi Kota Cerdas dan media belajar interaktif Teori Graf (belum terhubung ke operasional ambulans nyata).
- **Wilayah:** Wilayah administratif **Kota Bandung** dengan **17 simpul utama** (5 RS Rujukan Umum Tipe A & B + 12 simpang jalan arteri) dan **29 ruas jalan arteri**.

---

## BAB 2 | LANDASAN TEORI

### 2.1 Graf Berbobot dan Masalah Lintasan Terpendek (Short-Path)
Graf berbobot G = (V, E, w) merepresentasikan persimpangan dan rumah sakit sebagai simpul (V), ruas jalan arteri sebagai sisi (E), serta estimasi waktu tempuh efektif sebagai bobot positif w(e) > 0. Jumlah derajat seluruh simpul memenuhi Lemma Jabat Tangan: total derajat = 2 × |E| = 58.

### 2.2 Algoritma Dijkstra vs. Algoritma TKD-Hapus
- **Algoritma Dijkstra:** Memilih simpul belum dikunjungi dengan jarak kumulatif terkecil secara berulang dan melakukan relaksasi tetangga. Menjamin solusi optimal global pada graf berbobot positif serta langsung menghitung rute ke seluruh 5 RS sekaligus.
- **Algoritma TKD-Hapus (Teten Kustendi, 2009):** Mengurutkan sisi dari bobot paling besar ke kecil dan menghapusnya satu per satu selama simpul asal dan tujuan tetap terhubung (tidak menghapus sisi jembatan).

---

## BAB 3 | METODOLOGI DAN PEMODELAN GRAF KOTA BANDUNG

### 3.1 Dasar Pemilihan 5 Rumah Sakit Rujukan

Pemilihan 5 RS rujukan didasarkan pada 3 kriteria objektif terverifikasi Kemenkes RI, Dinkes Kota Bandung, dan Google Maps: (1) RS Umum Tipe A & B dengan IGD 24 jam, (2) Sebaran merata 5 zona Kota Bandung, dan (3) Keterwakilan Pemerintah & Swasta.

| ID Simpul | Nama Rumah Sakit | Klasifikasi | Zona Kota Bandung | Koordinat (Lat, Lon) |
| :--- | :--- | :--- | :--- | :--- |
| RSHS | RSUP Dr. Hasan Sadikin | Tipe A (Kemenkes RI) | Utara - Barat Laut | -6.8982, 107.5984 |
| RS_BORROMEUS | RS Santo Borromeus | Tipe B (Swasta) | Utara - Timur Laut | -6.8940, 107.6137 |
| RS_SANTOSA | RS Santosa Bandung Central | Tipe A (Swasta) | Tengah - Barat | -6.9159, 107.6005 |
| RS_KIWARI | RSUD Bandung Kiwari | Tipe B (RSUD Pemkot) | Selatan - Barat Daya | -6.9434, 107.5916 |
| RS_ALISLAM | RS Al-Islam Bandung | Tipe B (Swasta) | Timur - Tenggara | -6.9398, 107.6688 |

**Catatan Pengecualian RS Besar Lain pada Model 5-Simpul Inti:** RS Hermina Pasteur berdekatan dengan RSHS (Tipe A) di koridor Jl. Pasteur; Edelweiss & RS Muhammadiyah berstatus Tipe C; RSIA Limijati & Melinda adalah RS Khusus Ibu & Anak; Mayapada Hospital & Hermina Arcamanik sangat layak namun tidak dimasukkan ke 5 inti demi menjaga keringkasan verifikasi manual — arsitektur JSON modular memungkinkan penambahan RS baru kapan saja.

### 3.2 Formula Pembobotan Kemacetan

`w(e) = t_dasar(e) × k_macet(e)`

| Kondisi Lalu Lintas | Nilai k_macet | Keterangan |
| :--- | :---: | :--- |
| Lancar | 1.0 | Kondisi lalu lintas normal |
| Padat / Sedang | 1.6 | Kepadatan menengah |
| Macet Berat | 2.5 | Jam sibuk pagi / sore |
| Jalan Ditutup / Banjir | ∞ | Sisi dinonaktifkan sementara |

---

## BAB 4 | IMPLEMENTASI PROTOTIPE, VISUALISASI PROSES & 36 SKENARIO UJI

### 4.1 Fitur Prototipe Web Interaktif (Python + Streamlit + OpenStreetMap Folium)
1. **Peta Interaktif Kota Bandung (OpenStreetMap):** Menampilkan warna kemacetan tiap ruas jalan, marker 5 RS rujukan, dan sorotan rute tercepat.
2. **Visualisasi Proses Langkah-demi-Langkah Dijkstra (Tab 3):** Dilengkapi slider iterasi (`Langkah 1..17`) yang memvisualisasikan simpul terpilih, simpul *visited*, pohon jalur sementara, dan jarak kumulatif `[d(v)]`.
3. **Visualisasi Proses Langkah-demi-Langkah TKD-Hapus (Tab 4):** Slider penghapusan sisi terberat vs sisi jembatan yang dipertahankan, disertai perbandingan langsung dengan Dijkstra.
4. **Galeri 36 Skenario Uji (Tab 5):** Menyajikan seluruh 36 gambar skenario (12 titik kejadian × 3 kondisi: Lancar, Jam Sibuk Pagi, Jam Sibuk Sore).

### 4.2 Temuan Utama dari 36 Skenario Uji & Validasi Otomatis
- **Temuan Kunci (Simpang Pasteur — Jam Sibuk Sore):** Meskipun RSHS lebih dekat secara jarak fisik (1,6 km), kemacetan berat Jl. Pasteur membuat waktu tempuhnya menjadi 10,0 menit. Algoritma Dijkstra secara otomatis mengalihkan rute ke **RS Santosa Bandung Central** (3,1 km) dengan waktu tempuh hanya **7,5 menit** (lebih cepat 2,5 menit!).
- **Pengujian Otomatis (`pytest`):** Seluruh **5/5 unit test lulus** (integritas graf 17 simpul/29 sisi, kesesuaian manual Dijkstra, rerouting blokir jalan, konektivitas TKD-Hapus, dan penanganan akses tertutup total).

---

## BAB 5 | DOKUMENTASI PENGERJAAN & PEMBAGIAN PERAN TIM

| Anggota Tim | NIM | Fokus Kontribusi |
| :--- | :--- | :--- |
| Mas'ud Ibnu Zarnuji | 607012400051 | Arsitektur sistem, pemodelan graf, implementasi aplikasi web (Streamlit + Folium + Dijkstra/TKD-Hapus + Visualizer), dan demo live. |
| Rifa Nur Alifa | 607012500001 | Analisis studi kasus, verifikasi data 5 RS & 36 skenario kemacetan, penyusunan Bab 1–3 laporan, dan presentasi bagian Masalah & Metodologi. |
| Rio Dimas Afrizal | [NIM Rio Dimas Afrizal] | Verifikasi perhitungan manual iterasi Dijkstra vs TKD-Hapus, penyusunan Bab 4–6 & dokumentasi pengerjaan, serta finalisasi poster & presentasi evaluasi. |

---

## BAB 6 | KESIMPULAN DAN SARAN

Pemodelan jaringan jalan arteri Kota Bandung (17 simpul, 29 sisi) menggunakan Algoritma Dijkstra dengan pembobotan kemacetan berhasil membuktikan secara edukatif potensi Teori Graf sebagai saran Sistem Informasi Kota Cerdas. Pengembangan menuju implementasi nyata di masa depan dapat mengintegrasikan API lalu lintas waktu nyata (*real-time traffic*) serta perluasan simpul RS rujukan melalui berkas JSON modular.

---

## DAFTAR PUSTAKA
1. Tim Dosen Matematika Diskrit D3SI Universitas Telkom. *Modul Kajian 3: Graf, Pewarnaan Graf, dan Short Path*.
2. Dijkstra, E. W. (1959). *A Note on Two Problems in Connexion with Graphs*. Numerische Mathematik, 1, 269–271.
3. Kustendi, T. (2009). *Algoritma TKD-Hapus untuk Pencarian Lintasan Terpendek*.
4. Kementerian Kesehatan RI & Dinas Kesehatan Kota Bandung. *Klasifikasi Rumah Sakit Umum Tipe A dan Tipe B Kota Bandung*.
5. Pusat Riset Komputasi (PRK) BRIN. *Seri KOMPAK #11: Aplikasi Berbasis Web untuk Optimalisasi Menggunakan Konsep Jarak pada Graf*.
