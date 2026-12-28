# [DRAFT KERJA TIM] LAPORAN TUGAS BESAR MATEMATIKA DISKRIT

## MATA KULIAH: MATEMATIKA DISKRIT (KAJIAN 3 — SHORT-PATH)

### OPTIMASI RUTE AMBULANS MENUJU RUMAH SAKIT RUJUKAN TERDEKAT DI KOTA BANDUNG MENGGUNAKAN ALGORITMA DIJKSTRA DENGAN PEMBOBOTAN TINGKAT KEMACETAN
*(Konsep Saran Sistem Informasi Kota Cerdas dan Edukasi)*

**Disusun oleh:**

| No. | NIM | Nama Mahasiswa |
| :-: | :--- | :--- |
| 1 | 607012400051 | Mas'ud Ibnu Zarnuji |
| 2 | 607012500001 | Rifa Nur Alifa |
| 3 | [TUGAS RIO: Isi NIM di sini] | Rio Dimas Afrizal |

**Dosen Pengampu:** Furqon Hensan Muttaqien, S.Kom., M.Kom.

**PROGRAM STUDI D3 SISTEM INFORMASI**  
**FAKULTAS ILMU TERAPAN**  
**UNIVERSITAS TELKOM**  
**Semester Ganjil 2026/2027**

---

## PANDUAN PENGISIAN DRAFT (HAPUS BAGIAN INI SEBELUM DIKUMPULKAN)

- **Mas'ud Ibnu Zarnuji:** Sudah menyiapkan prototipe aplikasi web (`app.py`), dataset 17 simpul & 29 sisi, visualisasi proses Dijkstra & TKD-Hapus, 36 gambar skenario, dan 5/5 unit test.
- **Rifa Nur Alifa:** Fokus mengisi **BAB 1, BAB 2, dan BAB 3** (latar belakang, dasar pemilihan 5 RS, dan analisis tren dari 36 skenario).
- **Rio Dimas Afrizal:** Fokus mengisi **NIM di Cover**, **BAB 4 (Verifikasi Manual Dijkstra & TKD-Hapus + menyisipkan gambar)**, **BAB 5 (Dokumentasi Pengerjaan)**, dan **BAB 6 (Kesimpulan & Saran)**.

---

## BAB 1 | PENDAHULUAN — [BAGIAN RIFA NUR ALIFA]

### 1.1 Latar Belakang dan Studi Kasus
- **[TUGAS RIFA]:** Uraikan masalah kemacetan Kota Bandung saat jam sibuk dan pentingnya *golden period* ambulans. Tekankan bahwa proyek ini adalah **konsep saran Sistem Informasi Kota Cerdas & Edukasi**, bukan sistem operasional nyata.

### 1.2 Rumusan Masalah & Tujuan
- **[TUGAS RIFA]:** Tuliskan 3 poin rumusan masalah (Pemodelan graf, Implementasi Dijkstra & TKD-Hapus, Evaluasi 36 skenario) beserta tujuannya.

### 1.3 Ruang Lingkup dan Batasan
- **[TUGAS RIFA]:** Jelaskan batasan wilayah (khusus Kota Bandung, 17 simpul, 29 ruas arteri) dan status sistem sebagai prototipe ide akademik.

---

## BAB 2 | LANDASAN TEORI — [BAGIAN RIFA NUR ALIFA]

### 2.1 Teori Graf, Graf Berbobot & Lemma Jabat Tangan
- **[TUGAS RIFA]:** Ringkas definisi G = (V, E, w) dari `Cheat_Sheet_Kajian_3.md` dan buktikan bahwa graf kita memenuhi total derajat = 58 = 2 × 29 sisi.

### 2.2 Algoritma Dijkstra & Algoritma TKD-Hapus
- **[TUGAS RIFA]:** Jelaskan langkah kerja Algoritma Dijkstra dan Algoritma TKD-Hapus (*Teten Kustendi, 2009*) sesuai slide Kajian 3.

---

## BAB 3 | METODOLOGI & PEMODELAN GRAF — [BAGIAN RIFA NUR ALIFA]

### 3.1 Dasar Pemilihan 5 Rumah Sakit Rujukan Kota Bandung
- **[TUGAS RIFA]:** Jelaskan 3 kriteria objektif (RS Umum Tipe A & B Kemenkes RI, sebaran 5 zona Kota Bandung, keseimbangan Pemerintah & Swasta) serta alasan kenapa RS lain (Hermina, Edelweiss, Mayapada, RSIA) tidak masuk 5 simpul inti.

| ID Simpul | Nama Rumah Sakit | Klasifikasi | Zona Kota Bandung |
| :--- | :--- | :--- | :--- |
| RSHS | RSUP Dr. Hasan Sadikin | Tipe A (Kemenkes RI) | Utara - Barat Laut |
| RS_BORROMEUS | RS Santo Borromeus | Tipe B (Swasta) | Utara - Timur Laut |
| RS_SANTOSA | RS Santosa Bandung Central | Tipe A (Swasta) | Tengah - Barat |
| RS_KIWARI | RSUD Bandung Kiwari | Tipe B (RSUD Pemkot) | Selatan - Barat Daya |
| RS_ALISLAM | RS Al-Islam Bandung | Tipe B (Swasta) | Timur - Tenggara |

### 3.2 Formula Pembobotan Kemacetan
- **[TUGAS RIFA]:** Jelaskan rumus `w(e) = t_dasar(e) × k_macet(e)` (Lancar = 1.0, Padat = 1.6, Macet = 2.5, Ditutup = ∞) dan sisipkan gambar `fig1_graf_bandung.png`.

---

## BAB 4 | IMPLEMENTASI, VERIFIKASI MANUAL & HASIL 36 SKENARIO — [BAGIAN RIO DIMAS AFRIZAL]

### 4.1 Ringkasan Aplikasi Web & Visualisasi Proses
- **[TUGAS RIO]:** Jalankan `python -m streamlit run app.py`, ambil tangkapan layar tampilan Peta OpenStreetMap, Tab 3 (Slider Proses Dijkstra), dan Tab 4 (Slider Proses TKD-Hapus), lalu jelaskan cara kerjanya.

### 4.2 Verifikasi Perhitungan Manual (Minimal 1 Kasus Uji)
- **[TUGAS RIO]:** Pilih 1 titik kejadian menarik (disarankan **PASTEUR — Jam Sibuk Sore** atau **BUAHBATU — Jam Sibuk Sore**), salin tabel iterasi dari Tab 3 aplikasi, lalu cocokkan dengan hitungan manual langkah demi langkah!

### 4.3 Analisis 36 Skenario Uji & Perbandingan Dijkstra vs. TKD-Hapus
- **[TUGAS RIO]:** Baca file `docs/screenshots_36/Rekap_36_Skenario.md`, pilih 3–4 contoh gambar skenario terbaik (misal `03_PASTEUR_jam_sibuk_sore.png`) untuk disisipkan di sini, dan jelaskan mengapa Dijkstra selalu lebih cepat atau sama dengan TKD-Hapus (`fig3_dijkstra_vs_tkd.png`).

---

## BAB 5 | DOKUMENTASI PENGERJAAN — [BAGIAN RIO DIMAS AFRIZAL]

- **[TUGAS RIO]:** Lengkapi tabel log pengerjaan tim beserta tanggal diskusi kelompok dan bukti screenshot kerja sama tim.

| Tahap | Tanggal | Aktivitas | Penanggung Jawab |
| :--- | :--- | :--- | :--- |
| Tahap 1 | [Isi tanggal] | Brainstorming topik & verifikasi 5 RS Kota Bandung | Seluruh Tim |
| Tahap 2 | [Isi tanggal] | Pemodelan graf & pembangunan aplikasi web Streamlit | Mas'ud Ibnu Zarnuji |
| Tahap 3 | [Isi tanggal] | Analisis 36 skenario & penyusunan Bab 1–3 laporan | Rifa Nur Alifa |
| Tahap 4 | [Isi tanggal] | Verifikasi manual Dijkstra/TKD-Hapus & Bab 4–6 laporan | Rio Dimas Afrizal |

---

## BAB 6 | KESIMPULAN, SARAN & DAFTAR PUSTAKA — [BAGIAN RIO DIMAS AFRIZAL]

- **[TUGAS RIO]:** Tulis 3 poin kesimpulan utama dan 2 saran pengembangan Kota Cerdas di masa depan (misal integrasi Google Maps Routes API real-time dan penambahan RS via JSON modular).
