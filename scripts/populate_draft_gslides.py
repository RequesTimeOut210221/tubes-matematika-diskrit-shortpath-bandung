"""Populate Draft Google Slides (11LGUEDmJpCgJPqlMhKTaDayN8X7wG1bwEWoReOXQfdE) for team collaboration."""

import subprocess

PRES_ID = "11LGUEDmJpCgJPqlMhKTaDayN8X7wG1bwEWoReOXQfdE"


def run_gslides(args):
    res = subprocess.run(["gslides"] + args, capture_output=True, text=True, check=False)
    if res.returncode != 0:
        print("WARN:", args, res.stderr.strip())
    return res.stdout.strip()


def main():
    # Update Slide 1 (Cover — objectId 'p', title 'i0', subtitle 'i1')
    run_gslides([
        "mutate", "update-text", PRES_ID, "--element", "i0",
        "--text", "OPTIMASI RUTE AMBULANS MENUJU RS RUJUKAN TERDEKAT DI KOTA BANDUNG\n(Konsep Saran Sistem Informasi Kota Cerdas & Edukasi — Short-Path)"
    ])
    run_gslides([
        "mutate", "update-text", PRES_ID, "--element", "i1",
        "--text",
        "Tugas Besar Matematika Diskrit (Kajian 3)\n"
        "Tim: Mas'ud Ibnu Zarnuji (607012400051) • Rifa Nur Alifa (607012500001) • Rio Dimas Afrizal ([Isi NIM])\n"
        "Dosen Pengampu: Furqon Hensan Muttaqien, S.Kom., M.Kom. | D3SI Universitas Telkom"
    ])
    run_gslides(["mutate", "set-background", PRES_ID, "--slide", "p", "--color", "#1B365D"])

    draft_slides = [
        (
            "Slide 2 — Latar Belakang & Visi Kota Cerdas [BAGIAN RIFA]",
            "TUGAS RIFA NUR ALIFA:\n"
            "• Jelaskan Golden Period kegawatdaruratan medis & masalah kemacetan Kota Bandung.\n"
            "• Tekankan bahwa ini adalah KONSEP SARAN Sistem Informasi Kota Cerdas & Edukasi (bukan operasional nyata).\n"
            "• Tambahkan 1 contoh ruas macet nyata di Bandung (misal Pasteur / Buahbatu).",
        ),
        (
            "Slide 3 — Alur Konsep: Dari Teori Graf ke Aplikasi [BAGIAN RIFA]",
            "TUGAS RIFA NUR ALIFA:\n"
            "• Lengkapi 5 langkah: Peta Bandung → Graf (17 Simpul, 29 Sisi) → Bobot Kemacetan → Dijkstra & TKD-Hapus → Prototipe Web.\n"
            "• Jelaskan rumus bobot: w(e) = t_dasar(e) × k_macet(e) (Lancar 1.0, Padat 1.6, Macet 2.5, Ditutup ∞).",
        ),
        (
            "Slide 4 — Dasar Pemilihan 5 RS Rujukan Kota Bandung [BAGIAN RIFA]",
            "TUGAS RIFA NUR ALIFA:\n"
            "• Sebutkan 3 kriteria objektif (RS Umum Tipe A & B Kemenkes RI, Sebaran 5 Zona, Pemerintah & Swasta).\n"
            "• Cantumkan 5 RS: RSHS (A), Santo Borromeus (B), Santosa Central (A), RSUD Bandung Kiwari (B), Al-Islam (B).\n"
            "• Siapkan jawaban kenapa Hermina / Edelweiss / Mayapada tidak masuk 5 inti (modular JSON).",
        ),
        (
            "Slide 5 — Algoritma Dijkstra vs. TKD-Hapus [BAGIAN RIO]",
            "TUGAS RIO DIMAS AFRIZAL:\n"
            "• Bandingkan cara kerja Dijkstra (relaksasi jarak kumulatif, optimal global) vs TKD-Hapus (hapus sisi terberat tanpa memutus koneksi).\n"
            "• Sisipkan screenshot Tab 3 (Slider Proses Dijkstra) & Tab 4 (Slider Proses TKD-Hapus) dari aplikasi web.",
        ),
        (
            "Slide 6 — Verifikasi Hitungan Manual & 36 Skenario Uji [BAGIAN RIO]",
            "TUGAS RIO DIMAS AFRIZAL:\n"
            "• Pilih 1 contoh kasus dari folder docs/screenshots_36/ (rekomendasi: 03_PASTEUR_jam_sibuk_sore.png).\n"
            "• Tunjukkan bahwa saat macet sore, RS Santosa (7,5 mnt) lebih cepat dari RSHS (10,0 mnt) meski jaraknya lebih jauh!\n"
            "• Sisipkan grafik perbandingan fig3_dijkstra_vs_tkd.png.",
        ),
        (
            "Slide 7 — Demo Live Aplikasi Web Interaktif [BAGIAN MAS'UD]",
            "TUGAS MAS'UD IBNU ZARNUJI:\n"
            "• Demo live `python -m streamlit run app.py`.\n"
            "• Tunjukkan Peta OpenStreetMap, ganti skenario Lancar vs Jam Sibuk Sore, simulasi jalan ditutup (∞), slider proses Dijkstra/TKD-Hapus, dan Galeri 36 Skenario.",
        ),
        (
            "Slide 8 — Kesimpulan & Saran Kota Cerdas [BAGIAN RIO & TIM]",
            "TUGAS RIO DIMAS AFRIZAL:\n"
            "• Tulis 3 poin kesimpulan utama & 2 saran pengembangan masa depan (real-time traffic API + penambahan RS via JSON).\n"
            "• Tutup dengan ucapan terima kasih & kesiapan sesi tanya jawab.",
        ),
    ]

    for title, body in draft_slides:
        out = run_gslides(["mutate", "add-slide", PRES_ID])
        # Extract slide ID from output (format: "Created slide: <ID>" or similar)
        slide_id = out.strip().split()[-1] if out else ""
        if slide_id:
            run_gslides([
                "mutate", "add-textbox", PRES_ID, "--slide", slide_id,
                "--text", title, "--x", "40", "--y", "30", "--width", "640", "--height", "60"
            ])
            run_gslides([
                "mutate", "add-textbox", PRES_ID, "--slide", slide_id,
                "--text", body, "--x", "40", "--y", "110", "--width", "640", "--height", "260"
            ])
    print("Draft Google Slides populated:", f"https://docs.google.com/presentation/d/{PRES_ID}/edit")


if __name__ == "__main__":
    main()
