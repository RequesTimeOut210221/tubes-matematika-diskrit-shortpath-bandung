"""
Implementasi algoritma Short-Path (Kajian 3 Matematika Diskrit) secara eksplisit (from scratch):
1. Algoritma Dijkstra dengan pencatatan tabel iterasi untuk verifikasi matematis manual.
2. Algoritma TKD-Hapus (Teten Kustendi, 2009) sesuai slide Pewarnaan Graf & Short Path.
"""

from __future__ import annotations

import json
import math
from collections import deque
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Set, Tuple


def load_graph(json_path: str | Path) -> Dict[str, Any]:
    """Memuat data graf jaringan jalan Kota Bandung dari file JSON."""
    with open(json_path, "r", encoding="utf-8") as f:
        return json.load(f)


def compute_effective_edges(
    graph: Dict[str, Any],
    edge_multipliers: Optional[Dict[str, float]] = None,
    blocked_edges: Optional[Iterable[str]] = None,
) -> List[Dict[str, Any]]:
    """
    Menghitung bobot efektif tiap sisi berdasarkan formula pembobotan kemacetan:
        w(e) = t_dasar(e) * k_macet(e)
    Sisi yang berada di `blocked_edges` diberi bobot tak hingga (dinonaktifkan).
    """
    multipliers = edge_multipliers or {}
    blocked: Set[str] = set(blocked_edges or [])
    result: List[Dict[str, Any]] = []

    for edge in graph["edges"]:
        eid = edge["id"]
        is_blocked = eid in blocked
        k = float("inf") if is_blocked else float(multipliers.get(eid, 1.0))
        weight = float("inf") if is_blocked else round(edge["base_time_min"] * k, 2)
        result.append(
            {
                **edge,
                "k_macet": k,
                "weight_min": weight,
                "blocked": is_blocked,
            }
        )
    return result


def build_adjacency(
    nodes: List[Dict[str, Any]],
    effective_edges: List[Dict[str, Any]],
) -> Dict[str, List[Tuple[str, float, Dict[str, Any]]]]:
    """Membangun adjacency list untuk graf tak-berarah berbobot."""
    adj: Dict[str, List[Tuple[str, float, Dict[str, Any]]]] = {
        node["id"]: [] for node in nodes
    }
    for edge in effective_edges:
        if edge["blocked"] or math.isinf(edge["weight_min"]):
            continue
        u, v, w = edge["u"], edge["v"], edge["weight_min"]
        adj[u].append((v, w, edge))
        adj[v].append((u, w, edge))
    return adj


def reconstruct_path(
    prev: Dict[str, Optional[str]], start: str, target: str
) -> List[str]:
    """Merekonstruksi lintasan dari simpul `start` ke `target`."""
    if start == target:
        return [start]
    if prev.get(target) is None:
        return []
    path: List[str] = []
    curr: Optional[str] = target
    while curr is not None:
        path.append(curr)
        if curr == start:
            break
        curr = prev.get(curr)
    path.reverse()
    return path if path and path[0] == start else []


def calculate_path_metrics(
    path: List[str], effective_edges: List[Dict[str, Any]]
) -> Tuple[float, float, List[Dict[str, Any]]]:
    """Menghitung total waktu tempuh (menit), total jarak (km), dan daftar segmen jalan."""
    if len(path) < 2:
        return 0.0, 0.0, []

    edge_lookup: Dict[Tuple[str, str], Dict[str, Any]] = {}
    for edge in effective_edges:
        if edge["blocked"]:
            continue
        edge_lookup[(edge["u"], edge["v"])] = edge
        edge_lookup[(edge["v"], edge["u"])] = edge

    total_time = 0.0
    total_dist = 0.0
    segments: List[Dict[str, Any]] = []
    for i in range(len(path) - 1):
        seg = edge_lookup[(path[i], path[i + 1])]
        total_time += seg["weight_min"]
        total_dist += seg["distance_km"]
        segments.append(seg)
    return round(total_time, 2), round(total_dist, 2), segments


def dijkstra_shortest_path(
    graph: Dict[str, Any],
    start: str,
    edge_multipliers: Optional[Dict[str, float]] = None,
    blocked_edges: Optional[Iterable[str]] = None,
) -> Dict[str, Any]:
    """
    Implementasi Algoritma Dijkstra dari nol (from scratch).

    Mengembalikan:
    - distances: waktu tempuh minimum (menit) dari `start` ke setiap simpul
    - previous: simpul pendahulu pada lintasan terpendek
    - iterations: log langkah demi langkah untuk verifikasi matematis manual
    - effective_edges: daftar sisi beserta bobot efektif setelah kemacetan
    """
    nodes = graph["nodes"]
    node_ids = [n["id"] for n in nodes]
    if start not in node_ids:
        raise ValueError(f"Simpul asal '{start}' tidak ditemukan dalam graf.")

    effective_edges = compute_effective_edges(graph, edge_multipliers, blocked_edges)
    adj = build_adjacency(nodes, effective_edges)

    dist: Dict[str, float] = {nid: float("inf") for nid in node_ids}
    prev: Dict[str, Optional[str]] = {nid: None for nid in node_ids}
    visited: Set[str] = set()
    dist[start] = 0.0

    iterations: List[Dict[str, Any]] = []
    step = 0

    while len(visited) < len(node_ids):
        # Pilih simpul belum dikunjungi dengan jarak kumulatif terkecil
        unvisited = [nid for nid in node_ids if nid not in visited]
        current = min(unvisited, key=lambda nid: (dist[nid], nid))

        if math.isinf(dist[current]):
            break

        visited.add(current)
        step += 1
        relaxed_updates: List[str] = []

        for neighbor, weight, edge in adj[current]:
            if neighbor in visited:
                continue
            candidate = round(dist[current] + weight, 2)
            if candidate < dist[neighbor]:
                old_val = "∞" if math.isinf(dist[neighbor]) else f"{dist[neighbor]:.1f}"
                dist[neighbor] = candidate
                prev[neighbor] = current
                relaxed_updates.append(
                    f"{neighbor}: {old_val} → {candidate:.1f} mnt (via {edge['id']})"
                )

        iterations.append(
            {
                "langkah": step,
                "simpul_terpilih": current,
                "bobot_kumulatif_mnt": round(dist[current], 2),
                "relaksasi_tetangga": "; ".join(relaxed_updates) if relaxed_updates else "-",
                "simpul_selesai": len(visited),
                "visited_snapshot": sorted(visited),
                "distances_snapshot": dict(dist),
                "previous_snapshot": dict(prev),
            }
        )

    return {
        "start": start,
        "distances": dist,
        "previous": prev,
        "iterations": iterations,
        "effective_edges": effective_edges,
    }


def rank_hospitals(
    graph: Dict[str, Any],
    start: str,
    edge_multipliers: Optional[Dict[str, float]] = None,
    blocked_edges: Optional[Iterable[str]] = None,
) -> Dict[str, Any]:
    """
    Menjalankan Dijkstra dari titik kejadian `start` dan meranking seluruh RS rujukan
    dari waktu tempuh tercepat hingga terjauh.
    """
    dijkstra_res = dijkstra_shortest_path(graph, start, edge_multipliers, blocked_edges)
    effective_edges = dijkstra_res["effective_edges"]
    hospitals = [n for n in graph["nodes"] if n.get("type") == "hospital"]

    rankings: List[Dict[str, Any]] = []
    for hosp in hospitals:
        hid = hosp["id"]
        path = reconstruct_path(dijkstra_res["previous"], start, hid)
        reachable = len(path) > 0 and not math.isinf(dijkstra_res["distances"][hid])
        if reachable:
            total_time, total_dist, segments = calculate_path_metrics(path, effective_edges)
        else:
            total_time, total_dist, segments = float("inf"), float("inf"), []

        rankings.append(
            {
                "hospital_id": hid,
                "hospital_name": hosp["name"],
                "kelas": hosp.get("kelas", "-"),
                "zona": hosp.get("zona", "-"),
                "address": hosp.get("address", "-"),
                "reachable": reachable,
                "total_time_min": total_time,
                "total_distance_km": total_dist,
                "path": path,
                "segments": segments,
            }
        )

    rankings.sort(key=lambda r: (r["total_time_min"], r["total_distance_km"], r["hospital_id"]))
    for idx, item in enumerate(rankings, start=1):
        item["rank"] = idx

    return {
        "start": start,
        "rankings": rankings,
        "best_hospital": rankings[0] if rankings else None,
        "dijkstra": dijkstra_res,
    }


def _is_connected(
    nodes: List[Dict[str, Any]],
    edges: List[Dict[str, Any]],
    start: str,
    target: str,
) -> bool:
    """Mengecek apakah `target` masih dapat dicapai dari `start` menggunakan BFS."""
    adj = build_adjacency(nodes, edges)
    seen: Set[str] = {start}
    queue: deque[str] = deque([start])
    while queue:
        curr = queue.popleft()
        if curr == target:
            return True
        for nxt, _, _ in adj[curr]:
            if nxt not in seen:
                seen.add(nxt)
                queue.append(nxt)
    return False


def _find_simple_path_bfs(
    nodes: List[Dict[str, Any]],
    edges: List[Dict[str, Any]],
    start: str,
    target: str,
) -> List[str]:
    """Menemukan lintasan tersisa dari `start` ke `target` pada subgraf hasil TKD-Hapus."""
    adj = build_adjacency(nodes, edges)
    parent: Dict[str, Optional[str]] = {start: None}
    queue: deque[str] = deque([start])
    while queue:
        curr = queue.popleft()
        if curr == target:
            break
        for nxt, _, _ in adj[curr]:
            if nxt not in parent:
                parent[nxt] = curr
                queue.append(nxt)
    return reconstruct_path(parent, start, target)


def tkd_hapus_shortest_path(
    graph: Dict[str, Any],
    start: str,
    target: str,
    edge_multipliers: Optional[Dict[str, float]] = None,
    blocked_edges: Optional[Iterable[str]] = None,
) -> Dict[str, Any]:
    """
    Implementasi Algoritma TKD-Hapus (Teten Kustendi, 2009) sesuai slide Kajian 3:
    1. Tentukan simpul awal (`start`) dan tujuan (`target`).
    2. Urutkan sisi aktif dari bobot PALING BESAR ke paling kecil.
    3. Hapus sisi satu per satu selama `start` dan `target` tetap terhubung
       (tidak menghapus jembatan yang memutus rute ke tujuan).
    4. Berhenti saat tidak ada lagi sisi yang dapat dihapus tanpa memutus tujuan.
    """
    nodes = graph["nodes"]
    effective_edges = compute_effective_edges(graph, edge_multipliers, blocked_edges)
    active_edges = [e for e in effective_edges if not e["blocked"]]

    if not _is_connected(nodes, active_edges, start, target):
        return {
            "start": start,
            "target": target,
            "reachable": False,
            "path": [],
            "total_time_min": float("inf"),
            "total_distance_km": float("inf"),
            "steps": [],
            "remaining_edges": [],
        }

    # Urutkan sisi berdasarkan bobot terbesar -> terkecil
    ordered_candidates = sorted(
        active_edges, key=lambda e: (-e["weight_min"], e["id"])
    )
    remaining = list(active_edges)
    removed_ids: List[str] = []
    kept_ids: List[str] = []
    steps: List[Dict[str, Any]] = []

    for step_idx, candidate in enumerate(ordered_candidates, start=1):
        trial = [e for e in remaining if e["id"] != candidate["id"]]
        if _is_connected(nodes, trial, start, target):
            remaining = trial
            removed_ids.append(candidate["id"])
            status = "DIHAPUS (tujuan tetap terhubung)"
        else:
            kept_ids.append(candidate["id"])
            status = "DIPERTAHANKAN (jembatan / memutus tujuan)"

        steps.append(
            {
                "langkah": step_idx,
                "sisi": f"{candidate['id']} ({candidate['u']}–{candidate['v']})",
                "jalan": candidate["road"],
                "bobot_mnt": candidate["weight_min"],
                "keputusan": status,
                "candidate_id": candidate["id"],
                "removed_snapshot": list(removed_ids),
                "kept_snapshot": list(kept_ids),
                "remaining_ids": [e["id"] for e in remaining],
            }
        )

    path = _find_simple_path_bfs(nodes, remaining, start, target)
    total_time, total_dist, segments = calculate_path_metrics(path, remaining)

    return {
        "start": start,
        "target": target,
        "reachable": len(path) > 0,
        "path": path,
        "total_time_min": total_time,
        "total_distance_km": total_dist,
        "segments": segments,
        "steps": steps,
        "remaining_edges": remaining,
    }
