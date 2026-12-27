"""Representasi Graf Berbobot dengan Adjacency List (Singly Linked List) serta BFS & DFS."""

from __future__ import annotations

from typing import Optional

from modul_b.structures import Queue, Stack


class EdgeNode:
    """Simpul sisi (edge) pada rantai Singly Linked List Adjacency List.

    Attributes:
        target_idx: Indeks vertex tujuan pada daftar vertex graf.
        weight: Bobot jarak sisi dalam satuan meter (bilangan bulat positif).
        next: Referensi ke EdgeNode tetangga berikutnya.
    """

    def __init__(
        self,
        target_idx: int,
        weight: int,
        next: Optional[EdgeNode] = None,
    ) -> None:
        """Inisialisasi simpul edge baru.

        Args:
            target_idx: Indeks vertex tujuan.
            weight: Jarak/bobot edge dalam meter.
            next: Simpul edge berikutnya dalam linked list.
        """
        self.target_idx: int = target_idx
        self.weight: int = weight
        self.next: Optional[EdgeNode] = next

    def __repr__(self) -> str:
        """Representasi teks singkat dari EdgeNode."""
        return f"EdgeNode(target_idx={self.target_idx}, weight={self.weight})"


class CampusGraph:
    """Graf peta kampus menggunakan Adjacency List berbasis Singly Linked List.

    Mendukung graf tak berarah maupun berarah, penelusuran BFS untuk rute
    dengan jumlah transit (edge) minimum, serta DFS iteratif untuk reachability
    dan pencarian jalur.
    """

    def __init__(self, directed: bool = False) -> None:
        """Inisialisasi graf kosong.

        Args:
            directed: Jika True graf bersifat berarah; default False (tak berarah).
        """
        self._vertices: list[str] = []
        self._adj: list[Optional[EdgeNode]] = []
        self._directed: bool = directed
        self._num_edges: int = 0

    @property
    def num_vertices(self) -> int:
        """Jumlah simpul (vertex) yang tersimpan dalam graf."""
        return len(self._vertices)

    @property
    def num_edges(self) -> int:
        """Jumlah jalur (edge) unik dalam graf."""
        return self._num_edges

    @property
    def directed(self) -> bool:
        """Menunjukkan apakah graf bersifat berarah."""
        return self._directed

    @property
    def vertices(self) -> list[str]:
        """Salinan daftar nama vertex untuk menjaga enkapsulasi."""
        return list(self._vertices)

    @staticmethod
    def _normalize_name(name: str) -> str:
        """Menormalisasi nama gedung agar pencarian tidak peka huruf besar/kecil.

        Args:
            name: Nama gedung mentah.

        Returns:
            Nama gedung dengan spasi dirapikan dan huruf diseragamkan (casefold).
        """
        return " ".join(name.split()).casefold()

    def _find_vertex_index(self, name: str) -> int:
        """Mencari indeks vertex berdasarkan nama tanpa membedakan huruf besar/kecil.

        Args:
            name: Nama gedung/vertex.

        Returns:
            Indeks vertex jika ditemukan, atau -1 jika tidak ada.
        """
        if not isinstance(name, str):
            return -1
        target = self._normalize_name(name)
        if not target:
            return -1
        for idx, vertex_name in enumerate(self._vertices):
            if self._normalize_name(vertex_name) == target:
                return idx
        return -1

    def _require_vertex_index(self, name: str) -> int:
        """Mengembalikan indeks vertex atau memunculkan ValueError jika tidak ada.

        Args:
            name: Nama gedung/vertex yang dicari.

        Returns:
            Indeks vertex yang valid.

        Raises:
            ValueError: Jika nama gedung kosong atau tidak terdaftar di graf.
        """
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Nama gedung tidak boleh kosong.")
        idx = self._find_vertex_index(name)
        if idx == -1:
            raise ValueError(f"Gedung tidak ditemukan: {name.strip()}")
        return idx

    def resolve_vertex_name(self, name: str) -> str:
        """Mengembalikan nama resmi vertex dari input tanpa membedakan kapitalisasi.

        Args:
            name: Nama gedung dari input pengguna.

        Returns:
            Nama resmi (kanonis) gedung seperti yang tersimpan di graf.

        Raises:
            ValueError: Jika nama gedung kosong atau tidak terdaftar di graf.
        """
        idx = self._require_vertex_index(name)
        return self._vertices[idx]

    def _append_edge_node(self, src_idx: int, dst_idx: int, weight: int) -> None:
        """Menambahkan EdgeNode di akhir rantai linked list adjacency milik src_idx.

        Penambahan di akhir menjaga urutan tetangga tetap sesuai urutan input.

        Args:
            src_idx: Indeks vertex asal.
            dst_idx: Indeks vertex tujuan.
            weight: Bobot jarak dalam meter.
        """
        new_node = EdgeNode(dst_idx, weight)
        head = self._adj[src_idx]
        if head is None:
            self._adj[src_idx] = new_node
            return

        current = head
        while current.next is not None:
            current = current.next
        current.next = new_node

    def _get_edge_weight(self, src_idx: int, dst_idx: int) -> Optional[int]:
        """Mengambil bobot edge dari src_idx ke dst_idx jika ada.

        Args:
            src_idx: Indeks vertex asal.
            dst_idx: Indeks vertex tujuan.

        Returns:
            Bobot edge (int) jika terhubung, atau None jika tidak ada sisi.
        """
        current = self._adj[src_idx]
        while current is not None:
            if current.target_idx == dst_idx:
                return current.weight
            current = current.next
        return None

    def _reconstruct_path(self, parent: list[int], start_idx: int, goal_idx: int) -> list[str]:
        """Merekonstruksi jalur nama gedung dari larik parent BFS/DFS.

        Args:
            parent: Larik pendahulu untuk setiap vertex.
            start_idx: Indeks vertex awal.
            goal_idx: Indeks vertex tujuan.

        Returns:
            Daftar nama gedung berurutan dari start ke goal.
        """
        reversed_path: list[str] = []
        current_idx = goal_idx
        while current_idx != -1:
            reversed_path.append(self._vertices[current_idx])
            if current_idx == start_idx:
                break
            current_idx = parent[current_idx]
        reversed_path.reverse()
        return reversed_path

    def add_vertex(self, name: str) -> int:
        """Menambahkan gedung (vertex) baru ke graf jika belum ada.

        Args:
            name: Nama gedung/vertex yang akan ditambahkan.

        Returns:
            Indeks vertex yang baru ditambahkan atau yang sudah ada.

        Raises:
            ValueError: Jika nama gedung kosong.
        """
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

    def add_edge(self, src: str, dst: str, weight: int) -> None:
        """Menambahkan jalur berbobot (edge) antara dua gedung yang sudah ada.

        Args:
            src: Nama gedung asal.
            dst: Nama gedung tujuan.
            weight: Jarak jalur dalam satuan meter (harus > 0).

        Raises:
            ValueError: Jika salah satu gedung tidak ditemukan atau weight <= 0.
        """
        src_idx = self._require_vertex_index(src)
        dst_idx = self._require_vertex_index(dst)
        if isinstance(weight, bool) or not isinstance(weight, int) or weight <= 0:
            raise ValueError("Jarak jalur harus berupa bilangan bulat lebih dari 0 meter.")

        self._append_edge_node(src_idx, dst_idx, weight)
        if not self._directed:
            self._append_edge_node(dst_idx, src_idx, weight)
        self._num_edges += 1

    def get_neighbors(self, name: str) -> list[tuple[str, int]]:
        """Mengembalikan daftar tetangga langsung beserta bobot jaraknya.

        Args:
            name: Nama gedung yang diperiksa.

        Returns:
            Daftar tuple (nama_tetangga, bobot_meter).

        Raises:
            ValueError: Jika gedung tidak ditemukan di graf.
        """
        idx = self._require_vertex_index(name)
        neighbors: list[tuple[str, int]] = []
        current = self._adj[idx]
        while current is not None:
            neighbors.append((self._vertices[current.target_idx], current.weight))
            current = current.next
        return neighbors

    def calculate_path_distance(self, path: list[str]) -> int:
        """Menghitung total jarak (meter) dari sebuah urutan jalur gedung.

        Args:
            path: Daftar nama gedung yang dilewati secara berurutan.

        Returns:
            Total bobot jarak dalam meter (0 jika jalur berisi 0 atau 1 gedung).

        Raises:
            ValueError: Jika ada gedung tidak dikenal atau pasangan berurutan
                tidak terhubung oleh edge.
        """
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

    def bfs_shortest_hops(self, start: str, goal: str) -> dict[str, object]:
        """Mencari rute dengan jumlah transit (edge) minimum menggunakan BFS.

        Args:
            start: Nama gedung asal.
            goal: Nama gedung tujuan.

        Returns:
            Dictionary berisi:
                - found (bool): True jika jalur ditemukan.
                - path (list[str]): Rute dari start ke goal.
                - hops (int): Jumlah transit (edge) pada rute.
                - total_distance (int): Total jarak rute dalam meter.
                - visit_order (list[str]): Urutan kunjungan simpul selama BFS.

        Raises:
            ValueError: Jika start atau goal tidak ditemukan di graf.
        """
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

    def dfs_reachability(self, start: str) -> dict[str, object]:
        """Menelusuri seluruh gedung yang dapat dijangkau dengan DFS iteratif.

        Args:
            start: Nama gedung titik awal inspeksi.

        Returns:
            Dictionary berisi:
                - visit_order (list[str]): Urutan kunjungan vertex tanpa duplikasi.
                - reachable_count (int): Jumlah vertex yang berhasil dijangkau.
                - all_reachable (bool): True jika seluruh vertex graf terjangkau.

        Raises:
            ValueError: Jika start tidak ditemukan di graf.
        """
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

    def dfs_find_path(self, start: str, goal: str) -> dict[str, object]:
        """Mencari satu rute dari start ke goal menggunakan DFS iteratif.

        DFS tidak menjamin jumlah transit minimum maupun jarak terpendek.

        Args:
            start: Nama gedung asal.
            goal: Nama gedung tujuan.

        Returns:
            Dictionary berisi:
                - found (bool): True jika jalur ditemukan.
                - path (list[str]): Satu rute yang ditemukan DFS.
                - hops (int): Jumlah transit (edge) pada rute.
                - total_distance (int): Total jarak rute dalam meter.
                - visit_order (list[str]): Urutan kunjungan simpul selama DFS.

        Raises:
            ValueError: Jika start atau goal tidak ditemukan di graf.
        """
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

    def display_adjacency_list(self) -> str:
        """Membentuk representasi teks dari seluruh Adjacency List graf.

        Returns:
            String multi-baris menampilkan setiap vertex beserta tetangga dan bobotnya.
        """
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
