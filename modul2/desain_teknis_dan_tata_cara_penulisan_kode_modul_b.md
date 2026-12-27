# Modul B — Desain Teknis & Tata Cara Penulisan Kode (`CampusLogix`)

Dokumen ini menjadi panduan implementasi kode Python berbasis **Object-Oriented Programming (OOP)** untuk **Modul B: Pemetaan Wilayah & Penelusuran Rute Kampus Berbasis Graph**, selaras dengan standar penulisan kode Modul A.

---

## 1. Lingkungan & Batasan *Library*

* **Bahasa:** Python 3.10+
* **Paradigma:** **Object-Oriented Programming (OOP)** penuh — seluruh struktur data bantu (`Queue`, `Stack`, `EdgeNode`), graf (`CampusGraph`), dan hasil penelusuran dibungkus dalam kelas yang kohesif.
* **Ketergantungan:** Kode inti graf wajib **murni *Python Standard Library*** (`typing`, `csv`, `time`). **Dilarang** memakai *library* graf seperti `networkx` untuk menjalankan BFS/DFS agar syarat *from scratch* terpenuhi sepenuhnya.

---

## 2. Penerapan Prinsip OOP pada Modul B

1. **Enkapsulasi (*Encapsulation*):**
   * Atribut internal `CampusGraph` dibuat *private/protected* (`_vertices`, `_adj`, `_num_vertices`, `_num_edges`).
   * Akses informasi jumlah simpul/sisi disediakan melalui `@property` (`num_vertices`, `num_edges`).
2. **Komposisi (*Composition*):**
   * `CampusGraph` **memiliki** array `_adj` berisi rantai `EdgeNode` (*Adjacency List* berbasis *Singly Linked List*).
   * Traversal BFS dan DFS **menggunakan** objek `Queue` dan `Stack` mandiri.
3. **Tanggung Jawab Tunggal (*Single Responsibility*):**
   * `Queue` dan `Stack` hanya mengatur antrean/tumpukan berbasis Linked List (dapat dipakai ulang untuk antrean pengiriman harian di **Modul C**).
   * `CampusGraph` hanya mengelola representasi graf, penambahan vertex/edge, serta algoritma BFS/DFS.
   * `GraphLoader` khusus memuat daftar 16 vertex & 22 edge dari data peta kampus.
4. **Pemisahan Logika & Antarmuka:**
   * Seluruh kelas domain (`EdgeNode`, `Queue`, `Stack`, `CampusGraph`) **bebas dari perintah `print()` dan `input()`**. Tampilan CLI hanya ditaruh di `main_modul_b.py`.

---

## 3. Struktur Folder & Pemecahan File

```text
campuslogix/
├── data/
│   ├── paket_dummy_1500.csv       # Dataset Modul A (sinkron dengan 16 gedung)
│   └── graf_kampus_16v_22e.csv    # Data 22 edge berbobot sesuai graf sd.jpeg
├── modul_b/
│   ├── __init__.py
│   ├── structures.py              # Kelas LinkedNode, Queue (FIFO), Stack (LIFO)
│   ├── graph.py                   # Kelas EdgeNode & CampusGraph (Adjacency List + BFS + DFS)
│   ├── graph_loader.py            # Kelas GraphLoader (muat 16 vertex & 22 edge)
│   └── test_graph.py              # Unit test mandiri untuk BFS, DFS, & edge case
└── main_modul_b.py                # Demo CLI Modul B (semua print/input di sini)
```

---

## 4. Rancangan Daftar Kelas & Method Utama

| File | Kelas | Atribut Inti | Method Publik Utama |
| :--- | :--- | :--- | :--- |
| `structures.py` | `LinkedNode` | `data: int`, `next: Optional[LinkedNode]` | `__repr__() -> str` |
| `structures.py` | `Queue` | `_front`, `_rear`, `_size` | `enqueue(data: int) -> None`, `dequeue() -> int`, `is_empty() -> bool`, `size` (`@property`) |
| `structures.py` | `Stack` | `_top`, `_size` | `push(data: int) -> None`, `pop() -> int`, `is_empty() -> bool`, `size` (`@property`) |
| `graph.py` | `EdgeNode` | `target_idx: int`, `weight: int`, `next: Optional[EdgeNode]` | `__repr__() -> str` |
| `graph.py` | `CampusGraph` | `_vertices`, `_adj`, `_directed`, `_num_edges` | `add_vertex(name: str) -> int`, `add_edge(src: str, dst: str, weight: int) -> None`, `get_neighbors(name: str) -> list[tuple[str, int]]`, `bfs_shortest_hops(start: str, goal: str) -> dict`, `dfs_reachability(start: str) -> dict`, `dfs_find_path(start: str, goal: str) -> dict`, `calculate_path_distance(path: list[str]) -> int`, `display_adjacency_list() -> str` |
| `graph_loader.py` | `GraphLoader` | — | `build_default_campus_graph() -> CampusGraph` (`@staticmethod`), `load_from_csv(path: str) -> CampusGraph` (`@staticmethod`) |

### Format *Return Dictionary* untuk BFS & DFS
* `bfs_shortest_hops(start, goal)` mengembalikan:
  ```python
  {
      "found": True,
      "path": ["Gerbang", ... , "GB FST"],
      "hops": 5,                 # jumlah edge/transit
      "total_distance": 730,     # total bobot meter
      "visit_order": [...],      # urutan kunjungan node
  }
  ```
* `dfs_reachability(start)` mengembalikan:
  ```python
  {
      "visit_order": [...],      # urutan kunjungan 16 gedung
      "reachable_count": 16,
      "all_reachable": True,
  }
  ```

---

## 5. Konvensi Penamaan, *Type Hints*, & Validasi

* **PEP 8:** Kelas memakai `PascalCase`, method/atribut memakai `snake_case`, konstanta memakai `UPPER_SNAKE_CASE` (`POS_UTAMA = "Gerbang"`).
* **Type Hints & Docstring:** Seluruh method wajib memiliki *type hints* dan *docstring* singkat bergaya Google Style.
* **Validasi Input:**
  * Jika nama vertex tidak ditemukan saat `add_edge`, `bfs_shortest_hops`, atau `dfs_reachability` $\rightarrow$ `raise ValueError(f"Gedung tidak ditemukan: {name}")`.
  * Jika bobot edge $\le 0$ $\rightarrow$ `raise ValueError("Jarak jalur harus lebih dari 0 meter.")`.
  * Jika `start == goal` pada BFS $\rightarrow$ kembalikan `path: [start]`, `hops: 0`, `total_distance: 0`.
  * Jika `dequeue()` atau `pop()` dipanggil saat kosong $\rightarrow$ `raise IndexError(...)`.

---

## 6. Sinkronisasi dengan Modul A (`gedung_tujuan`)

Agar integrasi **Modul C** berjalan mulus tanpa *mismatch* nama gedung:
* Daftar 16 vertex di Modul B (`Gerbang`, `Rektor`, `Perpus`, `G. Dekom`, `G. Fekonsos`, `G. FEIS`, `G. Psikolog`, `Lap. Voly`, `R. Hantu`, `G. Fashum`, `GB FST`, `Mesjid`, `Lab`, `IC`, `G. Tarbiyah`, `Kedai Gopal`) dipakai sebagai daftar tujuan paket pada `PaketGenerator` di Modul A (kecuali `Gerbang` jika `Gerbang` dikhususkan sebagai Pos Utama pengirim).

---

## 7. Daftar Uji Wajib (`test_graph.py`)

1. **Integritas struktur graf:** Pastikan `graph.num_vertices == 16` dan `graph.num_edges == 22`.
2. **BFS kasus normal (`Gerbang` $\rightarrow$ `GB FST`):** Pastikan `found == True`, jalur valid (setiap pasangan berurutan memiliki edge di graf), serta jumlah `hops` benar-benar minimum.
3. **BFS kasus `start == goal`:** Mengembalikan `hops == 0`, `total_distance == 0`, `path == ["Gerbang"]`.
4. **DFS *reachability*:** Mulai dari `Gerbang`, pastikan seluruh 16 gedung terkunjungi tanpa duplikasi (`len(visit_order) == 16`).
5. **Validasi error:** Memastikan vertex fiktif (misal `"Gedung Z"`) memunculkan `ValueError`.