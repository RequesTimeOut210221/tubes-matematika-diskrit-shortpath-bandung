"""
Modul visualisasi graf Matplotlib untuk:
1. Visualisasi proses langkah-demi-langkah (Step-by-Step) Algoritma Dijkstra.
2. Visualisasi proses langkah-demi-langkah (Step-by-Step) Algoritma TKD-Hapus.
3. Render gambar skenario resolusi tinggi (untuk 36 screenshot laporan/lampiran).
"""

from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Set

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt


def render_dijkstra_step_figure(
    graph: Dict[str, Any],
    effective_edges: List[Dict[str, Any]],
    step_record: Dict[str, Any],
    start_id: str,
    best_path: Optional[List[str]] = None,
) -> plt.Figure:
    """Merender graf proses Algoritma Dijkstra pada satu langkah iterasi tertentu."""
    nodes = {n["id"]: n for n in graph["nodes"]}
    visited: Set[str] = set(step_record["visited_snapshot"])
    current = step_record["simpul_terpilih"]
    dist_snap: Dict[str, float] = step_record["distances_snapshot"]
    prev_snap: Dict[str, Optional[str]] = step_record["previous_snapshot"]

    # Sisi pohon jalur terpendek sementara (SPT)
    spt_pairs: Set[tuple] = set()
    for nid, p in prev_snap.items():
        if p is not None and not math.isinf(dist_snap.get(nid, float("inf"))):
            spt_pairs.add((nid, p))
            spt_pairs.add((p, nid))

    fig, ax = plt.subplots(figsize=(9.6, 5.8), dpi=150)
    for e in effective_edges:
        u, v = nodes[e["u"]], nodes[e["v"]]
        if e["blocked"]:
            color, lw, ls, alpha, z = "#94A3B8", 1.1, ":", 0.45, 1
        elif (e["u"], e["v"]) in spt_pairs:
            color, lw, ls, alpha, z = "#2563EB", 2.8, "-", 0.9, 3
        elif e["k_macet"] >= 2.2:
            color, lw, ls, alpha, z = "#FCA5A5", 1.5, "-", 0.7, 2
        elif e["k_macet"] >= 1.4:
            color, lw, ls, alpha, z = "#FCD34D", 1.4, "-", 0.7, 2
        else:
            color, lw, ls, alpha, z = "#CBD5E1", 1.2, "-", 0.65, 1

        ax.plot(
            [u["lon"], v["lon"]],
            [u["lat"], v["lat"]],
            color=color,
            linewidth=lw,
            linestyle=ls,
            alpha=alpha,
            zorder=z,
        )
        mx, my = (u["lon"] + v["lon"]) / 2, (u["lat"] + v["lat"]) / 2
        w_txt = "∞" if e["blocked"] else f"{e['weight_min']:.1f}"
        ax.text(
            mx,
            my,
            w_txt,
            fontsize=6.5,
            color="#334155",
            ha="center",
            va="center",
            bbox=dict(boxstyle="round,pad=0.1", fc="white", ec="none", alpha=0.75),
            zorder=4,
        )

    for n in graph["nodes"]:
        nid = n["id"]
        is_h = n["type"] == "hospital"
        marker = "s" if is_h else "o"
        if nid == current:
            fc, ec, size, z = "#F59E0B", "#78350F", 210, 8
        elif nid in visited:
            fc, ec, size, z = "#1D4ED8", "white", 140, 7
        elif is_h:
            fc, ec, size, z = "#DC2626", "white", 130, 6
        else:
            fc, ec, size, z = "#64748B", "white", 85, 6

        ax.scatter(
            n["lon"], n["lat"], s=size, c=fc, marker=marker, edgecolors=ec, linewidths=1.6, zorder=z
        )
        d_val = dist_snap.get(nid, float("inf"))
        d_str = "∞" if math.isinf(d_val) else f"{d_val:.1f}"
        ax.annotate(
            f"{nid}\n[{d_str}]",
            (n["lon"], n["lat"]),
            xytext=(0, 8 if is_h else -14),
            textcoords="offset points",
            ha="center",
            fontsize=6.8,
            fontweight="bold" if (nid == current or nid in visited) else "normal",
            color="#92400E" if nid == current else ("#1E3A8A" if nid in visited else "#334155"),
            zorder=9,
        )

    ax.set_title(
        f"Proses Dijkstra — Langkah {step_record['langkah']}: Memilih Simpul '{current}' "
        f"(Kumulatif = {step_record['bobot_kumulatif_mnt']:.1f} mnt | Asal: {start_id})",
        fontsize=10.5,
        fontweight="bold",
        color="#0F172A",
        pad=10,
    )
    handles = [
        mpatches.Patch(color="#F59E0B", label="Simpul Dipilih Saat Ini"),
        mpatches.Patch(color="#1D4ED8", label="Simpul Selesai (Visited) & Jalur Sementara"),
        mpatches.Patch(color="#DC2626", label="RS Rujukan (Belum Visited)"),
        mpatches.Patch(color="#64748B", label="Simpang Lain (Belum Visited)"),
    ]
    ax.legend(handles=handles, loc="upper right", fontsize=7.5, frameon=True, facecolor="white")
    ax.set_xlabel("Longitude", fontsize=8, color="#475569")
    ax.set_ylabel("Latitude", fontsize=8, color="#475569")
    ax.grid(True, linestyle="--", alpha=0.25)
    ax.set_facecolor("#F8FAFC")
    plt.tight_layout()
    return fig


def render_tkd_step_figure(
    graph: Dict[str, Any],
    effective_edges: List[Dict[str, Any]],
    step_record: Dict[str, Any],
    start_id: str,
    target_id: str,
) -> plt.Figure:
    """Merender graf proses Algoritma TKD-Hapus pada satu langkah penghapusan sisi."""
    nodes = {n["id"]: n for n in graph["nodes"]}
    removed: Set[str] = set(step_record["removed_snapshot"])
    kept: Set[str] = set(step_record["kept_snapshot"])
    cand_id: str = step_record["candidate_id"]

    fig, ax = plt.subplots(figsize=(9.6, 5.8), dpi=150)
    for e in effective_edges:
        u, v = nodes[e["u"]], nodes[e["v"]]
        eid = e["id"]
        if eid == cand_id:
            color, lw, ls, alpha, z = "#F59E0B", 3.6, "-", 0.98, 5
        elif eid in removed or e["blocked"]:
            color, lw, ls, alpha, z = "#CBD5E1", 1.0, "--", 0.4, 1
        elif eid in kept:
            color, lw, ls, alpha, z = "#1D4ED8", 3.0, "-", 0.92, 4
        else:
            color, lw, ls, alpha, z = "#475569", 1.7, "-", 0.75, 2

        ax.plot(
            [u["lon"], v["lon"]],
            [u["lat"], v["lat"]],
            color=color,
            linewidth=lw,
            linestyle=ls,
            alpha=alpha,
            zorder=z,
        )
        if eid not in removed and not e["blocked"]:
            mx, my = (u["lon"] + v["lon"]) / 2, (u["lat"] + v["lat"]) / 2
            ax.text(
                mx,
                my,
                f"{e['weight_min']:.1f}",
                fontsize=6.5,
                color="#0F172A" if (eid == cand_id or eid in kept) else "#475569",
                fontweight="bold" if eid == cand_id else "normal",
                ha="center",
                va="center",
                bbox=dict(boxstyle="round,pad=0.1", fc="white", ec="none", alpha=0.78),
                zorder=6,
            )

    for n in graph["nodes"]:
        nid = n["id"]
        if nid == start_id:
            fc, marker, size = "#2563EB", "o", 170
        elif nid == target_id:
            fc, marker, size = "#B91C1C", "s", 170
        elif n["type"] == "hospital":
            fc, marker, size = "#FCA5A5", "s", 95
        else:
            fc, marker, size = "#334155", "o", 70

        ax.scatter(
            n["lon"], n["lat"], s=size, c=fc, marker=marker, edgecolors="white", linewidths=1.3, zorder=7
        )
        ax.annotate(
            nid,
            (n["lon"], n["lat"]),
            xytext=(0, 8 if n["type"] == "hospital" else -11),
            textcoords="offset points",
            ha="center",
            fontsize=6.8,
            fontweight="bold" if nid in (start_id, target_id) else "normal",
            color="#1D4ED8" if nid == start_id else ("#991B1B" if nid == target_id else "#334155"),
            zorder=8,
        )

    ax.set_title(
        f"Proses TKD-Hapus — Langkah {step_record['langkah']}: Uji {step_record['sisi']} "
        f"({step_record['bobot_mnt']:.1f} mnt) → {step_record['keputusan']}",
        fontsize=9.8,
        fontweight="bold",
        color="#0F172A",
        pad=10,
    )
    handles = [
        mpatches.Patch(color="#F59E0B", label="Sisi Terberat yang Diuji Saat Ini"),
        mpatches.Patch(color="#1D4ED8", label="Sisi Jembatan (Dipertahankan)"),
        mpatches.Patch(color="#475569", label="Sisi Aktif (Belum Diuji)"),
        mpatches.Patch(color="#CBD5E1", label="Sisi Sudah Dihapus (Putus-putus)"),
    ]
    ax.legend(handles=handles, loc="upper right", fontsize=7.5, frameon=True, facecolor="white")
    ax.set_xlabel("Longitude", fontsize=8, color="#475569")
    ax.set_ylabel("Latitude", fontsize=8, color="#475569")
    ax.grid(True, linestyle="--", alpha=0.25)
    ax.set_facecolor("#F8FAFC")
    plt.tight_layout()
    return fig


def render_scenario_card_figure(
    graph: Dict[str, Any],
    effective_edges: List[Dict[str, Any]],
    start_id: str,
    preset_label: str,
    best_hospital: Dict[str, Any],
    rankings: List[Dict[str, Any]],
) -> plt.Figure:
    """Merender gambar resolusi tinggi (Opsi A) untuk 1 dari 36 skenario (12 asal × 3 kondisi)."""
    nodes = {n["id"]: n for n in graph["nodes"]}
    best_path = best_hospital["path"] if best_hospital and best_hospital["reachable"] else []
    hl_pairs: Set[tuple] = set()
    for i in range(len(best_path) - 1):
        hl_pairs.add((best_path[i], best_path[i + 1]))
        hl_pairs.add((best_path[i + 1], best_path[i]))

    fig, ax = plt.subplots(figsize=(10.5, 6.8), dpi=180)
    for e in effective_edges:
        u, v = nodes[e["u"]], nodes[e["v"]]
        is_hl = (e["u"], e["v"]) in hl_pairs
        if is_hl:
            color, lw, alpha, z = "#1D4ED8", 3.8, 0.96, 5
        elif e["k_macet"] >= 2.2:
            color, lw, alpha, z = "#DC2626", 1.9, 0.78, 2
        elif e["k_macet"] >= 1.4:
            color, lw, alpha, z = "#F59E0B", 1.7, 0.78, 2
        else:
            color, lw, alpha, z = "#94A3B8", 1.2, 0.65, 1

        ax.plot([u["lon"], v["lon"]], [u["lat"], v["lat"]], color=color, linewidth=lw, alpha=alpha, zorder=z)
        mx, my = (u["lon"] + v["lon"]) / 2, (u["lat"] + v["lat"]) / 2
        ax.text(
            mx,
            my,
            f"{e['weight_min']:.1f}",
            fontsize=6.5,
            color="#0F172A" if is_hl else "#475569",
            fontweight="bold" if is_hl else "normal",
            ha="center",
            va="center",
            bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.8),
            zorder=6,
        )

    for n in graph["nodes"]:
        nid = n["id"]
        is_h = n["type"] == "hospital"
        is_s = nid == start_id
        is_best_h = bool(best_path) and best_path[-1] == nid
        if is_s:
            ax.scatter(n["lon"], n["lat"], s=180, c="#2563EB", marker="o", edgecolors="white", linewidths=2.0, zorder=8)
        elif is_best_h:
            ax.scatter(n["lon"], n["lat"], s=200, c="#991B1B", marker="s", edgecolors="#FACC15", linewidths=2.2, zorder=8)
        elif is_h:
            ax.scatter(n["lon"], n["lat"], s=130, c="#DC2626", marker="s", edgecolors="white", linewidths=1.4, zorder=7)
        else:
            ax.scatter(n["lon"], n["lat"], s=65, c="#1E293B", marker="o", edgecolors="white", linewidths=1.0, zorder=6)

        ax.annotate(
            nid,
            (n["lon"], n["lat"]),
            xytext=(0, 8 if is_h else -11),
            textcoords="offset points",
            ha="center",
            fontsize=7.2,
            fontweight="bold" if (is_h or is_s) else "normal",
            color="#1D4ED8" if is_s else ("#991B1B" if is_h else "#1E293B"),
            zorder=9,
        )

    origin_name = nodes[start_id]["name"]
    route_str = " → ".join(best_path)
    ax.set_title(
        f"Skenario: {origin_name} ({start_id}) | {preset_label}\n"
        f"RS Tercepat: {best_hospital['hospital_name']} ({best_hospital['total_time_min']:.1f} mnt, "
        f"{best_hospital['total_distance_km']:.1f} km) | Rute: {route_str}",
        fontsize=10.2,
        fontweight="bold",
        color="#0F172A",
        pad=10,
    )

    # Ringkasan top 3 RS di pojok kanan atas
    summary_lines = ["Ranking RS Rujukan (Dijkstra):"]
    for r in rankings:
        summary_lines.append(f"{r['rank']}. {r['hospital_id']}: {r['total_time_min']:.1f} mnt ({r['total_distance_km']:.1f} km)")
    ax.text(
        0.985,
        0.98,
        "\n".join(summary_lines),
        transform=ax.transAxes,
        fontsize=7.4,
        va="top",
        ha="right",
        bbox=dict(boxstyle="round,pad=0.45", fc="white", ec="#CBD5E1", alpha=0.95),
        zorder=10,
    )

    handles = [
        mpatches.Patch(color="#1D4ED8", label="Rute Tercepat Ambulans"),
        mpatches.Patch(color="#DC2626", label="Ruas Macet Berat (k=2.5)"),
        mpatches.Patch(color="#F59E0B", label="Ruas Padat (k=1.6)"),
        mpatches.Patch(color="#94A3B8", label="Ruas Lancar (k=1.0)"),
    ]
    ax.legend(handles=handles, loc="lower right", fontsize=7.5, frameon=True, facecolor="white")
    ax.set_xlabel("Longitude", fontsize=8, color="#475569")
    ax.set_ylabel("Latitude", fontsize=8, color="#475569")
    ax.grid(True, linestyle="--", alpha=0.25)
    ax.set_facecolor("#F8FAFC")
    plt.tight_layout()
    return fig
