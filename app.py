"""
Bandung Emergency Route Optimizer (BERO)
Aplikasi Web Interaktif Pencarian Rute Ambulans Tercepat Menuju RS Rujukan Terdekat
di Kota Bandung Menggunakan Algoritma Dijkstra & TKD-Hapus dengan Pembobotan Kemacetan.
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Dict, List, Set

import folium
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

from src.algorithms import (
    load_graph,
    rank_hospitals,
    tkd_hapus_shortest_path,
)
from src.visualizer import (
    render_dijkstra_step_figure,
    render_tkd_step_figure,
)

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "bandung_graph.json"
SCREENSHOTS_DIR = BASE_DIR / "docs" / "screenshots_36"

st.set_page_config(
    page_title="Optimasi Rute Ambulans Kota Bandung — Short-Path",
    page_icon="🚑",
    layout="wide",
)


@st.cache_data
def get_graph_data() -> dict:
    return load_graph(DATA_PATH)


def build_bandung_map(
    graph: dict,
    effective_edges: List[dict],
    start_id: str,
    best_path: List[str],
) -> folium.Map:
    """Membangun peta interaktif Kota Bandung menggunakan Folium."""
    nodes_by_id = {n["id"]: n for n in graph["nodes"]}
    m = folium.Map(location=[-6.9175, 107.6191], zoom_start=13, tiles="OpenStreetMap")

    best_edge_pairs: Set[tuple] = set()
    for i in range(len(best_path) - 1):
        best_edge_pairs.add((best_path[i], best_path[i + 1]))
        best_edge_pairs.add((best_path[i + 1], best_path[i]))

    # Gambar seluruh ruas jalan arteri
    for edge in effective_edges:
        u_node = nodes_by_id[edge["u"]]
        v_node = nodes_by_id[edge["v"]]
        coords = [[u_node["lat"], u_node["lon"]], [v_node["lat"], v_node["lon"]]]

        if edge["blocked"]:
            color = "#6b7280"
            weight = 2.5
            dash_array = "6, 8"
            status_txt = "DITUTUP (∞)"
        elif edge["k_macet"] >= 2.2:
            color = "#dc2626"
            weight = 3.5
            dash_array = None
            status_txt = f"Macet Berat (k={edge['k_macet']})"
        elif edge["k_macet"] >= 1.4:
            color = "#f59e0b"
            weight = 3.0
            dash_array = None
            status_txt = f"Padat (k={edge['k_macet']})"
        else:
            color = "#10b981"
            weight = 2.5
            dash_array = None
            status_txt = "Lancar (k=1.0)"

        w_display = "∞" if math.isinf(edge["weight_min"]) else f"{edge['weight_min']:.1f} menit"
        tooltip_html = (
            f"<b>{edge['id']} — {edge['road']}</b><br>"
            f"Ruas: {edge['u']} ↔ {edge['v']}<br>"
            f"Jarak: {edge['distance_km']} km | Dasar: {edge['base_time_min']} mnt<br>"
            f"Status: {status_txt} | Bobot Efektif: <b>{w_display}</b>"
        )

        folium.PolyLine(
            locations=coords,
            color=color,
            weight=weight,
            opacity=0.65,
            dash_array=dash_array,
            tooltip=folium.Tooltip(tooltip_html),
        ).add_to(m)

    # Sorot rute ambulans tercepat
    if len(best_path) >= 2:
        route_coords = [[nodes_by_id[nid]["lat"], nodes_by_id[nid]["lon"]] for nid in best_path]
        folium.PolyLine(
            locations=route_coords,
            color="#1d4ed8",
            weight=7,
            opacity=0.92,
            tooltip="🚑 Rute Tercepat Ambulans (Dijkstra)",
        ).add_to(m)

    # Gambar simpul (RS Rujukan & Persimpangan)
    for node in graph["nodes"]:
        nid = node["id"]
        is_start = nid == start_id
        is_hosp = node["type"] == "hospital"

        if is_start:
            icon = folium.Icon(color="blue", icon="ambulance", prefix="fa")
            popup_html = (
                f"<b>🚑 TITIK KEJADIAN: {node['name']}</b><br>"
                f"ID: {nid}<br>Zona: {node.get('zona', '-')}<br>{node['address']}"
            )
            folium.Marker(
                location=[node["lat"], node["lon"]],
                popup=folium.Popup(popup_html, max_width=280),
                tooltip=f"Titik Kejadian: {node['name']}",
                icon=icon,
            ).add_to(m)
        elif is_hosp:
            is_best = bool(best_path) and best_path[-1] == nid
            icon = folium.Icon(
                color="darkred" if is_best else "red",
                icon="plus-square",
                prefix="fa",
            )
            badge = "⭐ RS RUJUKAN TERCEPAT" if is_best else "RS Rujukan"
            popup_html = (
                f"<b>{badge}</b><br>"
                f"<b>{node['name']}</b> ({nid})<br>"
                f"Kelas: {node.get('kelas', '-')}<br>"
                f"Zona: {node.get('zona', '-')}<br>"
                f"{node['address']}"
            )
            folium.Marker(
                location=[node["lat"], node["lon"]],
                popup=folium.Popup(popup_html, max_width=300),
                tooltip=f"{node['name']} ({node.get('kelas', '')})",
                icon=icon,
            ).add_to(m)
        else:
            in_route = nid in best_path
            folium.CircleMarker(
                location=[node["lat"], node["lon"]],
                radius=7 if in_route else 5,
                color="#1d4ed8" if in_route else "#334155",
                fill=True,
                fill_color="#60a5fa" if in_route else "#94a3b8",
                fill_opacity=0.9,
                tooltip=f"{node['name']} ({nid})",
            ).add_to(m)

    folium.LayerControl(position="topright").add_to(m)
    return m


def main() -> None:
    graph = get_graph_data()
    nodes_by_id = {n["id"]: n for n in graph["nodes"]}
    intersections = [n for n in graph["nodes"] if n["type"] == "intersection"]
    hospitals = [n for n in graph["nodes"] if n["type"] == "hospital"]

    st.title("🚑 Optimasi Rute Ambulans Menuju RS Rujukan Terdekat — Kota Bandung")
    st.caption(
        "Tugas Besar Matematika Diskrit (Kajian 3: Short-Path) • "
        "Implementasi Algoritma Dijkstra & TKD-Hapus dengan Pembobotan Tingkat Kemacetan"
    )

    # Sidebar konfigurasi
    with st.sidebar:
        st.header("⚙️ Parameter Simulasi")
        origin_options = {f"{n['name']} ({n['id']})": n["id"] for n in intersections}
        selected_origin_label = st.selectbox(
            "1. Titik Kejadian / Asal Ambulans",
            options=list(origin_options.keys()),
            index=6,  # Default: Simpang Buahbatu
        )
        start_id = origin_options[selected_origin_label]

        preset_keys = list(graph["traffic_presets"].keys())
        preset_labels = {
            k: graph["traffic_presets"][k]["label"] for k in preset_keys
        }
        selected_preset = st.selectbox(
            "2. Skenario Tingkat Kemacetan",
            options=preset_keys,
            format_func=lambda k: preset_labels[k],
            index=2,  # Default: Jam Sibuk Sore
        )
        st.info(graph["traffic_presets"][selected_preset]["description"])

        edge_options = {
            f"{e['id']}: {e['u']} ↔ {e['v']} ({e['road']})": e["id"]
            for e in graph["edges"]
        }

        st.subheader("3. Simulasi Hambatan Kustom (Opsional)")
        custom_jam_labels = st.multiselect(
            "Tambahkan Ruas Macet Berat (k = 2.5)",
            options=list(edge_options.keys()),
            default=[],
        )
        blocked_labels = st.multiselect(
            "Ruas Jalan Ditutup / Banjir (k = ∞)",
            options=list(edge_options.keys()),
            default=[],
        )

        # Gabungkan multiplier preset + kustom
        edge_multipliers: Dict[str, float] = dict(
            graph["traffic_presets"][selected_preset]["multipliers"]
        )
        for lbl in custom_jam_labels:
            edge_multipliers[edge_options[lbl]] = 2.5
        blocked_edges = [edge_options[lbl] for lbl in blocked_labels]

        st.divider()
        st.markdown(
            "**Legenda Peta:**\n"
            "- 🟢 Hijau: Lancar (`k = 1.0`)\n"
            "- 🟠 Oranye: Padat (`k = 1.6`)\n"
            "- 🔴 Merah: Macet Berat (`k = 2.5`)\n"
            "- ⚫ Abu Putus-putus: Ditutup (`∞`)\n"
            "- 🔵 Biru Tebal: Rute Optimal Ambulans"
        )

    # Jalankan perhitungan Dijkstra (skenario aktif & baseline lancar)
    active_result = rank_hospitals(graph, start_id, edge_multipliers, blocked_edges)
    normal_result = rank_hospitals(graph, start_id, {}, [])

    best = active_result["best_hospital"]
    best_normal = normal_result["best_hospital"]

    # KPI Cards
    c1, c2, c3, c4 = st.columns(4)
    if best and best["reachable"]:
        c1.metric("RS Rujukan Tercepat", best["hospital_name"])
        delta_time = round(best["total_time_min"] - best_normal["total_time_min"], 1)
        c2.metric(
            "Estimasi Waktu Tempuh",
            f"{best['total_time_min']:.1f} menit",
            delta=f"+{delta_time:.1f} mnt vs lancar" if delta_time > 0 else "Sama dgn lancar",
            delta_color="inverse",
        )
        c3.metric("Total Jarak Tempuh", f"{best['total_distance_km']:.1f} km")
        switched = (
            best["hospital_id"] != best_normal["hospital_id"]
            or best["path"] != best_normal["path"]
        )
        c4.metric(
            "Adaptasi Rute Kemacetan",
            "Rute Berubah" if switched else "Rute Tetap",
            delta=f"Lancar: {best_normal['hospital_id']}" if switched else "Stabil",
        )
    else:
        st.error("Tidak ada rumah sakit yang dapat dijangkau karena seluruh akses tertutup.")

    # Peta Interaktif Kota Bandung
    st.subheader("🗺️ Peta Jaringan Jalan Arteri Kota Bandung & Rute Optimal")
    best_path = best["path"] if best and best["reachable"] else []
    bandung_map = build_bandung_map(
        graph,
        active_result["dijkstra"]["effective_edges"],
        start_id,
        best_path,
    )
    components.html(bandung_map.get_root().render(), height=500, scrolling=False)

    # Tabs Analisis & Verifikasi Matematis
    tab1, tab2, tab3, tab4, tab5 = st.tabs(
        [
            "🏥 Ranking 5 RS Rujukan",
            "🛣️ Detail Segmen Rute",
            "📐 Proses & Iterasi Dijkstra",
            "🔬 Proses & Perbandingan TKD-Hapus",
            "🖼️ Galeri 36 Skenario",
        ]
    )

    with tab1:
        st.markdown("#### Peringkat 5 Rumah Sakit Rujukan Kota Bandung (Tipe A & Tipe B)")
        normal_lookup = {r["hospital_id"]: r for r in normal_result["rankings"]}
        rows = []
        for r in active_result["rankings"]:
            norm = normal_lookup[r["hospital_id"]]
            rows.append(
                {
                    "Peringkat": r["rank"],
                    "RS Rujukan": r["hospital_name"],
                    "Kelas": r["kelas"],
                    "Zona": r["zona"],
                    "Waktu Aktif (mnt)": (
                        f"{r['total_time_min']:.1f}" if r["reachable"] else "Tak Terjangkau"
                    ),
                    "Waktu Lancar (mnt)": f"{norm['total_time_min']:.1f}",
                    "Jarak (km)": f"{r['total_distance_km']:.1f}" if r["reachable"] else "-",
                    "Lintasan Optimal": " → ".join(r["path"]) if r["reachable"] else "-",
                }
            )
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

    with tab2:
        st.markdown("#### Rincian Ruas Jalan pada Rute Tercepat")
        if best and best["reachable"]:
            seg_rows = [
                {
                    "Urutan": idx,
                    "ID Sisi": seg["id"],
                    "Ruas": f"{seg['u']} → {seg['v']}",
                    "Nama Jalan": seg["road"],
                    "Jarak (km)": seg["distance_km"],
                    "Waktu Dasar (mnt)": seg["base_time_min"],
                    "Faktor Kemacetan (k)": seg["k_macet"],
                    "Bobot Efektif (mnt)": seg["weight_min"],
                }
                for idx, seg in enumerate(best["segments"], start=1)
            ]
            st.dataframe(pd.DataFrame(seg_rows), use_container_width=True, hide_index=True)
        else:
            st.warning("Belum ada rute yang dapat ditampilkan.")

    with tab3:
        st.markdown(
            "#### Visualisasi Proses & Tabel Iterasi Algoritma Dijkstra"
        )
        st.caption(
            "Formula bobot sisi: $w(e) = t_{\\text{dasar}}(e) \\times k_{\\text{macet}}(e)$. "
            "Geser slider di bawah untuk mengamati bagaimana Dijkstra memilih simpul berjarak kumulatif minimum langkah demi langkah."
        )
        dijk_iters = active_result["dijkstra"]["iterations"]
        if dijk_iters:
            dijk_step = st.slider(
                "Pilih Langkah Iterasi Dijkstra",
                min_value=1,
                max_value=len(dijk_iters),
                value=len(dijk_iters),
                key="dijkstra_step_slider",
            )
            step_rec = dijk_iters[dijk_step - 1]
            st.info(
                f"**Langkah {step_rec['langkah']}:** Memilih simpul **`{step_rec['simpul_terpilih']}`** "
                f"(kumulatif **{step_rec['bobot_kumulatif_mnt']:.1f} mnt**) • "
                f"Relaksasi tetangga: {step_rec['relaksasi_tetangga']}"
            )
            fig_dijk = render_dijkstra_step_figure(
                graph,
                active_result["dijkstra"]["effective_edges"],
                step_rec,
                start_id,
                best_path,
            )
            st.pyplot(fig_dijk, use_container_width=True)
            plt.close(fig_dijk)

        clean_iter_rows = [
            {
                "Langkah": it["langkah"],
                "Simpul Terpilih": it["simpul_terpilih"],
                "Bobot Kumulatif (mnt)": it["bobot_kumulatif_mnt"],
                "Relaksasi Tetangga": it["relaksasi_tetangga"],
                "Simpul Selesai": it["simpul_selesai"],
            }
            for it in dijk_iters
        ]
        st.dataframe(pd.DataFrame(clean_iter_rows), use_container_width=True, hide_index=True)

    with tab4:
        st.markdown(
            "#### Visualisasi Proses & Perbandingan Algoritma TKD-Hapus *(Teten Kustendi, 2009)*"
        )
        hosp_options = {f"{h['name']} ({h['id']})": h["id"] for h in hospitals}
        default_idx = 0
        if best and best["reachable"]:
            for i, h in enumerate(hospitals):
                if h["id"] == best["hospital_id"]:
                    default_idx = i
                    break

        target_label = st.selectbox(
            "Pilih RS Tujuan untuk Pengujian TKD-Hapus",
            options=list(hosp_options.keys()),
            index=default_idx,
        )
        target_id = hosp_options[target_label]

        tkd_res = tkd_hapus_shortest_path(
            graph, start_id, target_id, edge_multipliers, blocked_edges
        )
        dijk_target = next(
            r for r in active_result["rankings"] if r["hospital_id"] == target_id
        )

        comp_df = pd.DataFrame(
            [
                {
                    "Algoritma": "Dijkstra (Optimal Global)",
                    "Lintasan": " → ".join(dijk_target["path"]) if dijk_target["reachable"] else "-",
                    "Total Waktu (mnt)": (
                        f"{dijk_target['total_time_min']:.1f}" if dijk_target["reachable"] else "∞"
                    ),
                    "Total Jarak (km)": (
                        f"{dijk_target['total_distance_km']:.1f}" if dijk_target["reachable"] else "-"
                    ),
                },
                {
                    "Algoritma": "TKD-Hapus (Hapus Sisi Terberat)",
                    "Lintasan": " → ".join(tkd_res["path"]) if tkd_res["reachable"] else "-",
                    "Total Waktu (mnt)": (
                        f"{tkd_res['total_time_min']:.1f}" if tkd_res["reachable"] else "∞"
                    ),
                    "Total Jarak (km)": (
                        f"{tkd_res['total_distance_km']:.1f}" if tkd_res["reachable"] else "-"
                    ),
                },
            ]
        )
        st.dataframe(comp_df, use_container_width=True, hide_index=True)

        if dijk_target["reachable"] and tkd_res["reachable"]:
            diff = round(tkd_res["total_time_min"] - dijk_target["total_time_min"], 2)
            if diff == 0:
                st.success(
                    "Pada skenario ini, Dijkstra dan TKD-Hapus menghasilkan total waktu tempuh yang sama."
                )
            else:
                st.info(
                    f"Dijkstra lebih cepat **{abs(diff):.1f} menit** dibanding TKD-Hapus. "
                    "Hal ini menunjukkan keunggulan Dijkstra yang menjamin optimalitas global "
                    "pada graf berbobot positif, sementara TKD-Hapus bersifat greedy berbasis penghapusan sisi terberat."
                )

        tkd_steps = tkd_res.get("steps", [])
        if tkd_steps:
            tkd_step = st.slider(
                "Pilih Langkah Penghapusan Sisi TKD-Hapus",
                min_value=1,
                max_value=len(tkd_steps),
                value=len(tkd_steps),
                key="tkd_step_slider",
            )
            t_rec = tkd_steps[tkd_step - 1]
            fig_tkd = render_tkd_step_figure(
                graph,
                active_result["dijkstra"]["effective_edges"],
                t_rec,
                start_id,
                target_id,
            )
            st.pyplot(fig_tkd, use_container_width=True)
            plt.close(fig_tkd)

        with st.expander("Lihat Tabel Log Penghapusan Sisi Algoritma TKD-Hapus"):
            clean_tkd_rows = [
                {
                    "Langkah": s["langkah"],
                    "Sisi": s["sisi"],
                    "Jalan": s["jalan"],
                    "Bobot (mnt)": s["bobot_mnt"],
                    "Keputusan": s["keputusan"],
                }
                for s in tkd_steps
            ]
            st.dataframe(pd.DataFrame(clean_tkd_rows), use_container_width=True, hide_index=True)

    with tab5:
        st.markdown("#### Galeri 36 Skenario Uji (12 Titik Kejadian × 3 Kondisi Kemacetan)")
        csv_file = SCREENSHOTS_DIR / "Rekap_36_Skenario.csv"
        if csv_file.exists():
            rekap_df = pd.read_csv(csv_file)
            f_col1, f_col2 = st.columns(2)
            filter_asal = f_col1.selectbox(
                "Filter Titik Kejadian",
                options=["Semua (12 Titik)"] + sorted(rekap_df["id_asal"].unique().tolist()),
            )
            filter_sken = f_col2.selectbox(
                "Filter Skenario Kemacetan",
                options=["Semua (3 Skenario)"] + rekap_df["skenario"].unique().tolist(),
            )
            view_df = rekap_df.copy()
            if filter_asal != "Semua (12 Titik)":
                view_df = view_df[view_df["id_asal"] == filter_asal]
            if filter_sken != "Semua (3 Skenario)":
                view_df = view_df[view_df["skenario"] == filter_sken]

            st.caption(f"Menampilkan {len(view_df)} dari {len(rekap_df)} skenario.")
            cols = st.columns(2)
            for idx, (_, row) in enumerate(view_df.iterrows()):
                img_file = SCREENSHOTS_DIR / row["file"]
                with cols[idx % 2]:
                    if img_file.exists():
                        st.image(
                            str(img_file),
                            caption=f"#{row['no']} • {row['id_asal']} ({row['skenario']}) → {row['rs_tercepat']} ({row['waktu_menit']} mnt)",
                            use_container_width=True,
                        )
            with st.expander("Lihat Tabel Rekap Lengkap 36 Skenario"):
                st.dataframe(rekap_df, use_container_width=True, hide_index=True)
        else:
            st.warning(
                "Folder 36 skenario belum digenerate. Jalankan `python scripts/generate_36_screenshots.py`."
            )


if __name__ == "__main__":
    main()
