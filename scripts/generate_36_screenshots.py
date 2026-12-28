"""
Menghasilkan 36 gambar skenario resolusi tinggi (12 titik kejadian × 3 skenario kemacetan)
beserta tabel rekap CSV dan Markdown di folder `docs/screenshots_36/`.
"""

from pathlib import Path
import csv
import sys

import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.algorithms import load_graph, rank_hospitals
from src.visualizer import render_scenario_card_figure

DATA_PATH = ROOT / "data" / "bandung_graph.json"
OUT_DIR = ROOT / "docs" / "screenshots_36"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def main() -> None:
    graph = load_graph(DATA_PATH)
    intersections = [n for n in graph["nodes"] if n["type"] == "intersection"]
    presets = list(graph["traffic_presets"].items())

    records = []
    counter = 0

    for origin in intersections:
        oid = origin["id"]
        for preset_key, preset_info in presets:
            counter += 1
            res = rank_hospitals(graph, oid, preset_info["multipliers"])
            best = res["best_hospital"]

            filename = f"{counter:02d}_{oid}_{preset_key}.png"
            out_path = OUT_DIR / filename

            fig = render_scenario_card_figure(
                graph=graph,
                effective_edges=res["dijkstra"]["effective_edges"],
                start_id=oid,
                preset_label=preset_info["label"],
                best_hospital=best,
                rankings=res["rankings"],
            )
            fig.savefig(out_path, dpi=180)
            plt.close(fig)

            records.append(
                {
                    "no": counter,
                    "file": filename,
                    "titik_kejadian": origin["name"],
                    "id_asal": oid,
                    "skenario": preset_info["label"],
                    "rs_tercepat": best["hospital_name"],
                    "waktu_menit": f"{best['total_time_min']:.1f}",
                    "jarak_km": f"{best['total_distance_km']:.1f}",
                    "rute": " → ".join(best["path"]),
                }
            )

    # Simpan rekap CSV
    csv_path = OUT_DIR / "Rekap_36_Skenario.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(records[0].keys()))
        writer.writeheader()
        writer.writerows(records)

    # Simpan rekap Markdown
    md_path = OUT_DIR / "Rekap_36_Skenario.md"
    md_lines = [
        "# Rekap 36 Skenario Simulasi Rute Ambulans Kota Bandung (12 Titik Kejadian × 3 Skenario)\n",
        "| No | File Gambar | Titik Kejadian | Skenario | RS Rujukan Tercepat | Waktu (mnt) | Jarak (km) | Rute Optimal |",
        "| :-: | :--- | :--- | :--- | :--- | :-: | :-: | :--- |",
    ]
    for r in records:
        md_lines.append(
            f"| {r['no']} | `{r['file']}` | {r['titik_kejadian']} ({r['id_asal']}) | "
            f"{r['skenario']} | {r['rs_tercepat']} | {r['waktu_menit']} | {r['jarak_km']} | {r['rute']} |"
        )
    md_path.write_text("\n".join(md_lines), encoding="utf-8")

    print(f"Successfully generated {counter} scenario PNGs + CSV/MD summary in: {OUT_DIR}")


if __name__ == "__main__":
    main()
