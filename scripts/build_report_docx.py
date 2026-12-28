"""
Membangun Laporan Tugas Besar Matematika Diskrit (.docx)
dengan mempertahankan Cover Page persis dari Template_Laporan_Tubes.docx
dan menyesuaikan seluruh Bab & Sub-bab dengan proyek Short-Path Ambulans Kota Bandung.
"""

from pathlib import Path
import sys

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parent.parent
TUBES_DIR = ROOT.parent
sys.path.insert(0, str(ROOT))

from src.algorithms import load_graph, rank_hospitals, tkd_hapus_shortest_path

TEMPLATE_PATH = TUBES_DIR / "Template_Laporan_Tubes.docx"
OUTPUT_PATH = TUBES_DIR / "Laporan_Tubes_Matematika_Diskrit_ShortPath.docx"
DATA_PATH = ROOT / "data" / "bandung_graph.json"
FIG_DIR = ROOT / "docs" / "figures"

NAVY_HEX = "1B365D"
LIGHT_ROW_HEX = "F1F5F9"


def set_cell_shading(cell, fill_hex: str) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill_hex)
    tcPr.append(shd)


def set_table_borders(table) -> None:
    tblPr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for b_name in ("top", "left", "bottom", "right", "insideH", "insideV"):
        b = OxmlElement(f"w:{b_name}")
        b.set(qn("w:val"), "single")
        b.set(qn("w:sz"), "4")
        b.set(qn("w:space"), "0")
        b.set(qn("w:color"), "CBD5E1")
        borders.append(b)
    tblPr.append(borders)


def add_styled_table(doc: Document, headers: list[str], rows: list[list[str]]) -> None:
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(table)

    for c_idx, h_text in enumerate(headers):
        cell = table.rows[0].cells[c_idx]
        set_cell_shading(cell, NAVY_HEX)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(h_text)
        run.bold = True
        run.font.size = Pt(9.5)
        run.font.color.rgb = RGBColor(255, 255, 255)

    for r_idx, r_data in enumerate(rows):
        for c_idx, val in enumerate(r_data):
            cell = table.rows[r_idx + 1].cells[c_idx]
            if r_idx % 2 == 1:
                set_cell_shading(cell, LIGHT_ROW_HEX)
            p = cell.paragraphs[0]
            run = p.add_run(str(val))
            run.font.size = Pt(9)
    doc.add_paragraph("")


def add_chapter_heading(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(6)
    run = p.add_run(text)
    run.bold = True
    run.font.size = Pt(14)
    run.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D)


def add_sub_heading(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run(text)
    run.bold = True
    run.font.size = Pt(11.5)
    run.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)


def add_body(doc: Document, text: str) -> None:
    p = doc.add_paragraph(text)
    p.paragraph_format.space_after = Pt(5)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    for run in p.runs:
        run.font.size = Pt(10.5)


def add_bullet(doc: Document, bold_prefix: str, text: str) -> None:
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(3)
    r1 = p.add_run(bold_prefix)
    r1.bold = True
    r1.font.size = Pt(10)
    r2 = p.add_run(text)
    r2.font.size = Pt(10)


def main() -> None:
    graph = load_graph(DATA_PATH)
    doc = Document(str(TEMPLATE_PATH))

    # 1. Pertahankan Cover Page persis dari template, perbarui teks cover, tabel anggota & header
    for p in doc.paragraphs:
        if "TEMPLATE LAPORAN PROYEK KELOMPOK" in p.text:
            p.text = "LAPORAN TUGAS BESAR (TUGAS APLIKATIF)"
        elif "LAPORAN TUGAS PROYEK" in p.text:
            p.text = "MATA KULIAH"
        elif "BASIS DATA II" in p.text:
            p.text = "MATEMATIKA DISKRIT (KAJIAN 3 — SHORT-PATH)"
        elif "[JUDUL / NAMA APLIKASI]" in p.text:
            p.text = (
                "OPTIMASI RUTE AMBULANS MENUJU RUMAH SAKIT RUJUKAN TERDEKAT\n"
                "DI KOTA BANDUNG MENGGUNAKAN ALGORITMA DIJKSTRA\n"
                "DENGAN PEMBOBOTAN TINGKAT KEMACETAN\n"
                "(Konsep Saran Sistem Informasi Kota Cerdas & Edukasi)"
            )
        elif "Dosen Pengampu:" in p.text:
            p.text = "Dosen Pengampu: Furqon Hensan Muttaqien, S.Kom., M.Kom."
        elif "[Semester dan Tahun Akademik]" in p.text:
            p.text = "Semester Ganjil 2026/2027"

    # Isi tabel anggota pada halaman cover template
    members = [
        ("1", "607012400051", "Mas'ud Ibnu Zarnuji"),
        ("2", "607012500001", "Rifa Nur Alifa"),
        ("3", "[NIM Rio Dimas Afrizal]", "Rio Dimas Afrizal"),
    ]
    if doc.tables:
        cover_tbl = doc.tables[0]
        for idx, (no, nim, nama) in enumerate(members, start=1):
            if idx < len(cover_tbl.rows):
                cover_tbl.rows[idx].cells[0].text = no
                cover_tbl.rows[idx].cells[1].text = nim
                cover_tbl.rows[idx].cells[2].text = nama

    # Perbarui header setiap section agar tidak bertuliskan BASIS DATA II
    for section in doc.sections:
        for hdr in (section.header, section.first_page_header):
            for p in hdr.paragraphs:
                if "BASIS DATA II" in p.text:
                    p.text = p.text.replace("BASIS DATA II", "MATEMATIKA DISKRIT")

    # 2. Hapus seluruh elemen body setelah halaman cover (dimulai dari "PETUNJUK PENGISIAN")
    body = doc.element.body
    delete_mode = False
    to_remove = []
    for child in list(body):
        if child.tag.endswith("sectPr"):
            continue
        text_content = "".join(child.itertext()).strip()
        if "PETUNJUK PENGISIAN" in text_content:
            delete_mode = True
        if delete_mode:
            to_remove.append(child)

    for el in to_remove:
        body.remove(el)

    # Template sudah memiliki page break setelah halaman cover, jadi langsung mulai BAB 1

    # =========================================================================
    # BAB 1 | PENDAHULUAN
    # =========================================================================
    add_chapter_heading(doc, "BAB 1 | PENDAHULUAN")

    add_sub_heading(doc, "1.1 Latar Belakang dan Studi Kasus")
    add_body(
        doc,
        "Kecepatan penanganan kegawatdaruratan medis (golden period) sangat menentukan tingkat keselamatan pasien. "
        "Di Kota Bandung sebagai ibu kota Provinsi Jawa Barat dengan tingkat kepadatan lalu lintas tinggi pada jam sibuk, "
        "pengemudi ambulans sering menghadapi dilema antara memilih rumah sakit rujukan dengan jarak fisik terdekat "
        "atau memilih jalur alternatif yang waktu tempuhnya lebih singkat karena terhindar dari kemacetan berat maupun "
        "hambatan jalan (banjir/penutupan ruas).",
    )
    add_body(
        doc,
        "Permasalahan pencarian rute ambulans tercepat ini dapat dimodelkan secara matematis menggunakan Teori Graf "
        "berbobot (Weighted Graph) pada materi Kajian 3 Matematika Diskrit, khususnya topik Lintasan Terpendek (Short-Path). "
        "Mengikuti paradigma 'Dari Teori Menjadi Aplikasi' sebagaimana dicontohkan oleh Pusat Riset Komputasi (PRK) BRIN, "
        "tim mengembangkan prototipe aplikasi web interaktif berbasis peta Kota Bandung yang mengimplementasikan Algoritma "
        "Dijkstra dengan pembobotan kemacetan dinamis serta membandingkannya dengan Algoritma TKD-Hapus (Teten Kustendi, 2009).",
    )

    add_sub_heading(doc, "1.2 Rumusan Masalah")
    add_bullet(doc, "Pemodelan Graf: ", "Bagaimana memodelkan jaringan jalan arteri utama dan 5 rumah sakit rujukan di Kota Bandung ke dalam graf berbobot G = (V, E, w) yang mempertimbangkan faktor kemacetan?")
    add_bullet(doc, "Penerapan Algoritma: ", "Bagaimana menerapkan Algoritma Dijkstra secara eksplisit untuk menentukan RS rujukan tercepat dari berbagai titik kejadian di Kota Bandung?")
    add_bullet(doc, "Perbandingan & Visualisasi: ", "Bagaimana perbandingan kinerja Algoritma Dijkstra terhadap Algoritma TKD-Hapus, serta bagaimana menyajikannya dalam aplikasi web peta interaktif?")

    add_sub_heading(doc, "1.3 Tujuan Proyek")
    add_bullet(doc, "Model Matematis Valid: ", "Menyusun model graf jaringan jalan Kota Bandung berbasis koordinat geografis riil dan klasifikasi RS rujukan resmi Kemenkes RI.")
    add_bullet(doc, "Implementasi Transparan: ", "Mengimplementasikan Algoritma Dijkstra dan TKD-Hapus dari nol (from scratch) lengkap dengan tabel iterasi untuk verifikasi manual.")
    add_bullet(doc, "Aplikasi Interaktif: ", "Membangun aplikasi web berbasis Python + Streamlit + Folium untuk simulasi rute ambulans pada kondisi lancar, jam sibuk, maupun penutupan jalan.")

    add_sub_heading(doc, "1.4 Ruang Lingkup dan Batasan")
    add_body(
        doc,
        "Ruang lingkup studi kasus dibatasi secara tegas pada wilayah administratif Kota Bandung dengan 17 simpul utama "
        "(5 Rumah Sakit Rujukan Umum Tipe A & Tipe B serta 12 simpang jalan arteri utama) dan 29 ruas jalan arteri. "
        "Pembatasan ini dilakukan agar model graf tetap dapat diverifikasi secara manual pada laporan sekaligus cukup "
        "representatif untuk simulasi peta interaktif. Data waktu tempuh dasar diestimasi dari kondisi lalu lintas normal "
        "dan dikalikan faktor kemacetan k_macet pada skenario jam sibuk.",
    )

    # =========================================================================
    # BAB 2 | LANDASAN TEORI
    # =========================================================================
    doc.add_page_break()
    add_chapter_heading(doc, "BAB 2 | LANDASAN TEORI")

    add_sub_heading(doc, "2.1 Teori Graf dan Graf Berbobot")
    add_body(
        doc,
        "Secara formal, graf didefinisikan sebagai pasangan himpunan G = (V, E), di mana V adalah himpunan tidak kosong "
        "dari simpul (vertices) dan E adalah himpunan sisi (edges) yang menghubungkan sepasang simpul. Pada graf berbobot "
        "(weighted graph), setiap sisi e = (u, v) memiliki bobot numerik w(e) > 0 yang merepresentasikan biaya, jarak, "
        "atau waktu tempuh. Berdasarkan Lemma Jabat Tangan, jumlah derajat seluruh simpul memenuhi Σ d(v) = 2|E|.",
    )

    add_sub_heading(doc, "2.2 Lintasan Terpendek (Short-Path) dan Algoritma Dijkstra")
    add_body(
        doc,
        "Masalah lintasan terpendek (Single-Source Shortest Path) bertujuan menemukan lintasan dengan jumlah bobot sisi "
        "minimum dari simpul asal s ke simpul tujuan t. Algoritma Dijkstra bekerja secara greedy dengan menginisialisasi "
        "jarak simpul asal bernilai 0 dan simpul lainnya ∞, lalu berulang kali memilih simpul belum dikunjungi dengan "
        "bobot kumulatif terkecil dan melakukan relaksasi terhadap seluruh simpul tetangganya. Karena bobot waktu tempuh "
        "selalu bernilai positif (w(e) > 0), Algoritma Dijkstra menjamin solusi optimal secara global.",
    )

    add_sub_heading(doc, "2.3 Algoritma TKD-Hapus (Teten Kustendi, 2009)")
    add_body(
        doc,
        "Sesuai materi Kajian 3 Matematika Diskrit, Algoritma TKD-Hapus menentukan lintasan dengan cara mengurutkan seluruh "
        "sisi dari bobot paling besar ke paling kecil, kemudian menghapus sisi berbobot tertinggi satu per satu dengan syarat "
        "penghapusan tersebut tidak memutus keterhubungan antara simpul asal dan simpul tujuan (sisi jembatan tidak boleh dihapus). "
        "Proses berhenti saat tidak ada lagi sisi yang dapat dihapus tanpa memutus jalur ke tujuan.",
    )

    # =========================================================================
    # BAB 3 | METODOLOGI & PEMODELAN GRAF KOTA BANDUNG
    # =========================================================================
    doc.add_page_break()
    add_chapter_heading(doc, "BAB 3 | METODOLOGI & PEMODELAN GRAF KOTA BANDUNG")

    add_sub_heading(doc, "3.1 Dasar Pemilihan 5 Rumah Sakit Rujukan di Kota Bandung")
    add_body(
        doc,
        "Penentuan 5 rumah sakit rujukan pada model graf tidak dilakukan secara acak, melainkan berdasarkan 3 kriteria objektif "
        "yang terverifikasi melalui data Kementerian Kesehatan RI (Kemenkes RI), Dinas Kesehatan Kota Bandung, dan Google Maps:",
    )
    add_bullet(doc, "1. Klasifikasi Resmi Kemenkes RI (RS Umum Tipe A & Tipe B): ", "Hanya memilih Rumah Sakit Umum (bukan RS Khusus Mata/Paru/Ibu-Anak) kelas Tipe A (rujukan tertinggi) dan Tipe B (rujukan regional) yang memiliki layanan IGD 24 jam lengkap.")
    add_bullet(doc, "2. Sebaran Geografis 5 Zona Wilayah Kota Bandung: ", "Mewakili 5 zona utama (Utara–Barat Laut, Utara–Timur Laut, Tengah–Barat, Selatan–Barat Daya, dan Timur–Tenggara) agar tidak terjadi penumpukan simpul pada satu kecamatan.")
    add_bullet(doc, "3. Keterwakilan Kepemilikan: ", "Mencakup RS Rujukan Pusat Kemenkes (RSHS), RSUD Pemkot Bandung (RSUD Bandung Kiwari), serta RS Rujukan Swasta Utama (Santosa Central, Santo Borromeus, Al-Islam).")

    add_body(
        doc,
        "Alasan pengecualian beberapa RS besar lain (seperti RS Hermina Pasteur, RS Hermina Arcamanik, Edelweiss Hospital, "
        "Mayapada Hospital Bandung, dan RS Muhammadiyah) dari 5 simpul inti adalah untuk menjaga graf tetap ringkas dan "
        "menghindari redundansi klaster geografis: (a) RS Hermina Pasteur berada sangat berdekatan dengan RSHS di koridor "
        "Jl. Pasteur sehingga diwakili RSHS yang bertipe A; (b) RS Muhammadiyah dan Edelweiss Hospital berada pada klasifikasi "
        "Tipe C; (c) RS Hermina Arcamanik dan Mayapada Hospital Bandung berada di koridor Timur/Selatan yang dalam model "
        "5-node inti telah diwakili RS Al-Islam (Tipe B) dan RSUD Bandung Kiwari (Tipe B). Namun demikian, arsitektur data "
        "sistem bersifat modular (JSON) sehingga RS tambahan tersebut dapat langsung ditambahkan tanpa mengubah kode program.",
    )

    hosp_rows = [
        [n["id"], n["name"], n["kelas"], n["zona"], f"{n['lat']:.4f}, {n['lon']:.4f}"]
        for n in graph["nodes"]
        if n["type"] == "hospital"
    ]
    add_styled_table(
        doc,
        ["ID Simpul", "Nama Rumah Sakit", "Klasifikasi", "Zona Kota Bandung", "Koordinat (Lat, Lon)"],
        hosp_rows,
    )

    add_sub_heading(doc, "3.2 Pemodelan Graf dan Formula Pembobotan Kemacetan")
    add_body(
        doc,
        "Model graf jaringan jalan Kota Bandung terdiri dari |V| = 17 simpul (5 RS rujukan + 12 simpang arteri utama) "
        "dan |E| = 29 sisi tak-berarah berbobot (jumlah derajat Σ d(v) = 58 = 2|E|, seluruh simpul berderajat ≥ 2 "
        "sehingga tidak ada simpul terpencil). Bobot efektif setiap sisi dihitung dengan persamaan:",
    )
    p_eq = doc.add_paragraph("w(e) = t_dasar(e) × k_macet(e)")
    p_eq.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_eq.runs[0].bold = True
    add_body(
        doc,
        "dengan k_macet = 1.0 (Lancar), k_macet = 1.6 (Padat/Sedang), k_macet = 2.5 (Macet Berat/Jam Sibuk), "
        "dan k_macet = ∞ apabila ruas jalan ditutup akibat banjir atau hambatan darurat.",
    )

    if (FIG_DIR / "fig1_graf_bandung.png").exists():
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.add_run().add_picture(str(FIG_DIR / "fig1_graf_bandung.png"), width=Inches(6.0))
        p_cap = doc.add_paragraph("Gambar 3.1 Model Graf Jaringan Jalan Arteri Kota Bandung (17 Simpul, 29 Sisi).")
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.runs[0].italic = True
        p_cap.runs[0].font.size = Pt(9)

    # =========================================================================
    # BAB 4 | IMPLEMENTASI & PENGUJIAN SISTEM
    # =========================================================================
    doc.add_page_break()
    add_chapter_heading(doc, "BAB 4 | IMPLEMENTASI & PENGUJIAN SISTEM")

    add_sub_heading(doc, "4.1 Arsitektur Aplikasi Web Interaktif")
    add_body(
        doc,
        "Aplikasi dibangun menggunakan Python 3 dengan framework Streamlit untuk antarmuka web interaktif dan Folium "
        "(Leaflet.js) untuk pemetaan geografis Kota Bandung. Algoritma Dijkstra dan TKD-Hapus diimplementasikan secara "
        "mandiri pada modul src/algorithms.py sehingga setiap langkah iterasi dapat ditampilkan secara transparan kepada pengguna.",
    )

    add_sub_heading(doc, "4.2 Hasil Simulasi Skenario Lancar vs. Jam Sibuk Sore (Asal: BUAHBATU)")
    res_norm = rank_hospitals(graph, "BUAHBATU")
    res_sore = rank_hospitals(graph, "BUAHBATU", graph["traffic_presets"]["jam_sibuk_sore"]["multipliers"])
    norm_map = {r["hospital_id"]: r for r in res_norm["rankings"]}
    sim_rows = []
    for r in res_sore["rankings"]:
        nm = norm_map[r["hospital_id"]]
        sim_rows.append(
            [
                str(r["rank"]),
                r["hospital_name"],
                f"{nm['total_time_min']:.1f} mnt",
                f"{r['total_time_min']:.1f} mnt",
                f"{r['total_distance_km']:.1f} km",
                " → ".join(r["path"]),
            ]
        )
    add_styled_table(
        doc,
        ["Rank", "RS Rujukan", "Lancar", "Jam Sibuk Sore", "Jarak", "Rute Optimal (Sore)"],
        sim_rows,
    )

    if (FIG_DIR / "fig2_skenario_buahbatu.png").exists():
        p_img2 = doc.add_paragraph()
        p_img2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img2.add_run().add_picture(str(FIG_DIR / "fig2_skenario_buahbatu.png"), width=Inches(6.2))
        p_cap2 = doc.add_paragraph("Gambar 4.1 Perbandingan Rute Optimal dari Simpang Buahbatu pada Kondisi Lancar vs. Jam Sibuk Sore.")
        p_cap2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap2.runs[0].italic = True
        p_cap2.runs[0].font.size = Pt(9)

    add_sub_heading(doc, "4.3 Verifikasi Tabel Iterasi Dijkstra (Sampel 6 Langkah Awal dari BUAHBATU — Lancar)")
    iter_rows = [
        [
            str(it["langkah"]),
            it["simpul_terpilih"],
            f"{it['bobot_kumulatif_mnt']:.1f}",
            it["relaksasi_tetangga"],
        ]
        for it in res_norm["dijkstra"]["iterations"][:6]
    ]
    add_styled_table(
        doc,
        ["Langkah", "Simpul Terpilih", "Bobot Kumulatif (mnt)", "Relaksasi Simpul Tetangga"],
        iter_rows,
    )

    add_sub_heading(doc, "4.4 Perbandingan Algoritma Dijkstra vs. TKD-Hapus")
    add_body(
        doc,
        "Pengujian perbandingan dilakukan pada 5 pasangan titik asal–tujuan dengan variasi tingkat kemacetan. "
        "Hasil menunjukkan bahwa Algoritma Dijkstra selalu menghasilkan waktu tempuh lebih kecil atau sama dengan "
        "TKD-Hapus, membuktikan bahwa Dijkstra menjamin optimalitas global pada graf berbobot positif, sementara "
        "TKD-Hapus cocok sebagai pendekatan intuitif namun dapat memilih rute suboptimal ketika penghapusan sisi terberat "
        "secara lokal meninggalkan jalur panjang dengan banyak sisi kecil.",
    )
    if (FIG_DIR / "fig3_dijkstra_vs_tkd.png").exists():
        p_img3 = doc.add_paragraph()
        p_img3.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img3.add_run().add_picture(str(FIG_DIR / "fig3_dijkstra_vs_tkd.png"), width=Inches(5.8))
        p_cap3 = doc.add_paragraph("Gambar 4.2 Perbandingan Total Waktu Tempuh: Algoritma Dijkstra vs. TKD-Hapus.")
        p_cap3.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap3.runs[0].italic = True
        p_cap3.runs[0].font.size = Pt(9)

    # =========================================================================
    # BAB 5 | DOKUMENTASI PENGERJAAN
    # =========================================================================
    doc.add_page_break()
    add_chapter_heading(doc, "BAB 5 | DOKUMENTASI PENGERJAAN PROYEK")
    doc_rows = [
        ["Tahap 1", "Eksplorasi Topik & Analisis Referensi", "Menelaah 4 opsi Kajian 3 dan 4 referensi PRK BRIN (KOMPAK), lalu menyepakati topik Short-Path Ambulans Kota Bandung."],
        ["Tahap 2", "Verifikasi Data RS & Koordinat Peta", "Memverifikasi klasifikasi Kemenkes RI (Tipe A & B) dan koordinat Google Maps untuk 5 RS rujukan serta 12 simpang utama Kota Bandung."],
        ["Tahap 3", "Pemodelan Graf & Implementasi Algoritma", "Menyusun bandung_graph.json (17 simpul, 29 sisi) dan menulis algoritma Dijkstra & TKD-Hapus from scratch pada src/algorithms.py."],
        ["Tahap 4", "Pengembangan Aplikasi Web & Unit Testing", "Membangun aplikasi interaktif Streamlit + Folium (app.py) dan memverifikasi kebenaran algoritma melalui 5 unit test pytest."],
        ["Tahap 5", "Penyusunan Laporan, Slide & Poster", "Menyusun laporan resmi berbasis template, deck presentasi, dan poster infografis bergaya riset."],
    ]
    add_styled_table(doc, ["Tahap", "Aktivitas Utama", "Hasil / Luaran"], doc_rows)

    # =========================================================================
    # BAB 6 | KESIMPULAN DAN SARAN
    # =========================================================================
    add_chapter_heading(doc, "BAB 6 | KESIMPULAN DAN SARAN")
    add_body(
        doc,
        "Model graf jaringan jalan arteri Kota Bandung (17 simpul, 29 sisi) yang dikombinasikan dengan Algoritma Dijkstra "
        "dan pembobotan kemacetan dinamis berhasil menentukan rumah sakit rujukan tercepat secara akurat serta beradaptasi "
        "secara otomatis terhadap skenario kemacetan jam sibuk maupun penutupan ruas jalan. Perbandingan dengan Algoritma "
        "TKD-Hapus mengonfirmasi keunggulan jaminan optimalitas global Dijkstra. Untuk pengembangan selanjutnya, sistem "
        "dapat diintegrasikan dengan API lalu lintas waktu nyata (Google Maps Routes API) serta penambahan simpul RS rujukan "
        "lain seperti Mayapada Hospital dan RSUD Ujungberung melalui pembaruan berkas JSON.",
    )

    add_sub_heading(doc, "DAFTAR PUSTAKA")
    add_bullet(doc, "[1] ", "Tim Dosen Matematika Diskrit D3SI Telkom University. Modul Kajian 3: Graf, Pewarnaan Graf dan Short Path.")
    add_bullet(doc, "[2] ", "Dijkstra, E. W. (1959). A Note on Two Problems in Connexion with Graphs. Numerische Mathematik, 1, 269–271.")
    add_bullet(doc, "[3] ", "Kustendi, T. (2009). Algoritma TKD-Hapus untuk Pencarian Lintasan Terpendek.")
    add_bullet(doc, "[4] ", "Kementerian Kesehatan RI & Dinas Kesehatan Kota Bandung. Data Klasifikasi Rumah Sakit Umum Tipe A dan Tipe B Kota Bandung.")
    add_bullet(doc, "[5] ", "Pusat Riset Komputasi (PRK) BRIN. Seri KOMPAK #11: Aplikasi Berbasis Web untuk Optimalisasi Menggunakan Konsep Jarak pada Graf.")

    doc.save(str(OUTPUT_PATH))
    print("Report DOCX generated:", OUTPUT_PATH)


if __name__ == "__main__":
    main()
