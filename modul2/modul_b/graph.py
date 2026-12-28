
from __future__ import annotations

from typing import Optional

from modul_b.structures import Queue, Stack


# Fungsi: Node sisi untuk adjacency list.
class EdgeNode:

    # Fungsi: Menginisialisasi objek dengan parameter awal.
    def __init__(
        self,
        target_idx: int,
        weight: int,
        next: Optional[EdgeNode] = None,
    ) -> None:
        self.target_idx: int = target_idx
        self.weight: int = weight
        self.next: Optional[EdgeNode] = next

    # Fungsi: Representasi teks objek untuk debugging.
    def __repr__(self) -> str:
        return f"EdgeNode(target_idx={self.target_idx}, weight={self.weight})"


# Fungsi: Graf kampus berbasis adjacency list.
class CampusGraph:

    # Fungsi: Menginisialisasi objek dengan parameter awal.
    def __init__(self, directed: bool = False) -> None:
        self._vertices: list[str] = []
        self._adj: list[Optional[EdgeNode]] = []
        self._directed: bool = directed
        self._num_edges: int = 0

    # Fungsi: Properti jumlah simpul.
    @property
    def num_vertices(self) -> int:
        return len(self._vertices)

    # Fungsi: Properti jumlah sisi.
    @property
    def num_edges(self) -> int:
        return self._num_edges

    # Fungsi: Properti apakah graf berarah.
    @property
    def directed(self) -> bool:
        return self._directed

    # Fungsi: Properti daftar nama simpul.
    @property
    def vertices(self) -> list[str]:
        return list(self._vertices)

    # Fungsi: Menormalkan nama simpul.
    @staticmethod
    def _normalize_name(name: str) -> str:
        return " ".join(name.split()).casefold()

    # Fungsi: Mencari indeks simpul (None/-1 jika tidak ada).
    def _find_vertex_index(self, name: str) -> int:
        if not isinstance(name, str):
            return -1
        target = self._normalize_name(name)
        if not target:
            return -1
        for idx, vertex_name in enumerate(self._vertices):
            if self._normalize_name(vertex_name) == target:
                return idx
        return -1

    # Fungsi: Mengambil indeks simpul, error jika tidak ada.
    def _require_vertex_index(self, name: str) -> int:
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Nama gedung tidak boleh kosong.")
        idx = self._find_vertex_index(name)
        if idx == -1:
            raise ValueError(f"Gedung tidak ditemukan: {name.strip()}")
        return idx

    # Fungsi: Mengubah input nama menjadi nama simpul resmi.
    def resolve_vertex_name(self, name: str) -> str:
        idx = self._require_vertex_index(name)
        return self._vertices[idx]

    # Fungsi: Menambah node sisi ke adjacency list.
    def _append_edge_node(self, src_idx: int, dst_idx: int, weight: int) -> None:
        new_node = EdgeNode(dst_idx, weight)
        head = self._adj[src_idx]
        if head is None:
            self._adj[src_idx] = new_node
            return

        current = head
        while current.next is not None:
            current = current.next
        current.next = new_node

    # Fungsi: Mengambil bobot sisi antara dua simpul.
    def _get_edge_weight(self, src_idx: int, dst_idx: int) -> Optional[int]:
        current = self._adj[src_idx]
        while current is not None:
            if current.target_idx == dst_idx:
                return current.weight
            current = current.next
        return None

    # Fungsi: Menyusun jalur dari array parent.
    def _reconstruct_path(self, parent: list[int], start_idx: int, goal_idx: int) -> list[str]:
        reversed_path: list[str] = []
        current_idx = goal_idx
        while current_idx != -1:
            reversed_path.append(self._vertices[current_idx])
            if current_idx == start_idx:
                break
            current_idx = parent[current_idx]
        reversed_path.reverse()
        return reversed_path

    # Fungsi: Menambah simpul baru.
    def add_vertex(self, name: str) -> int:
        if not isinstance(name, str):
            raise ValueError("Nama gedung harus berupa teks.")
        cleaned_name = " ".join(name.split())
        if not cleaned_name:
            raise ValueError("Nama gedung tidak boleh kosong.")

        existing_idx = self._find_vertex_index(cleaned_name)
        if existing_idx != -1:
            return existing_idx

        self._vertices.append(cleaned_name)
        self._adj.append(None)
        return len(self._vertices) - 1

    # Fungsi: Menambah sisi berbobot antar simpul.
    def add_edge(self, src: str, dst: str, weight: int) -> None:
        src_idx = self._require_vertex_index(src)
        dst_idx = self._require_vertex_index(dst)
        if isinstance(weight, bool) or not isinstance(weight, int) or weight <= 0:
            raise ValueError("Jarak jalur harus berupa bilangan bulat lebih dari 0 meter.")

        self._append_edge_node(src_idx, dst_idx, weight)
        if not self._directed:
            self._append_edge_node(dst_idx, src_idx, weight)
        self._num_edges += 1

    # Fungsi: Mengambil tetangga suatu simpul beserta bobot.
    def get_neighbors(self, name: str) -> list[tuple[str, int]]:
        idx = self._require_vertex_index(name)
        neighbors: list[tuple[str, int]] = []
        current = self._adj[idx]
        while current is not None:
            neighbors.append((self._vertices[current.target_idx], current.weight))
            current = current.next
        return neighbors

    # Fungsi: Menghitung total jarak sebuah jalur.
    def calculate_path_distance(self, path: list[str]) -> int:
        if len(path) <= 1:
            if len(path) == 1:
                self._require_vertex_index(path[0])
            return 0

        total_distance = 0
        for i in range(len(path) - 1):
            u_idx = self._require_vertex_index(path[i])
            v_idx = self._require_vertex_index(path[i + 1])
            weight = self._get_edge_weight(u_idx, v_idx)
            if weight is None:
                raise ValueError(
                    f"Tidak ada jalur langsung antara '{path[i]}' dan '{path[i + 1]}'."
                )
            total_distance += weight
        return total_distance

    # Fungsi: BFS: mencari jalur dengan jumlah hop paling sedikit.
    def bfs_shortest_hops(self, start: str, goal: str) -> dict[str, object]:
        start_idx = self._require_vertex_index(start)
        goal_idx = self._require_vertex_index(goal)

        if start_idx == goal_idx:
            return {
                "found": True,
                "path": [self._vertices[start_idx]],
                "hops": 0,
                "total_distance": 0,
                "visit_order": [self._vertices[start_idx]],
            }

        visited: list[bool] = [False] * self.num_vertices
        parent: list[int] = [-1] * self.num_vertices
        visit_order: list[str] = []

        queue = Queue()
        visited[start_idx] = True
        queue.enqueue(start_idx)

        found = False
        while not queue.is_empty():
            u_idx = queue.dequeue()
            visit_order.append(self._vertices[u_idx])

            if u_idx == goal_idx:
                found = True
                break

            current = self._adj[u_idx]
            while current is not None:
                v_idx = current.target_idx
                if not visited[v_idx]:
                    visited[v_idx] = True
                    parent[v_idx] = u_idx
                    queue.enqueue(v_idx)
                current = current.next

        if not found:
            return {
                "found": False,
                "path": [],
                "hops": -1,
                "total_distance": -1,
                "visit_order": visit_order,
            }

        path = self._reconstruct_path(parent, start_idx, goal_idx)
        return {
            "found": True,
            "path": path,
            "hops": len(path) - 1,
            "total_distance": self.calculate_path_distance(path),
            "visit_order": visit_order,
        }

    # Fungsi: DFS: mencari semua simpul yang terjangkau.
    def dfs_reachability(self, start: str) -> dict[str, object]:
        start_idx = self._require_vertex_index(start)
        visited: list[bool] = [False] * self.num_vertices
        visit_order: list[str] = []

        stack = Stack()
        stack.push(start_idx)

        while not stack.is_empty():
            u_idx = stack.pop()
            if visited[u_idx]:
                continue

            visited[u_idx] = True
            visit_order.append(self._vertices[u_idx])

            # Kumpulkan tetangga lalu push terbalik agar urutan DFS mengikuti urutan edge.
            neighbors: list[int] = []
            current = self._adj[u_idx]
            while current is not None:
                if not visited[current.target_idx]:
                    neighbors.append(current.target_idx)
                current = current.next

            for v_idx in reversed(neighbors):
                stack.push(v_idx)

        reachable_count = len(visit_order)
        return {
            "visit_order": visit_order,
            "reachable_count": reachable_count,
            "all_reachable": reachable_count == self.num_vertices,
        }

    # Fungsi: DFS: mencari sebuah jalur ke tujuan.
    def dfs_find_path(self, start: str, goal: str) -> dict[str, object]:
        start_idx = self._require_vertex_index(start)
        goal_idx = self._require_vertex_index(goal)

        if start_idx == goal_idx:
            return {
                "found": True,
                "path": [self._vertices[start_idx]],
                "hops": 0,
                "total_distance": 0,
                "visit_order": [self._vertices[start_idx]],
            }

        visited: list[bool] = [False] * self.num_vertices
        parent: list[int] = [-1] * self.num_vertices
        visit_order: list[str] = []

        stack = Stack()
        stack.push(start_idx)

        found = False
        while not stack.is_empty():
            u_idx = stack.pop()
            if visited[u_idx]:
                continue

            visited[u_idx] = True
            visit_order.append(self._vertices[u_idx])

            if u_idx == goal_idx:
                found = True
                break

            neighbors: list[int] = []
            current = self._adj[u_idx]
            while current is not None:
                v_idx = current.target_idx
                if not visited[v_idx]:
                    neighbors.append(v_idx)
                current = current.next

            for v_idx in reversed(neighbors):
                if parent[v_idx] == -1 and v_idx != start_idx:
                    parent[v_idx] = u_idx
                stack.push(v_idx)

        if not found:
            return {
                "found": False,
                "path": [],
                "hops": -1,
                "total_distance": -1,
                "visit_order": visit_order,
            }

        path = self._reconstruct_path(parent, start_idx, goal_idx)
        return {
            "found": True,
            "path": path,
            "hops": len(path) - 1,
            "total_distance": self.calculate_path_distance(path),
            "visit_order": visit_order,
        }

    # Fungsi: Menampilkan adjacency list dalam teks.
    def display_adjacency_list(self) -> str:
        lines: list[str] = []
        for idx, vertex_name in enumerate(self._vertices):
            edge_texts: list[str] = []
            current = self._adj[idx]
            while current is not None:
                neighbor_name = self._vertices[current.target_idx]
                edge_texts.append(f"{neighbor_name} ({current.weight} m)")
                current = current.next
            joined = " -> ".join(edge_texts) if edge_texts else "(tidak ada jalur)"
            lines.append(f"[{idx:02d}] {vertex_name:<12} : {joined}")
        return "\n".join(lines)
