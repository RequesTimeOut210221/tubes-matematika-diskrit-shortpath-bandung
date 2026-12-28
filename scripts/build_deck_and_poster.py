"""
Membangun Slide Presentasi (.pptx) dan Poster Social Media bergaya KOMPAK BRIN (.png).
"""

from pathlib import Path
import sys

import matplotlib.pyplot as plt
import matplotlib.patches as patches
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
TUBES_DIR = ROOT.parent
FIG_DIR = ROOT / "docs" / "figures"
sys.path.insert(0, str(ROOT))

from src.algorithms import load_graph, rank_hospitals

NAVY = RGBColor(0x1B, 0x36, 0x5D)
RED = RGBColor(0xB9, 0x1C, 0x1C)
SLATE = RGBColor(0x33, 0x41, 0x55)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT_BG = RGBColor(0xF8, 0xFA, 0xFC)


def add_header_bar(slide, title_text: str, subtitle_text: str = "") -> None:
    bar = slide.shapes.add_shape(1, Inches(0), Inches(0), Inches(13.333), Inches(1.15))
    bar.fill.solid()
    bar.fill.fore_color.rgb = NAVY
    bar.line.fill.background()

    accent = slide.shapes.add_shape(1, Inches(0), Inches(1.15), Inches(13.333), Inches(0.08))
    accent.fill.solid()
    accent.fill.fore_color.rgb = RED
    accent.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.6), Inches(0.18), Inches(12.1), Inches(0.9))
    tf = tb.text_frame
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = title_text
    r.font.size = Pt(24)
    r.font.bold = True
    r.font.color.rgb = WHITE

    if subtitle_text:
        p2 = tf.add_paragraph()
        r2 = p2.add_run()
        r2.text = subtitle_text
        r2.font.size = Pt(12)
        r2.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)


def add_bullets_box(slide, left, top, width, height, items: list[tuple[str, str]], font_size=15):
    tb = slide.shapes.add_textbox(left, top, width, height)
    tf = tb.text_frame
    tf.word_wrap = True
    for i, (head, body) in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(10)
        r1 = p.add_run()
        r1.text = f"▪ {head}"
        r1.font.bold = True
        r1.font.size = Pt(font_size)
        r1.font.color.rgb = NAVY
        r2 = p.add_run()
        r2.text = body
        r2.font.size = Pt(font_size)
        r2.font.color.rgb = SLATE


def build_pptx() -> Path:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # Slide 1: Cover (Light Theme)
    s1 = prs.slides.add_slide(blank)
    bg = s1.shapes.add_shape(1, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    bg.fill.solid()
    bg.fill.fore_color.rgb = LIGHT_BG
    bg.line.fill.background()

    top_bar = s1.shapes.add_shape(1, Inches(0), Inches(0), Inches(13.333), Inches(0.28))
    top_bar.fill.solid()
    top_bar.fill.fore_color.rgb = NAVY
    top_bar.line.fill.background()

    stripe = s1.shapes.add_shape(1, Inches(0), Inches(7.15), Inches(13.333), Inches(0.35))
    stripe.fill.solid()
    stripe.fill.fore_color.rgb = RED
    stripe.line.fill.background()

    tb = s1.shapes.add_textbox(Inches(0.9), Inches(1.1), Inches(11.5), Inches(5.3))
    tf = tb.text_frame
    tf.word_wrap = True
    p0 = tf.paragraphs[0]
    r0 = p0.add_run()
    r0.text = "KONSEP SARAN SISTEM INFORMASI KOTA CERDAS & EDUKASI • KAJIAN 3 (SHORT-PATH)"
    r0.font.size = Pt(14)
    r0.font.bold = True
    r0.font.color.rgb = RED

    p1 = tf.add_paragraph()
    p1.space_before = Pt(14)
    r1 = p1.add_run()
    r1.text = "Optimasi Rute Ambulans Menuju 5 Rumah Sakit Rujukan Terdekat di Kota Bandung"
    r1.font.size = Pt(34)
    r1.font.bold = True
    r1.font.color.rgb = NAVY

    p2 = tf.add_paragraph()
    p2.space_before = Pt(12)
    r2 = p2.add_run()
    r2.text = "Menggunakan Algoritma Dijkstra & TKD-Hapus dengan Pembobotan Tingkat Kemacetan"
    r2.font.size = Pt(19)
    r2.font.color.rgb = SLATE

    p3 = tf.add_paragraph()
    p3.space_before = Pt(30)
    r3 = p3.add_run()
    r3.text = (
        "Tim: Mas'ud Ibnu Zarnuji (607012400051) • Rifa Nur Alifa (607012500001) • Rio Dimas Afrizal\n"
        "Dosen Pengampu: Furqon Hensan Muttaqien, S.Kom., M.Kom.\n"
        "Program Studi D3 Sistem Informasi • Fakultas Ilmu Terapan • Universitas Telkom"
    )
    r3.font.size = Pt(14)
    r3.font.color.rgb = SLATE

    # Slide 2: Masalah Nyata
    s2 = prs.slides.add_slide(blank)
    add_header_bar(s2, "1. Latar Belakang & Masalah Nyata", "Mengapa jarak fisik terdekat belum tentu rute tercepat?")
    add_bullets_box(
        s2,
        Inches(0.8),
        Inches(1.6),
        Inches(11.7),
        Inches(5.2),
        [
            ("Golden Period Kegawatdaruratan: ", "Setiap menit keterlambatan ambulans berdampak langsung pada keselamatan pasien."),
            ("Kemacetan Dinamis Kota Bandung: ", "Koridor utama seperti Pasteur, Buahbatu, Kopo, dan Soekarno-Hatta mengalami lonjakan waktu tempuh 1.6x–2.5x pada jam sibuk."),
            ("Pendekatan Matematika Diskrit: ", "Memodelkan jaringan jalan arteri Kota Bandung sebagai Graf Berbobot G = (V, E, w) untuk mencari lintasan waktu tempuh minimum."),
            ("Dari Teori Menjadi Aplikasi: ", "Mengikuti alur PRK BRIN (KOMPAK #11) — mengubah teori Short-Path menjadi aplikasi web peta interaktif berbasis Streamlit & Folium."),
        ],
        font_size=18,
    )

    # Slide 3: Dasar Pemilihan 5 RS Rujukan
    s3 = prs.slides.add_slide(blank)
    add_header_bar(s3, "2. Dasar Pemilihan 5 RS Rujukan Kota Bandung", "Terverifikasi Klasifikasi Kemenkes RI & Google Maps")
    add_bullets_box(
        s3,
        Inches(0.8),
        Inches(1.55),
        Inches(11.7),
        Inches(5.4),
        [
            ("Kriteria 1 — Klasifikasi Resmi Kemenkes RI: ", "Hanya RS Umum Tipe A & Tipe B dengan IGD 24 jam (bukan RS Khusus/Tipe C)."),
            ("Kriteria 2 — Sebaran 5 Zona Kota Bandung: ", "Mewakili Utara-Barat Laut (RSHS — Tipe A), Utara-Timur Laut (RS Santo Borromeus — Tipe B), Tengah-Barat (RS Santosa Central — Tipe A), Selatan-Barat Daya (RSUD Bandung Kiwari — Tipe B), dan Timur-Tenggara (RS Al-Islam — Tipe B)."),
            ("Kriteria 3 — Keterwakilan Kepemilikan: ", "Mencakup RS Pusat Kemenkes, RSUD Pemkot Bandung, dan RS Swasta utama."),
            ("Mengapa RS lain (Hermina/Mayapada/Edelweiss) tidak masuk 5 inti? ", "Menghindari redundansi klaster geografis (Hermina Pasteur berdekatan dengan RSHS Tipe A; Edelweiss Tipe C), namun arsitektur JSON modular siap menambah RS baru kapan saja."),
        ],
        font_size=16,
    )

    # Slide 4: Model Graf Kota Bandung
    s4 = prs.slides.add_slide(blank)
    add_header_bar(s4, "3. Pemodelan Graf Berbobot G = (V, E, w)", "17 Simpul Utama • 29 Ruas Jalan Arteri • Formula Bobot Kemacetan")
    if (FIG_DIR / "fig1_graf_bandung.png").exists():
        s4.shapes.add_picture(str(FIG_DIR / "fig1_graf_bandung.png"), Inches(0.5), Inches(1.4), width=Inches(7.7))
    add_bullets_box(
        s4,
        Inches(8.4),
        Inches(1.65),
        Inches(4.5),
        Inches(5.0),
        [
            ("Simpul (|V| = 17): ", "5 RS Rujukan + 12 Simpang Arteri Utama."),
            ("Sisi (|E| = 29): ", "Ruas jalan arteri utama, Σ d(v) = 58 = 2|E|."),
            ("Formula Bobot: ", "w(e) = t_dasar(e) × k_macet(e)."),
            ("Level Kemacetan: ", "Lancar (1.0), Padat (1.6), Macet Berat (2.5), Ditutup (∞)."),
        ],
        font_size=15,
    )

    # Slide 5: Algoritma Dijkstra & TKD-Hapus
    s5 = prs.slides.add_slide(blank)
    add_header_bar(s5, "4. Algoritma yang Diimplementasikan (From Scratch)", "Sesuai Materi Kajian 3: Pewarnaan Graf & Short-Path")
    add_bullets_box(
        s5,
        Inches(0.8),
        Inches(1.6),
        Inches(5.7),
        Inches(5.2),
        [
            ("Algoritma Dijkstra (Utama): ", "Menghitung waktu tempuh minimum dari titik kejadian ke seluruh 5 RS rujukan sekaligus."),
            ("Jaminan Optimal Global: ", "Selalu menghasilkan lintasan tercepat karena seluruh bobot sisi bernilai positif (w > 0)."),
            ("Transparansi Matematis: ", "Mencatat tabel iterasi langkah demi langkah untuk verifikasi manual."),
        ],
        font_size=16,
    )
    add_bullets_box(
        s5,
        Inches(6.8),
        Inches(1.6),
        Inches(5.7),
        Inches(5.2),
        [
            ("Algoritma TKD-Hapus (Pembanding): ", "Mengurutkan sisi dari bobot paling besar ke kecil."),
            ("Aturan Jembatan: ", "Menghapus sisi terberat satu per satu selama titik asal & RS tujuan tetap terhubung."),
            ("Insight Perbandingan: ", "Membuktikan keunggulan Dijkstra dibanding pendekatan hapus sisi greedy."),
        ],
        font_size=16,
    )

    # Slide 6: Simulasi Lancar vs Jam Sibuk
    s6 = prs.slides.add_slide(blank)
    add_header_bar(s6, "5. Hasil Simulasi: Lancar vs. Jam Sibuk Sore", "Studi Kasus Titik Kejadian: Simpang Buahbatu (BUAHBATU)")
    if (FIG_DIR / "fig2_skenario_buahbatu.png").exists():
        s6.shapes.add_picture(str(FIG_DIR / "fig2_skenario_buahbatu.png"), Inches(0.6), Inches(1.45), width=Inches(12.1))

    # Slide 7: Perbandingan Dijkstra vs TKD-Hapus
    s7 = prs.slides.add_slide(blank)
    add_header_bar(s7, "6. Evaluasi: Dijkstra vs. TKD-Hapus", "Perbandingan Waktu Tempuh pada 5 Skenario Uji Kota Bandung")
    if (FIG_DIR / "fig3_dijkstra_vs_tkd.png").exists():
        s7.shapes.add_picture(str(FIG_DIR / "fig3_dijkstra_vs_tkd.png"), Inches(1.1), Inches(1.5), width=Inches(11.0))

    # Slide 8: Demo Aplikasi Web & Penutup
    s8 = prs.slides.add_slide(blank)
    add_header_bar(s8, "7. Demo Aplikasi Web & Kesimpulan", "Python + Streamlit + Folium • 5/5 Automated Unit Tests Passed")
    add_bullets_box(
        s8,
        Inches(0.8),
        Inches(1.65),
        Inches(11.7),
        Inches(5.0),
        [
            ("Live Demo Aplikasi: ", "Jalankan `streamlit run app.py` untuk memilih titik kejadian, preset kemacetan, simulasi jalan ditutup, dan melihat tabel iterasi Dijkstra."),
            ("Kesimpulan Utama: ", "Teori Graf & Algoritma Dijkstra efektif mengoptimalkan rute ambulans di Kota Bandung dengan adaptasi dinamis terhadap kemacetan."),
            ("Saran Pengembangan: ", "Integrasi Google Maps Routes API real-time dan penambahan simpul RS rujukan baru via file JSON modular."),
            ("Terima Kasih & Sesi Tanya Jawab: ", "Siap menjawab pertanyaan terkait pemodelan graf, perhitungan manual, maupun implementasi kode."),
        ],
        font_size=17,
    )

    out_dir = TUBES_DIR / "03_Presentasi_dan_Poster"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "Slide_Presentasi_Tubes_ShortPath.pptx"
    prs.save(str(out_path))
    return out_path


def build_social_poster() -> Path:
    """Membuat poster infografis (ratio 4:5 Instagram) bergaya KOMPAK BRIN."""
    fig = plt.figure(figsize=(8, 10), dpi=200)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 8)
    ax.set_ylim(0, 10)
    ax.axis("off")

    # Background
    ax.add_patch(patches.Rectangle((0, 0), 8, 10, facecolor="#F8FAFC", edgecolor="none"))
    # Top Header Banner
    ax.add_patch(patches.Rectangle((0, 7.6), 8, 2.4, facecolor="#1B365D", edgecolor="none"))
    ax.add_patch(patches.Rectangle((0, 7.48), 8, 0.12, facecolor="#B91C1C", edgecolor="none"))

    ax.text(0.5, 9.45, "TUGAS APLIKATIF MATEMATIKA DISKRIT • TELKOM UNIVERSITY", fontsize=9.5, fontweight="bold", color="#93C5FD")
    ax.text(0.5, 8.65, "DARI TEORI GRAF\nMENJADI APLIKASI", fontsize=22, fontweight="bold", color="white", va="center")
    ax.text(0.5, 7.82, "Optimasi Rute Ambulans Menuju 5 RS Rujukan Terdekat Kota Bandung\nMenggunakan Algoritma Dijkstra & Pembobotan Kemacetan", fontsize=10.5, color="#E2E8F0")

    # Pipeline Strip
    steps = ["1. Peta Bandung", "2. Graf (17V, 29E)", "3. Bobot Macet", "4. Dijkstra", "5. Web App"]
    for i, label in enumerate(steps):
        x0 = 0.4 + i * 1.48
        ax.add_patch(patches.FancyBboxPatch((x0, 6.65), 1.32, 0.55, boxstyle="round,pad=0.06", facecolor="#EFF6FF", edgecolor="#1D4ED8", linewidth=1.2))
        ax.text(x0 + 0.66, 6.92, label, fontsize=7.8, fontweight="bold", color="#1E3A8A", ha="center", va="center")

    # Embed Graph Preview
    img_path = FIG_DIR / "fig1_graf_bandung.png"
    if img_path.exists():
        img = plt.imread(str(img_path))
        ax_img = fig.add_axes([0.07, 0.28, 0.86, 0.36])
        ax_img.imshow(img)
        ax_img.axis("off")

    # Bottom Highlights Cards
    cards = [
        ("5 RS RUJUKAN TIPE A & B", "RSHS • Santo Borromeus\nSantosa Central • RSUD Kiwari\nRS Al-Islam Bandung"),
        ("BOBOT KEMACETAN DINAMIS", "w(e) = t_dasar × k_macet\nLancar (1.0) • Padat (1.6)\nMacet (2.5) • Ditutup (∞)"),
        ("DIJKSTRA vs TKD-HAPUS", "Optimal global terjamin\nPeta interaktif Folium\nVerifikasi iterasi manual"),
    ]
    for i, (head, body) in enumerate(cards):
        x0 = 0.45 + i * 2.42
        ax.add_patch(patches.FancyBboxPatch((x0, 0.85), 2.24, 1.55, boxstyle="round,pad=0.08", facecolor="white", edgecolor="#CBD5E1", linewidth=1.2))
        ax.text(x0 + 1.12, 2.12, head, fontsize=8.5, fontweight="bold", color="#B91C1C", ha="center")
        ax.text(x0 + 1.12, 1.40, body, fontsize=8.0, color="#334155", ha="center", va="center", linespacing=1.4)

    # Footer
    ax.add_patch(patches.Rectangle((0, 0), 8, 0.55, facecolor="#0F172A", edgecolor="none"))
    ax.text(4.0, 0.27, "D3 Sistem Informasi • Fakultas Ilmu Terapan • Universitas Telkom • #MatematikaDiskrit #GraphTheory", fontsize=8.5, color="#CBD5E1", ha="center", va="center")

    out_dir = TUBES_DIR / "03_Presentasi_dan_Poster"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_png = out_dir / "Poster_SocialMedia_ShortPath_Bandung.png"
    fig.savefig(out_png, dpi=200)
    plt.close(fig)
    return out_png


def main() -> None:
    pptx_path = build_pptx()
    poster_path = build_social_poster()
    print("Generated PPTX:", pptx_path)
    print("Generated Poster:", poster_path)


if __name__ == "__main__":
    main()
