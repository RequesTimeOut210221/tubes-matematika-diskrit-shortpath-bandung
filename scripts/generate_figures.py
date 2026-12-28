"""Generate publication-quality figures for Laporan Tubes, Slide Deck, and Social Poster."""

from pathlib import Path
import sys

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.algorithms import load_graph, rank_hospitals, tkd_hapus_shortest_path

DATA_PATH = ROOT / "data" / "bandung_graph.json"
FIG_DIR = ROOT / "docs" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)


def draw_graph_on_ax(ax, graph, effective_edges, title, highlight_path=None, start_id=None):
    nodes = {n["id"]: n for n in graph["nodes"]}
    highlight_pairs = set()
    if highlight_path and len(highlight_path) >= 2:
        for i in range(len(highlight_path) - 1):
            highlight_pairs.add((highlight_path[i], highlight_path[i + 1]))
            highlight_pairs.add((highlight_path[i + 1], highlight_path[i]))

    for e in effective_edges:
        u, v = nodes[e["u"]], nodes[e["v"]]
        is_hl = (e["u"], e["v"]) in highlight_pairs
        if is_hl:
            color, lw, alpha, zorder = "#1D4ED8", 3.4, 0.95, 4
        elif e["k_macet"] >= 2.2:
            color, lw, alpha, zorder = "#DC2626", 1.8, 0.75, 2
        elif e["k_macet"] >= 1.4:
            color, lw, alpha, zorder = "#F59E0B", 1.6, 0.75, 2
        else:
            color, lw, alpha, zorder = "#94A3B8", 1.2, 0.65, 1

        ax.plot([u["lon"], v["lon"]], [u["lat"], v["lat"]], color=color, linewidth=lw, alpha=alpha, zorder=zorder)
        mx, my = (u["lon"] + v["lon"]) / 2, (u["lat"] + v["lat"]) / 2
        ax.text(
            mx,
            my,
            f"{e['weight_min']:.0f}" if e["weight_min"].is_integer() else f"{e['weight_min']:.1f}",
            fontsize=6.5,
            color="#0F172A" if is_hl else "#475569",
            fontweight="bold" if is_hl else "normal",
            ha="center",
            va="center",
            bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.78),
            zorder=5,
        )

    for n in graph["nodes"]:
        nid = n["id"]
        is_h = n["type"] == "hospital"
        is_s = nid == start_id
        if is_s:
            ax.scatter(n["lon"], n["lat"], s=140, c="#2563EB", marker="o", edgecolors="white", linewidths=1.8, zorder=7)
        elif is_h:
            ax.scatter(n["lon"], n["lat"], s=140, c="#B91C1C", marker="s", edgecolors="white", linewidths=1.5, zorder=7)
        else:
            ax.scatter(n["lon"], n["lat"], s=65, c="#1E293B", marker="o", edgecolors="white", linewidths=1.0, zorder=6)

        ax.annotate(
            nid,
            (n["lon"], n["lat"]),
            xytext=(0, 7 if is_h else -10),
            textcoords="offset points",
            ha="center",
            fontsize=7.2,
            fontweight="bold" if (is_h or is_s) else "normal",
            color="#991B1B" if is_h else ("#1D4ED8" if is_s else "#1E293B"),
            zorder=8,
        )

    ax.set_title(title, fontsize=11, fontweight="bold", color="#0F172A", pad=10)
    ax.set_xlabel("Longitude", fontsize=8, color="#475569")
    ax.set_ylabel("Latitude", fontsize=8, color="#475569")
    ax.grid(True, linestyle="--", alpha=0.25)
    ax.set_facecolor("#F8FAFC")


def main():
    graph = load_graph(DATA_PATH)

    # Fig 1: Full Bandung Graph (Normal)
    res_norm = rank_hospitals(graph, "ALUN_ALUN")
    fig, ax = plt.subplots(figsize=(10, 6.8), dpi=200)
    draw_graph_on_ax(
        ax,
        graph,
        res_norm["dijkstra"]["effective_edges"],
        "Model Graf Jaringan Jalan Arteri Kota Bandung (17 Simpul, 29 Sisi — Bobot Waktu Dasar dalam Menit)",
    )
    legend_handles = [
        mpatches.Patch(color="#B91C1C", label="5 Rumah Sakit Rujukan (Tipe A & Tipe B)"),
        mpatches.Patch(color="#1E293B", label="12 Simpul Persimpangan Arteri Utama"),
        mpatches.Patch(color="#94A3B8", label="Ruas Jalan Arteri (label = menit lancar)"),
    ]
    ax.legend(handles=legend_handles, loc="upper right", fontsize=8, frameon=True, facecolor="white")
    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig1_graf_bandung.png", dpi=200)
    plt.close(fig)

    # Fig 2: Comparison Lancar vs Jam Sibuk Sore from BUAHBATU
    start = "BUAHBATU"
    res_lancar = rank_hospitals(graph, start)
    sore_mult = graph["traffic_presets"]["jam_sibuk_sore"]["multipliers"]
    res_sore = rank_hospitals(graph, start, sore_mult)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 6), dpi=200)
    b1 = res_lancar["best_hospital"]
    b2 = res_sore["best_hospital"]
    draw_graph_on_ax(
        ax1,
        graph,
        res_lancar["dijkstra"]["effective_edges"],
        f"Kondisi Lancar — Dari {start}\nTercepat: {b1['hospital_id']} ({b1['total_time_min']:.1f} mnt)",
        highlight_path=b1["path"],
        start_id=start,
    )
    draw_graph_on_ax(
        ax2,
        graph,
        res_sore["dijkstra"]["effective_edges"],
        f"Jam Sibuk Sore — Dari {start}\nTercepat: {b2['hospital_id']} ({b2['total_time_min']:.1f} mnt)",
        highlight_path=b2["path"],
        start_id=start,
    )
    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig2_skenario_buahbatu.png", dpi=200)
    plt.close(fig)

    # Fig 3: Dijkstra vs TKD-Hapus Bar Chart across 5 scenarios
    test_pairs = [
        ("BUAHBATU", "RS_ALISLAM", "jam_sibuk_sore"),
        ("ALUN_ALUN", "RSHS", "jam_sibuk_sore"),
        ("PASTEUR", "RS_BORROMEUS", "jam_sibuk_pagi"),
        ("CICADAS", "RS_KIWARI", "lancar"),
        ("LASWI", "RS_SANTOSA", "jam_sibuk_sore"),
    ]
    labels, d_vals, t_vals = [], [], []
    for src, dst, preset in test_pairs:
        mult = graph["traffic_presets"][preset]["multipliers"]
        d_res = rank_hospitals(graph, src, mult)
        d_item = next(r for r in d_res["rankings"] if r["hospital_id"] == dst)
        t_res = tkd_hapus_shortest_path(graph, src, dst, mult)
        labels.append(f"{src}\n→ {dst}\n({preset.replace('jam_sibuk_', 'sibuk ')})")
        d_vals.append(d_item["total_time_min"])
        t_vals.append(t_res["total_time_min"])

    x = range(len(labels))
    width = 0.36
    fig, ax = plt.subplots(figsize=(9.5, 4.8), dpi=200)
    bars1 = ax.bar([i - width / 2 for i in x], d_vals, width, label="Dijkstra (Optimal Global)", color="#1D4ED8")
    bars2 = ax.bar([i + width / 2 for i in x], t_vals, width, label="TKD-Hapus (Slide Kajian 3)", color="#F59E0B")
    for bar in list(bars1) + list(bars2):
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, h + 0.5, f"{h:.1f}", ha="center", va="bottom", fontsize=8, fontweight="bold")
    ax.set_xticks(list(x))
    ax.set_xticklabels(labels, fontsize=8)
    ax.set_ylabel("Total Waktu Tempuh (menit)", fontsize=9)
    ax.set_title("Perbandingan Waktu Tempuh: Algoritma Dijkstra vs. TKD-Hapus pada 5 Skenario Uji", fontsize=11, fontweight="bold", color="#0F172A")
    ax.legend(frameon=True, facecolor="white")
    ax.grid(axis="y", linestyle="--", alpha=0.3)
    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig3_dijkstra_vs_tkd.png", dpi=200)
    plt.close(fig)

    print("Figures generated successfully in:", FIG_DIR)


if __name__ == "__main__":
    main()
