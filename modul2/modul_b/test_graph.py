"""Unit test mandiri untuk Modul B (Queue, Stack, CampusGraph, BFS, DFS, GraphLoader)."""

from __future__ import annotations

import unittest
from pathlib import Path

from modul_b.graph import CampusGraph
from modul_b.graph_loader import DEFAULT_VERTICES, POS_UTAMA, GraphLoader
from modul_b.structures import Queue, Stack


class TestLinearStructures(unittest.TestCase):
    """Pengujian Queue (FIFO) dan Stack (LIFO) berbasis Linked List."""

    def test_queue_fifo_order(self) -> None:
        """Queue harus mengeluarkan elemen sesuai urutan masuk (FIFO)."""
        queue = Queue()
        self.assertTrue(queue.is_empty())
        queue.enqueue(10)
        queue.enqueue(20)
        queue.enqueue(30)
        self.assertEqual(queue.size, 3)
        self.assertEqual(queue.dequeue(), 10)
        self.assertEqual(queue.dequeue(), 20)
        self.assertEqual(queue.dequeue(), 30)
        self.assertTrue(queue.is_empty())
        self.assertEqual(queue.size, 0)

    def test_queue_empty_raises_index_error(self) -> None:
        """dequeue() saat Queue kosong harus memunculkan IndexError."""
        queue = Queue()
        with self.assertRaises(IndexError):
            queue.dequeue()

    def test_stack_lifo_order(self) -> None:
        """Stack harus mengeluarkan elemen terbalik dari urutan masuk (LIFO)."""
        stack = Stack()
        self.assertTrue(stack.is_empty())
        stack.push(1)
        stack.push(2)
        stack.push(3)
        self.assertEqual(stack.size, 3)
        self.assertEqual(stack.pop(), 3)
        self.assertEqual(stack.pop(), 2)
        self.assertEqual(stack.pop(), 1)
        self.assertTrue(stack.is_empty())
        self.assertEqual(stack.size, 0)

    def test_stack_empty_raises_index_error(self) -> None:
        """pop() saat Stack kosong harus memunculkan IndexError."""
        stack = Stack()
        with self.assertRaises(IndexError):
            stack.pop()


class TestCampusGraph(unittest.TestCase):
    """Pengujian integritas struktur graf, BFS, DFS, dan validasi input."""

    def setUp(self) -> None:
        """Siapkan graf kampus default sebelum setiap pengujian."""
        self.graph = GraphLoader.build_default_campus_graph()

    def test_graph_structure_integrity(self) -> None:
        """Graf default harus memiliki tepat 16 vertex dan 22 edge."""
        self.assertEqual(self.graph.num_vertices, 16)
        self.assertEqual(self.graph.num_edges, 22)
        self.assertEqual(self.graph.vertices, DEFAULT_VERTICES)

    def test_bfs_normal_case_gerbang_to_gb_fst(self) -> None:
        """BFS dari Gerbang ke GB FST harus menemukan jalur valid dengan hops minimum."""
        result = self.graph.bfs_shortest_hops(POS_UTAMA, "GB FST")
        self.assertTrue(result["found"])

        path = result["path"]
        assert isinstance(path, list)
        self.assertEqual(path[0], POS_UTAMA)
        self.assertEqual(path[-1], "GB FST")
        self.assertEqual(result["hops"], len(path) - 1)
        self.assertEqual(result["hops"], 5)

        # Pastikan setiap pasangan berurutan memiliki edge di graf.
        expected_distance = self.graph.calculate_path_distance(path)
        self.assertEqual(result["total_distance"], expected_distance)

        # Bandingkan dengan rute hijau manual (6 transit, 750 m).
        green_path = [
            "Gerbang",
            "Rektor",
            "Perpus",
            "Mesjid",
            "G. Tarbiyah",
            "Kedai Gopal",
            "GB FST",
        ]
        self.assertLess(result["hops"], len(green_path) - 1)
        self.assertEqual(self.graph.calculate_path_distance(green_path), 750)

    def test_bfs_start_equals_goal(self) -> None:
        """BFS dengan start == goal harus mengembalikan hops=0 dan total_distance=0."""
        result = self.graph.bfs_shortest_hops(POS_UTAMA, POS_UTAMA)
        self.assertTrue(result["found"])
        self.assertEqual(result["path"], [POS_UTAMA])
        self.assertEqual(result["hops"], 0)
        self.assertEqual(result["total_distance"], 0)

    def test_dfs_reachability_all_16_vertices_unique(self) -> None:
        """DFS reachability dari Gerbang harus mengunjungi 16 gedung tanpa duplikasi."""
        result = self.graph.dfs_reachability(POS_UTAMA)
        visit_order = result["visit_order"]
        assert isinstance(visit_order, list)

        self.assertEqual(len(visit_order), 16)
        self.assertEqual(len(set(visit_order)), 16)
        self.assertEqual(result["reachable_count"], 16)
        self.assertTrue(result["all_reachable"])
        self.assertEqual(visit_order[0], POS_UTAMA)

    def test_dfs_find_path_valid(self) -> None:
        """DFS find path dari Gerbang ke GB FST harus menghasilkan jalur valid."""
        result = self.graph.dfs_find_path(POS_UTAMA, "GB FST")
        self.assertTrue(result["found"])
        path = result["path"]
        assert isinstance(path, list)
        self.assertEqual(path[0], POS_UTAMA)
        self.assertEqual(path[-1], "GB FST")
        self.assertEqual(result["hops"], len(path) - 1)
        self.assertEqual(result["total_distance"], self.graph.calculate_path_distance(path))

    def test_invalid_vertex_raises_value_error(self) -> None:
        """Vertex fiktif harus memunculkan ValueError pada operasi graf."""
        with self.assertRaises(ValueError):
            self.graph.bfs_shortest_hops(POS_UTAMA, "Gedung Z")
        with self.assertRaises(ValueError):
            self.graph.dfs_reachability("Gedung Z")
        with self.assertRaises(ValueError):
            self.graph.add_edge(POS_UTAMA, "Gedung Z", 100)
        with self.assertRaises(ValueError):
            self.graph.get_neighbors("Gedung Z")
        with self.assertRaises(ValueError):
            self.graph.resolve_vertex_name("   ")

    def test_case_insensitive_vertex_lookup(self) -> None:
        """Pencarian vertex tidak boleh membedakan huruf besar/kecil dan spasi ganda."""
        self.assertEqual(self.graph.resolve_vertex_name("gerbang"), "Gerbang")
        self.assertEqual(self.graph.resolve_vertex_name("GERBANG"), "Gerbang")
        self.assertEqual(self.graph.resolve_vertex_name("  gb   fst "), "GB FST")

        bfs_res = self.graph.bfs_shortest_hops("gerbang", "gb fst")
        self.assertTrue(bfs_res["found"])
        path = bfs_res["path"]
        assert isinstance(path, list)
        self.assertEqual(path[0], "Gerbang")
        self.assertEqual(path[-1], "GB FST")

        dfs_reach = self.graph.dfs_reachability("g. dekom")
        self.assertTrue(dfs_reach["all_reachable"])
        self.assertEqual(dfs_reach["visit_order"][0], "G. Dekom")

        # add_vertex tidak boleh membuat duplikat yang hanya berbeda kapitalisasi.
        idx_existing = self.graph.add_vertex("gerbang")
        self.assertEqual(idx_existing, 0)
        self.assertEqual(self.graph.num_vertices, 16)

    def test_invalid_edge_weight_raises_value_error(self) -> None:
        """Bobot edge <= 0 atau non-integer harus memunculkan ValueError."""
        with self.assertRaises(ValueError):
            self.graph.add_edge("Gerbang", "Rektor", 0)
        with self.assertRaises(ValueError):
            self.graph.add_edge("Gerbang", "Rektor", -50)
        with self.assertRaises(ValueError):
            self.graph.add_edge("Gerbang", "Rektor", True)  # type: ignore[arg-type]

    def test_disconnected_graph_not_found(self) -> None:
        """BFS dan DFS pada graf terputus harus melaporkan tidak ditemukan/tidak penuh."""
        disconnected = CampusGraph()
        disconnected.add_vertex("A")
        disconnected.add_vertex("B")
        disconnected.add_vertex("C")
        disconnected.add_edge("A", "B", 50)

        bfs_res = disconnected.bfs_shortest_hops("A", "C")
        self.assertFalse(bfs_res["found"])
        self.assertEqual(bfs_res["path"], [])

        dfs_reach = disconnected.dfs_reachability("A")
        self.assertEqual(dfs_reach["reachable_count"], 2)
        self.assertFalse(dfs_reach["all_reachable"])

    def test_load_from_csv_matches_default(self) -> None:
        """Graf yang dimuat dari CSV harus memiliki jumlah vertex dan edge yang sama."""
        csv_path = Path(__file__).resolve().parent.parent / "data" / "graf_kampus_16v_22e.csv"
        loaded = GraphLoader.load_from_csv(str(csv_path))
        self.assertEqual(loaded.num_vertices, 16)
        self.assertEqual(loaded.num_edges, 22)
        self.assertEqual(set(loaded.vertices), set(DEFAULT_VERTICES))


if __name__ == "__main__":
    unittest.main(verbosity=2)
