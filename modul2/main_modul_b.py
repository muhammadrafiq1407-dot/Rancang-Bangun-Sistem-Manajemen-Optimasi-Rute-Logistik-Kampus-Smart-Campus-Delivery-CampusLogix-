"""Demo CLI Interaktif untuk Modul B CampusLogix (Graph, BFS, DFS)."""

from __future__ import annotations

import sys
import time
import unittest
import webbrowser
from pathlib import Path
from typing import Optional

from modul_b.graph import CampusGraph
from modul_b.graph_loader import POS_UTAMA, GraphLoader
from modul_b.visualizer import (
    export_interactive_html,
    render_ascii_campus_map,
    render_terminal_route_map,
)

DEFAULT_GOAL: str = "GB FST"
GREEN_PATH_MANUAL: list[str] = [
    "Gerbang",
    "Rektor",
    "Perpus",
    "Mesjid",
    "G. Tarbiyah",
    "Kedai Gopal",
    "GB FST",
]


def load_campus_graph() -> tuple[CampusGraph, str]:
    """Memuat graf dari file CSV jika tersedia, atau dari data default."""
    csv_path = Path(__file__).resolve().parent / "data" / "graf_kampus_16v_22e.csv"
    if csv_path.exists():
        try:
            return GraphLoader.load_from_csv(str(csv_path)), f"CSV ({csv_path.name})"
        except (FileNotFoundError, ValueError, OSError) as err:
            print(
                f"[Peringatan] Gagal memuat file CSV '{csv_path.name}': {err}\n"
                "[Info] Menggunakan data default kampus sebagai cadangan."
            )
    return GraphLoader.build_default_campus_graph(), "Data Default"


def print_header() -> None:
    """Menampilkan judul aplikasi CLI Modul B."""
    print("=" * 72)
    print("  CAMPUSLOGIX - MODUL B: PEMETAAN WILAYAH & PENELUSURAN RUTE KAMPUS")
    print("=" * 72)


def print_graph_info(graph: CampusGraph, source_label: str) -> None:
    """Menampilkan ringkasan metrik graf dan isi Adjacency List."""
    v = graph.num_vertices
    e = graph.num_edges
    max_edges = (v * (v - 1)) // 2
    density = (e / max_edges * 100.0) if max_edges > 0 else 0.0
    cycles = e - v + 1

    print(f"\n[Sumber Data]        : {source_label}")
    print(f"[Jenis Graf]         : Tak Berarah & Berbobot (meter)")
    print(f"[Jumlah Vertex (V)]  : {v}")
    print(f"[Jumlah Edge (E)]    : {e}")
    print(f"[Edge Maksimum]      : {max_edges}")
    print(f"[Kepadatan Graf]     : {density:.1f}% (Sparse Graph -> Adjacency List)")
    print(f"[Siklus Independen]  : {cycles}")
    print("\n--- ADJACENCY LIST (Singly Linked List per Vertex) ---")
    print(graph.display_adjacency_list())


def print_route_result(
    graph: CampusGraph,
    title: str,
    result: dict[str, object],
    elapsed_ms: float,
) -> None:
    """Menampilkan hasil penelusuran jalur BFS atau DFS."""
    print(f"\n--- {title} ---")
    if not result["found"]:
        print("Rute tidak ditemukan.")
        return

    path = result["path"]
    visit_order = result["visit_order"]
    assert isinstance(path, list)
    assert isinstance(visit_order, list)

    print(f"Rute ditemukan       : {' -> '.join(path)}")
    print(f"Jumlah transit (hop) : {result['hops']} edge")
    print(f"Total jarak          : {result['total_distance']} m")
    print(f"Node dikunjungi      : {len(visit_order)} gedung")
    print(f"Urutan kunjungan     : {' -> '.join(visit_order)}")
    print(f"Waktu eksekusi       : {elapsed_ms:.4f} ms")
    print()
    print(render_terminal_route_map(graph, path, title=title, use_color=False))
    print()
    print(render_ascii_campus_map(graph, path))


def show_bfs(graph: CampusGraph, start: str, goal: str) -> None:
    """Menjalankan dan menampilkan hasil BFS."""
    start_name = graph.resolve_vertex_name(start)
    goal_name = graph.resolve_vertex_name(goal)
    t0 = time.perf_counter()
    result = graph.bfs_shortest_hops(start_name, goal_name)
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    print_route_result(
        graph, f"HASIL BFS ({start_name} -> {goal_name})", result, elapsed_ms
    )


def show_dfs_reachability(graph: CampusGraph, start: str) -> None:
    """Menjalankan dan menampilkan hasil DFS reachability."""
    start_name = graph.resolve_vertex_name(start)
    t0 = time.perf_counter()
    result = graph.dfs_reachability(start_name)
    elapsed_ms = (time.perf_counter() - t0) * 1000.0

    visit_order = result["visit_order"]
    assert isinstance(visit_order, list)

    print(f"\n--- HASIL DFS REACHABILITY (Mulai: {start_name}) ---")
    print(f"Gedung terjangkau    : {result['reachable_count']} / {graph.num_vertices}")
    print(f"Semua terhubung      : {'Ya' if result['all_reachable'] else 'Tidak'}")
    print(f"Urutan kunjungan     : {' -> '.join(visit_order)}")
    print(f"Waktu eksekusi       : {elapsed_ms:.4f} ms")


def show_dfs_path(graph: CampusGraph, start: str, goal: str) -> None:
    """Menjalankan dan menampilkan satu rute dari DFS."""
    start_name = graph.resolve_vertex_name(start)
    goal_name = graph.resolve_vertex_name(goal)
    t0 = time.perf_counter()
    result = graph.dfs_find_path(start_name, goal_name)
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    print_route_result(
        graph, f"HASIL DFS FIND PATH ({start_name} -> {goal_name})", result, elapsed_ms
    )


def show_comparison_green_vs_bfs(graph: CampusGraph) -> None:
    """Membandingkan jalur hijau manual dengan hasil BFS untuk Gerbang -> GB FST."""
    manual_distance = graph.calculate_path_distance(GREEN_PATH_MANUAL)
    manual_hops = len(GREEN_PATH_MANUAL) - 1
    bfs_result = graph.bfs_shortest_hops(POS_UTAMA, DEFAULT_GOAL)
    bfs_path = bfs_result["path"]
    assert isinstance(bfs_path, list)

    print("\n--- PERBANDINGAN: JALUR HIJAU MANUAL VS BFS ---")
    print(f"Jalur Hijau Manual   : {' -> '.join(GREEN_PATH_MANUAL)}")
    print(f"  -> Transit / Jarak : {manual_hops} edge | {manual_distance} m")
    print(f"Hasil BFS            : {' -> '.join(bfs_path)}")
    print(f"  -> Transit / Jarak : {bfs_result['hops']} edge | {bfs_result['total_distance']} m")
    print(
        "Catatan              : BFS meminimalkan jumlah transit (edge), "
        "bukan selalu bobot meter terkecil."
    )


def generate_html_map(
    graph: CampusGraph,
    start: str = POS_UTAMA,
    goal: str = DEFAULT_GOAL,
    open_browser: bool = True,
) -> Optional[Path]:
    """Membuat file HTML/SVG interaktif peta graf kampus dan opsional membukanya."""
    try:
        start_name = graph.resolve_vertex_name(start)
        goal_name = graph.resolve_vertex_name(goal)
        output_file = Path(__file__).resolve().parent / "peta_graf_kampus.html"
        saved_path = export_interactive_html(
            graph,
            output_file,
            default_start=start_name,
            default_goal=goal_name,
            green_path=GREEN_PATH_MANUAL,
        )
    except (ValueError, OSError) as err:
        print(f"\n[Error] Gagal membuat file visualisasi HTML: {err}")
        return None

    print(f"\n[Visualisasi HTML/SVG] Berhasil dibuat: {saved_path}")
    if open_browser:
        try:
            webbrowser.open(saved_path.as_uri())
        except Exception as err:  # pragma: no cover - bergantung pada environment OS
            print(f"[Peringatan] File berhasil dibuat tetapi gagal membuka browser: {err}")
    return saved_path


def run_demo_mode(graph: CampusGraph, source_label: str) -> None:
    """Menjalankan seluruh fitur Modul B secara otomatis tanpa input pengguna."""
    print_header()
    print_graph_info(graph, source_label)
    show_bfs(graph, POS_UTAMA, DEFAULT_GOAL)
    show_dfs_reachability(graph, POS_UTAMA)
    show_dfs_path(graph, POS_UTAMA, DEFAULT_GOAL)
    show_comparison_green_vs_bfs(graph)
    generate_html_map(graph, POS_UTAMA, DEFAULT_GOAL, open_browser=False)


def run_unit_tests() -> None:
    """Menjalankan unit test Modul B dari menu CLI."""
    print("\n--- MENJALANKAN UNIT TEST MODUL B ---")
    suite = unittest.defaultTestLoader.discover(
        start_dir=str(Path(__file__).resolve().parent / "modul_b"),
        pattern="test_*.py",
    )
    runner = unittest.TextTestRunner(verbosity=2)
    runner.run(suite)


def print_available_vertices(graph: CampusGraph) -> None:
    """Menampilkan daftar seluruh nama gedung yang tersedia."""
    print("Daftar gedung tersedia:", ", ".join(graph.vertices))


def prompt_vertex(
    graph: CampusGraph,
    prompt_text: str,
    default_value: str,
) -> Optional[str]:
    """Meminta input nama gedung (tidak peka huruf besar/kecil) dengan validasi.

    Mengembalikan nama resmi gedung, atau None jika pengguna membatalkan input.
    """
    while True:
        try:
            raw = input(
                f"{prompt_text} [default: {default_value}, ketik 'batal' untuk kembali]: "
            ).strip()
        except (KeyboardInterrupt, EOFError):
            print()
            return None

        if not raw:
            return graph.resolve_vertex_name(default_value)

        if raw.casefold() in {"batal", "cancel"}:
            return None

        try:
            return graph.resolve_vertex_name(raw)
        except ValueError:
            print(f"[Error Input] Gedung '{raw}' tidak ditemukan pada graf kampus.")
            print("Pastikan ejaan nama simpul benar (huruf besar/kecil bebas).")
            print_available_vertices(graph)


def run_interactive_cli(graph: CampusGraph, source_label: str) -> None:
    """Menjalankan loop menu interaktif CLI Modul B."""
    print_header()
    while True:
        print("\nMenu Utama:")
        print("  1. Tampilkan Info Graf & Adjacency List")
        print("  2. Cari Rute Transit Minimum (BFS)")
        print("  3. Inspeksi Keterhubungan Seluruh Gedung (DFS Reachability)")
        print("  4. Cari Satu Rute (DFS Find Path)")
        print("  5. Bandingkan Jalur Hijau Manual vs BFS (Gerbang -> GB FST)")
        print("  6. Jalankan Unit Test Otomatis")
        print("  7. Buat & Buka Visualisasi Graf Interaktif (HTML/SVG)")
        print("  0. Keluar")

        try:
            choice = input("\nPilih menu (0-7): ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\n\nInput dihentikan. Terima kasih telah menggunakan CampusLogix Modul B.")
            break

        if not choice:
            print("[Error Input] Pilihan menu tidak boleh kosong. Masukkan angka 0 sampai 7.")
            continue

        if not choice.isdigit() or len(choice) > 1 or choice not in "01234567":
            print(
                f"[Error Input] Pilihan '{choice}' tidak valid. "
                "Silakan masukkan angka bulat antara 0 sampai 7."
            )
            continue

        try:
            if choice == "1":
                print_graph_info(graph, source_label)
            elif choice == "2":
                start = prompt_vertex(graph, "Gedung asal", POS_UTAMA)
                if start is None:
                    print("[Info] Input dibatalkan, kembali ke menu utama.")
                    continue
                goal = prompt_vertex(graph, "Gedung tujuan", DEFAULT_GOAL)
                if goal is None:
                    print("[Info] Input dibatalkan, kembali ke menu utama.")
                    continue
                show_bfs(graph, start, goal)
            elif choice == "3":
                start = prompt_vertex(graph, "Titik awal inspeksi", POS_UTAMA)
                if start is None:
                    print("[Info] Input dibatalkan, kembali ke menu utama.")
                    continue
                show_dfs_reachability(graph, start)
            elif choice == "4":
                start = prompt_vertex(graph, "Gedung asal", POS_UTAMA)
                if start is None:
                    print("[Info] Input dibatalkan, kembali ke menu utama.")
                    continue
                goal = prompt_vertex(graph, "Gedung tujuan", DEFAULT_GOAL)
                if goal is None:
                    print("[Info] Input dibatalkan, kembali ke menu utama.")
                    continue
                show_dfs_path(graph, start, goal)
            elif choice == "5":
                show_comparison_green_vs_bfs(graph)
            elif choice == "6":
                run_unit_tests()
            elif choice == "7":
                start = prompt_vertex(graph, "Gedung asal", POS_UTAMA)
                if start is None:
                    print("[Info] Input dibatalkan, kembali ke menu utama.")
                    continue
                goal = prompt_vertex(graph, "Gedung tujuan", DEFAULT_GOAL)
                if goal is None:
                    print("[Info] Input dibatalkan, kembali ke menu utama.")
                    continue
                generate_html_map(graph, start, goal, open_browser=True)
            elif choice == "0":
                print("\nTerima kasih telah menggunakan CampusLogix Modul B.")
                break
        except (ValueError, OSError, RuntimeError) as err:
            print(f"[Error Validasi] {err}")


def main() -> None:
    """Titik masuk utama program CLI Modul B."""
    try:
        graph, source_label = load_campus_graph()
        if "--demo" in sys.argv:
            run_demo_mode(graph, source_label)
        else:
            run_interactive_cli(graph, source_label)
    except (KeyboardInterrupt, EOFError):
        print("\nProgram dihentikan oleh pengguna.")


if __name__ == "__main__":
    main()
