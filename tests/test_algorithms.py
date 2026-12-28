"""Unit tests untuk verifikasi graf Kota Bandung serta algoritma Dijkstra & TKD-Hapus."""

import math
from pathlib import Path

import pytest

from src.algorithms import (
    dijkstra_shortest_path,
    load_graph,
    rank_hospitals,
    reconstruct_path,
    tkd_hapus_shortest_path,
)

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "bandung_graph.json"


def test_bandung_graph_integrity():
    graph = load_graph(DATA_PATH)
    nodes = graph["nodes"]
    edges = graph["edges"]

    assert len(nodes) == 17
    hospitals = [n for n in nodes if n["type"] == "hospital"]
    assert len(hospitals) == 5

    node_ids = {n["id"] for n in nodes}
    degrees = {nid: 0 for nid in node_ids}
    for edge in edges:
        assert edge["u"] in node_ids
        assert edge["v"] in node_ids
        assert edge["distance_km"] > 0
        assert edge["base_time_min"] > 0
        degrees[edge["u"]] += 1
        degrees[edge["v"]] += 1

    # Tidak ada simpul terpencil (isolated vertex)
    assert all(deg >= 2 for deg in degrees.values())


def test_dijkstra_exact_manual_graph():
    mini_graph = {
        "nodes": [{"id": x, "type": "intersection"} for x in ["A", "B", "C", "D"]],
        "edges": [
            {"id": "E1", "u": "A", "v": "B", "road": "AB", "distance_km": 2, "base_time_min": 4},
            {"id": "E2", "u": "A", "v": "C", "road": "AC", "distance_km": 5, "base_time_min": 10},
            {"id": "E3", "u": "B", "v": "C", "road": "BC", "distance_km": 1, "base_time_min": 2},
            {"id": "E4", "u": "B", "v": "D", "road": "BD", "distance_km": 4, "base_time_min": 9},
            {"id": "E5", "u": "C", "v": "D", "road": "CD", "distance_km": 2, "base_time_min": 3},
        ],
    }
    res = dijkstra_shortest_path(mini_graph, "A")
    assert res["distances"]["D"] == 9.0
    assert reconstruct_path(res["previous"], "A", "D") == ["A", "B", "C", "D"]


def test_dijkstra_reroutes_under_heavy_traffic_and_blockage():
    graph = load_graph(DATA_PATH)

    # Dari PASTEUR dalam kondisi lancar, RSHS adalah RS tercepat via E01 (4.0 menit)
    normal = rank_hospitals(graph, "PASTEUR")
    assert normal["best_hospital"]["hospital_id"] == "RSHS"
    assert normal["best_hospital"]["total_time_min"] == 4.0

    # Jika ruas langsung PASTEUR-RSHS (E01) ditutup (banjir/kecelakaan), rute otomatis berpindah
    blocked = rank_hospitals(graph, "PASTEUR", blocked_edges=["E01"])
    assert blocked["best_hospital"]["hospital_id"] == "RS_SANTOSA"
    assert blocked["best_hospital"]["total_time_min"] == 7.5


def test_tkd_hapus_preserves_connectivity_and_valid_path():
    graph = load_graph(DATA_PATH)
    tkd = tkd_hapus_shortest_path(graph, "BUAHBATU", "RS_ALISLAM")
    dijk = rank_hospitals(graph, "BUAHBATU")
    dijk_alislam = next(r for r in dijk["rankings"] if r["hospital_id"] == "RS_ALISLAM")

    assert tkd["reachable"] is True
    assert tkd["path"][0] == "BUAHBATU"
    assert tkd["path"][-1] == "RS_ALISLAM"
    # Dijkstra selalu <= TKD-Hapus
    assert dijk_alislam["total_time_min"] <= tkd["total_time_min"]


def test_unreachable_when_all_incident_edges_blocked():
    graph = load_graph(DATA_PATH)
    # Tutup semua sisi yang terhubung ke PASTEUR (E01, E02, E03)
    res = rank_hospitals(graph, "PASTEUR", blocked_edges=["E01", "E02", "E03"])
    assert all(not r["reachable"] for r in res["rankings"])
    assert math.isinf(res["best_hospital"]["total_time_min"])
