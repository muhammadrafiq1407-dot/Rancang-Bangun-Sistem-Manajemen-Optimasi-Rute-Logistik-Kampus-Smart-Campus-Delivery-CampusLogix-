# CampusLogix — Smart Campus Delivery

Rancang bangun sistem manajemen inventaris paket dan penelusuran rute logistik kampus berbasis **Python** dan **Object-Oriented Programming (OOP)** dengan seluruh struktur data inti diimplementasikan *from scratch* (tanpa `dict`/`set`/`list.pop(0)` untuk penyimpanan internal maupun pustaka eksternal).

- **Konteks Akademik:** Proyek 2 (UAS) Mata Kuliah Struktur Data
- **Program Studi:** Teknik Informatika, Fakultas Sains dan Teknologi, UIN Sultan Syarif Kasim Riau, Pekanbaru
- **Pengembang:** Muhammad Rafiq Al-Ghifari
- **Sasaran Pengguna:** Mahasiswa, dosen, staf kampus, petugas logistik/kurir, dan developer/pengajar

---

## Arsitektur Sistem & Alur Kerja Terpadu

CampusLogix menggabungkan tiga modul utama melalui kelas orkestrator `CampusLogixSystem` (`modul3/modul_c/system.py`) yang menerapkan komposisi (*has-a*):

1. **Modul A (`HashTable`)** berperan sebagai *single source of truth* untuk seluruh paket aktif.
2. **Modul B (`CampusGraph`)** menyimpan topologi 16 gedung dan 22 jalur kampus berbobot jarak (meter) serta menyediakan BFS dan DFS iteratif.
3. **Modul C (`CampusLogixSystem`)** memakai ulang `Queue` dan `Stack` berbasis *Singly Linked List* dari `modul2/modul_b/structures.py` untuk antrean pengiriman harian dan riwayat log audit.

```mermaid
flowchart LR
    A[Input / Dequeue Nomor Resi] --> B[HashTable.search<br/>Ambil Gedung Tujuan]
    B -->|Ditemukan| C[CampusGraph.bfs_shortest_hops<br/>dari Gerbang + Total Jarak m]
    B -->|Tidak Ada| X[Lewati Stale Entry /<br/>Laporkan Tidak Ditemukan]
    C --> D[Queue FIFO Pengiriman<br/>atau Pembaruan Status]
    D --> E[Stack.push LogEntry<br/>Selesai / Dibatalkan]
    E --> F[HashTable.delete<br/>Hapus dari Inventaris Aktif]
```

**Catatan pemisahan logika & I/O:** Seluruh kelas inti (`Paket`, `ResiGenerator`, `Node`, `HashTable`, `LinkedNode`, `Queue`, `Stack`, `EdgeNode`, `CampusGraph`, `LogEntry`, `CampusLogixSystem`) tidak memuat pemanggilan `print()` maupun `input()`. Seluruh interaksi terminal dipusatkan pada `main_modul_a.py`, `main_modul_b.py`, dan `modul3/main.py`.

---

## Ringkasan Teknis Per Modul

### Modul A — Manajemen Inventaris Paket (`Hash Table`, *From Scratch*)

Lokasi: `modul1/modul_a/`

- **Dataset:** `modul1/data/paket_dummy_1500.csv` berisi **1.500 paket dummy** yang dibangkitkan secara deterministik (`random.seed(42)`) dari 10 jenis barang kampus:

| Nama Barang | Kode | Nama Barang | Kode |
| :--- | :---: | :--- | :---: |
| Kabel HDMI | `HDM` | Kabel LAN | `LAN` |
| Infokus | `INF` | CCTV | `CTV` |
| Router | `RTR` | Bola Voli | `VLI` |
| Switch | `SWT` | Al-Qur'an | `QRN` |
| Modul Arduino | `ARD` | Flashdisk | `FLS` |

- **Format Nomor Resi (*Key*):** `ARP-<KODE_BARANG>-<TAHUN><URUTAN>`
  - `<TAHUN>` diambil dinamis dari sistem via `datetime.now().year`.
  - `<URUTAN>` menggunakan *counter* inkremental 4 digit *zero-padded* (`0001`, `0002`, ..., `1500`) sesuai urutan pemesanan.
  - Seluruh *key* dinormalisasi dengan `.strip().upper()`.
- **Kelas Utama:**
  - `ResiGenerator` (`paket.py`): pembangkit nomor resi dinamis + `sync_from_resi()`.
  - `Paket` (`paket.py`): validasi atribut (`nomor_resi`, `berat > 0`, `status` valid: `Diproses`, `Dalam Pengiriman`, `Selesai`, `Dibatalkan`).
  - `Node` & `HashTable` (`hash_table.py`): penyimpanan internal berupa *array* statis `[None] * capacity` dengan **Separate Chaining** (*Singly Linked List*). Tidak menggunakan `dict` atau `set` internal.
  - `PaketGenerator` (`generator.py`): pembangkit dataset CSV 1.500 baris.
  - `BenchmarkRunner` (`benchmark.py`): pengukuran statis vs dinamis menggunakan `time.perf_counter_ns()` dengan 1 kali *warm-up* dan 10 iterasi pencarian penuh.
- **Custom Hash Function (`_hash_function`):** *Polynomial Rolling Hash* dengan metode Horner dan basis bilangan prima `HASH_PRIME = 31`:

$$h(k) = \left(\sum_{i=0}^{L-1} \text{ord}(k[i]) \cdot 31^{L-1-i}\right) \bmod m$$

- **Dynamic Resizing (Rehashing) — Implementasi Aktual:**
  - Kapasitas awal: `KAPASITAS_AWAL = 250`
  - Ambang *load factor*: $\alpha = \frac{n}{m} > 0.80$ (`AMBANG_LOAD_FACTOR = 0.80`)
  - Strategi kapasitas pada kode aktual (`modul1/modul_a/hash_table.py`): **penggandaan `2x` (`FAKTOR_RESIZE = 2`)**, selaras dengan dokumen perancangan Modul A & Modul C yang diperbarui. *Upsizing only* (tanpa *shrinking*) untuk menghindari *thrashing*.

| Tahap Resize | Trigger (`n`) | Transisi Kapasitas (`m`) | $\alpha$ Sebelum | $\alpha$ Sesudah | Collision Sebelum Rehash |
| :---: | :---: | :---: | :---: | :---: | :---: |
| #1 | `201` | `250 -> 500` | `0.8040` | `0.4020` | `64` |
| #2 | `401` | `500 -> 1000` | `0.8020` | `0.4010` | `139` |
| #3 | `801` | `1000 -> 2000` | `0.8010` | `0.4005` | `327` |

  Pada `n = 1500`: kapasitas akhir **`2000`**, jumlah *resize* **`3` kali**, $\alpha_{\text{akhir}} = \frac{1500}{2000} = \mathbf{0.7500}$. Dibanding penambahan tetap `+150` (yang memicu 11 kali *rehashing*), penggandaan `2x` menjaga kompleksitas `insert` tetap $O(1)$ *amortized* dengan *trade-off* 932 slot bucket kosong pada akhir pemuatan dan kapasitas bukan bilangan prima.

---

### Modul B — Pemetaan & Penelusuran Rute Kampus (`Graph`, *From Scratch*)

Lokasi: `modul2/modul_b/`

- **Jenis Graf:** Graf tak berarah (*undirected*) dan berbobot jarak (meter), tersimpan di `modul2/data/graf_kampus_16v_22e.csv`.
- **Ukuran & Metrik Struktural:**
  - Jumlah vertex ($V$): **`16`** (`Gerbang`, `Rektor`, `Perpus`, `G. Dekom`, `G. Fekonsos`, `G. FEIS`, `G. Psikolog`, `Lap. Voly`, `R. Hantu`, `G. Fashum`, `GB FST`, `Mesjid`, `Lab`, `IC`, `G. Tarbiyah`, `Kedai Gopal`).
  - Jumlah edge ($E$): **`22`**.
  - Edge maksimum graf sederhana tak berarah: $E_{\max} = \frac{16 \times 15}{2} = 120$.
  - Kepadatan graf: $\frac{22}{120} \approx \mathbf{18.33\%}$ (*sparse graph*).
  - Bilangan siklomatik (siklus independen): $E - V + 1 = 22 - 16 + 1 = \mathbf{7}$ siklus.
- **Representasi:** **Adjacency List** berbasis *Singly Linked List* (`EdgeNode` pada `_adj`), dipilih karena kepadatan rendah sehingga hemat memori $O(V + E)$ dibanding *Adjacency Matrix* $O(V^2)$ yang mayoritas selnya kosong. Penambahan sisi memakai `_append_edge_node` sehingga urutan tetangga mengikuti urutan input CSV.
- **Visualisasi Interaktif:** Tersedia di [`modul2/peta_graf_kampus.html`](modul2/peta_graf_kampus.html) (SVG planar bebas persilangan, dibuat murni dengan *Python Standard Library* melalui `modul2/modul_b/visualizer.py`).
- **Daftar Lengkap 22 Edge (Berbobot Meter):**

| No. | Asal | Tujuan | Jarak (m) | No. | Asal | Tujuan | Jarak (m) |
| :---: | :--- | :--- | :---: | :---: | :--- | :--- | :---: |
| 1 | `Gerbang` | `G. Dekom` | `350` | 12 | `Lap. Voly` | `R. Hantu` | `70` |
| 2 | `Gerbang` | `Rektor` | `100` | 13 | `R. Hantu` | `G. Tarbiyah` | `150` |
| 3 | `Gerbang` | `Lab` | `300` | 14 | `R. Hantu` | `G. Fashum` | `90` |
| 4 | `Rektor` | `Perpus` | `150` | 15 | `G. Fashum` | `GB FST` | `200` |
| 5 | `Rektor` | `Mesjid` | `220` | 16 | `G. Fashum` | `G. Tarbiyah` | `100` |
| 6 | `Perpus` | `Mesjid` | `100` | 17 | `Mesjid` | `Lab` | `90` |
| 7 | `G. Dekom` | `G. Fekonsos` | `80` | 18 | `Mesjid` | `G. Tarbiyah` | `200` |
| 8 | `G. Dekom` | `Mesjid` | `150` | 19 | `Lab` | `IC` | `80` |
| 9 | `G. Fekonsos` | `G. FEIS` | `80` | 20 | `IC` | `G. Tarbiyah` | `150` |
| 10 | `G. FEIS` | `G. Psikolog` | `90` | 21 | `G. Tarbiyah` | `Kedai Gopal` | `80` |
| 11 | `G. Psikolog` | `Lap. Voly` | `100` | 22 | `Kedai Gopal` | `GB FST` | `120` |

- **Algoritma Traversal:**
  - `bfs_shortest_hops(start, goal)` — menggunakan `Queue` FIFO mandiri untuk menemukan rute dengan **jumlah transit (edge) minimum** sekaligus menghitung total jarak tempuh (meter).
  - `dfs_reachability(start)` & `dfs_find_path(start, goal)` — menggunakan `Stack` LIFO mandiri secara iteratif (bebas batas rekursi Python) dengan urutan *push* terbalik agar urutan kunjungan mengikuti urutan sisi pada *Adjacency List*.

---

### Modul C — Integrasi Sistem & Struktur Data Pendukung

Lokasi: `modul3/modul_c/`

- **Pos Utama:** `Gerbang`, dengan seluruh 16 vertex kampus aktif sebagai tujuan valid.
- **Adapter *Read-Only*:** Karena dataset `modul1/data/paket_dummy_1500.csv` masih memuat placeholder `Gedung A` s.d. `Gedung L`, fungsi `map_gedung_placeholder()` di `modul3/modul_c/models.py` memetakannya secara deterministik ke 12 vertex resmi Modul B tanpa mengubah file Modul A maupun CSV.
- **`Queue` (FIFO — Antrean Pengiriman):** Hanya menyimpan string `nomor_resi` (`HashTable` sebagai *single source of truth*). Jika paket sudah dibatalkan/dihapus sebelum gilirannya tiba, `proses_antrean_berikutnya()` menerapkan ***lazy deletion*** (otomatis melewati *stale entry*).
- **`Stack` (LIFO — Riwayat Log):** Menyimpan objek `LogEntry` (`nomor_resi`, `nama_barang`, `gedung_tujuan`, `status_akhir`, `waktu_aksi`, `rute_singkat`, `hops`, `total_jarak`) sebelum data dihapus dari `HashTable`.
- **Invarian Integritas:** Pada setiap waktu, `hash_table.size + history_stack.size == total_paket_dibuat`.

---

## Struktur Direktori Proyek

```text
UAS STRUKTUR DATA/
├── .gitignore
├── requirements.txt                         # Dokumentasi dependensi (murni stdlib)
├── README.md                                # Dokumentasi utama proyek
├── modul1/                                  # Modul A: Hash Table Inventory
│   ├── data/
│   │   └── paket_dummy_1500.csv             # Dataset 1.500 paket dummy (seed=42)
│   ├── modul_a/
│   │   ├── __init__.py
│   │   ├── paket.py                         # ResiGenerator, Paket, validasi resi
│   │   ├── hash_table.py                    # Node, HashTable (Separate Chaining + 2x rehash)
│   │   ├── generator.py                     # PaketGenerator (ekspor CSV)
│   │   ├── benchmark.py                     # BenchmarkRunner (statis vs dinamis)
│   │   └── test_hash_table.py               # 6 unit test Modul A
│   ├── main_modul_a.py                      # CLI interaktif Modul A (menu 0–10)
│   ├── perancangan_algoritma_dan_struktur_data_modul_a.md
│   └── desain_teknis_dan_tata_cara_penulisan_kode_modul_a.md
├── modul2/                                  # Modul B: Graph Peta Kampus
│   ├── data/
│   │   └── graf_kampus_16v_22e.csv          # Data 22 edge berbobot (16 vertex)
│   ├── modul_b/
│   │   ├── __init__.py
│   │   ├── structures.py                    # LinkedNode, Queue (FIFO), Stack (LIFO)
│   │   ├── graph.py                         # EdgeNode, CampusGraph (Adjacency List, BFS, DFS)
│   │   ├── graph_loader.py                  # GraphLoader (default & CSV)
│   │   ├── visualizer.py                    # Renderer peta ASCII & HTML/SVG planar
│   │   └── test_graph.py                    # 14 unit test Modul B
│   ├── main_modul_b.py                      # CLI & mode --demo Modul B (menu 0–7)
│   ├── peta_graf_kampus.html                # Visualisasi SVG interaktif peta kampus
│   ├── isi.md                               # Catatan awal graf
│   ├── perancangan_algoritma_dan_struktur_data_modul_b.md
│   └── desain_teknis_dan_tata_cara_penulisan_kode_modul_b.md
└── modul3/                                  # Modul C: Integrasi Terpadu
    ├── modul_c/
    │   ├── __init__.py                      # Import read-only dari modul1 & modul2
    │   ├── models.py                        # LogEntry & adapter map_gedung_placeholder
    │   ├── system.py                        # CampusLogixSystem (orkestrator utama)
    │   └── test_integration.py              # 9 integration test end-to-end
    ├── main.py                              # CLI terpadu & mode --demo (menu 0–9)
    ├── perancangan_integrasi_dan_analisis_komputasi_modul_c.md
    └── desain_oop_integrasi_cli_dan_panduan_demo_modul_c.md
```

---

## Prasyarat & Panduan Menjalankan

### Prasyarat Lingkungan

- **Versi Python terverifikasi:** `Python 3.10.11` (lingkungan `venv/` proyek; juga mendukung Python 3.10+).
- **Dependensi:** **Murni *Python Standard Library*** (`csv`, `datetime`, `html`, `json`, `pathlib`, `random`, `sys`, `time`, `typing`, `unittest`, `webbrowser`). Tidak menggunakan library eksternal (`pandas`, `numpy`, `networkx`, `matplotlib`) maupun `dict`/`set`/`list.pop(0)` untuk implementasi struktur data inti.

### Menjalankan Aplikasi CLI

Gunakan `PYTHONDONTWRITEBYTECODE=1` agar tidak menghasilkan folder `__pycache__`.

**PowerShell (Windows):**

```powershell
$env:PYTHONDONTWRITEBYTECODE="1"

# Modul A — CLI Inventaris Hash Table
cd modul1
python main_modul_a.py

# Modul B — CLI & Mode Demo Otomatis Graf Kampus
cd ..\modul2
python main_modul_b.py
python main_modul_b.py --demo

# Modul C — Aplikasi Terpadu & Mode Demo Otomatis (3 skenario)
cd ..\modul3
python main.py
python main.py --demo
```

**Bash / Linux / macOS:**

```bash
# Modul A
(cd modul1 && PYTHONDONTWRITEBYTECODE=1 python3 main_modul_a.py)

# Modul B (tambahkan --demo untuk eksekusi otomatis)
(cd modul2 && PYTHONDONTWRITEBYTECODE=1 python3 main_modul_b.py --demo)

# Modul C (tambahkan --demo untuk eksekusi otomatis 3 skenario)
(cd modul3 && PYTHONDONTWRITEBYTECODE=1 python3 main.py --demo)
```

### Menjalankan Seluruh Pengujian Otomatis

```powershell
$env:PYTHONDONTWRITEBYTECODE="1"
cd modul1; python -m unittest modul_a.test_hash_table -v
cd ..\modul2; python -m unittest modul_b.test_graph -v
cd ..\modul3; python -m unittest modul_c.test_integration -v
```

---

## Hasil Verifikasi, Benchmark & Bukti Eksekusi

Seluruh angka di bawah diambil langsung dari eksekusi aktual pada `Python 3.10.11` (`PYTHONDONTWRITEBYTECODE=1`).

### 1. Benchmark `HashTable` (1.500 Paket, Statis vs Dinamis)

Diukur menggunakan `BenchmarkRunner` (`time.perf_counter_ns()`, 1 *warm-up*, 10 iterasi pencarian seluruh 1.500 resi):

| Metrik | Statis (`auto_resize=False`) | Dinamis (`auto_resize=True`, `2x`) |
| :--- | :---: | :---: |
| Kapasitas Awal | `250` slot | `250` slot |
| Kapasitas Akhir | `250` slot | `2000` slot |
| Jumlah *Resize* | `0` | `3` |
| *Load Factor* Akhir ($\alpha$) | `6.0000` | `0.7500` |
| Bucket Terisi / Kosong | `249` / `1` | `1068` / `932` |
| Total *Collision* saat `insert` | `1251` | `633` |
| *Max Chain Length* | `12` node | `5` node |
| Rata-rata Waktu `search` | `1.3931` $\mu\text{s}$/paket | `1.2954` $\mu\text{s}$/paket |

Distribusi panjang rantai pada tabel dinamis akhir (`n = 1500`, `m = 2000`):

- `0 node` (kosong): `932` bucket
- `1 node`: `717` bucket
- `2 node`: `282` bucket
- `3 node`: `59` bucket
- `4 node`: `8` bucket
- `5 node`: `2` bucket

> **Catatan Kejujuran Teknis:** Pada `n = 1500`, selisih rata-rata waktu pencarian (`1.3931` vs `1.2954` $\mu\text{s}$/paket, sekitar `1.08x`) relatif tipis karena *overhead* Python per pemanggilan (validasi format resi + *Polynomial Rolling Hash*) lebih dominan dibanding penelusuran rantai pendek (5 vs 12 node). Keunggulan `resize` menjadi jauh lebih signifikan ketika jumlah data meningkat drastis.

### 2. Perbandingan Traversal Graf (`Gerbang` $\rightarrow$ `GB FST`)

| Metode | Rute / Urutan Kunjungan | Transit (Edge) | Total Jarak | Node Dikunjungi | Waktu Eksekusi |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **Jalur Hijau Manual** | `Gerbang -> Rektor -> Perpus -> Mesjid -> G. Tarbiyah -> Kedai Gopal -> GB FST` | `6` | `750 m` | — | — |
| **BFS (`bfs_shortest_hops`)** | `Gerbang -> G. Dekom -> Mesjid -> G. Tarbiyah -> G. Fashum -> GB FST` | **`5`** | `1000 m` | `16` | `0.0491 ms` |
| **DFS (`dfs_find_path`)** | `Gerbang -> G. Dekom -> G. Fekonsos -> G. FEIS -> G. Psikolog -> Lap. Voly -> R. Hantu -> G. Fashum -> GB FST` | `8` | `1060 m` | `10` | `0.0555 ms` |

- **DFS Reachability dari `Gerbang`:** `16 / 16` gedung terjangkau (`0.0298 ms`)  
  Urutan: `Gerbang -> G. Dekom -> G. Fekonsos -> G. FEIS -> G. Psikolog -> Lap. Voly -> R. Hantu -> G. Tarbiyah -> G. Fashum -> GB FST -> Kedai Gopal -> Mesjid -> Rektor -> Perpus -> Lab -> IC`.
- **Kesimpulan Graf:** Hasil di atas membuktikan bahwa **BFS menjamin jumlah transit (edge) minimum**, bukan total bobot jarak terpendek (`5 edge / 1000 m` vs jalur hijau `6 edge / 750 m`). Untuk jarak minimum berbobot meter, diperlukan algoritma seperti *Dijkstra*.

### 3. Contoh Eksekusi Integrasi 3 Resi (`python main.py --demo`)

| Skenario | Nomor Resi | Tujuan | Bucket & Rantai Sebelum Hapus | Rute BFS (Transit / Jarak) | Aksi & Sisa Rantai |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 — Rute Pendek | `ARP-INF-20260001` | `G. Fekonsos` | `[0173]`: `ARP-INF-20260001 -> ARP-SWT-20260143` (2 node) | `Gerbang -> G. Dekom -> G. Fekonsos` (`2` / `430 m`) | `Selesai` $\rightarrow$ sisa 1 node (`ARP-SWT-20260143`) |
| 2 — Rute Panjang | `ARP-ARD-20260015` | `GB FST` | `[1422]`: `ARP-ARD-20260015 -> ARP-QRN-20260460` (2 node) | `Gerbang -> G. Dekom -> Mesjid -> G. Tarbiyah -> G. Fashum -> GB FST` (`5` / `1000 m`) | `Selesai` $\rightarrow$ sisa 1 node (`ARP-QRN-20260460`) |
| 3 — *Collision Bucket* | `ARP-CTV-20261237` | `Perpus` | `[0541]`: `ARP-CTV-20261237 -> ARP-LAN-20260317 -> ARP-RTR-20260011 -> ARP-QRN-20260162 -> ARP-VLI-20260168` (5 node) | `Gerbang -> Rektor -> Perpus` (`2` / `250 m`) | `Dibatalkan` $\rightarrow$ sisa 4 node utuh |

**Puncak `Stack` Riwayat Log (LIFO):**
1. `[Dibatalkan] ARP-CTV-20261237 -> Perpus`
2. `[Selesai]    ARP-ARD-20260015 -> GB FST`
3. `[Selesai]    ARP-INF-20260001 -> G. Fekonsos`

**Status Akhir Invarian:** `HashTable = 1497`, `Stack Log = 3`, `Total = 1500` (sesuai total paket yang dimuat).

### 4. Status Pengujian Otomatis

| Modul | Perintah | Hasil | Waktu |
| :--- | :--- | :---: | :---: |
| Modul A | `python -m unittest modul_a.test_hash_table -v` | **6 / 6 OK** | `0.015s` |
| Modul B | `python -m unittest modul_b.test_graph -v` | **14 / 14 OK** | `0.003s` |
| Modul C | `python -m unittest modul_c.test_integration -v` | **9 / 9 OK** | `0.148s` |
| **Total** | — | **29 / 29 OK** | **`0.166s`** |

---

## Analisis Kompleksitas & *Trade-Off*

| Operasi | Struktur Data | Best Case | Average Case | Worst Case | Catatan |
| :--- | :--- | :---: | :---: | :---: | :--- |
| Penyimpanan paket | `HashTable` (*Separate Chaining*) | $O(n)$ ruang | $O(n + m)$ ruang | $O(n + m)$ ruang | Akses langsung berbasis resi tanpa pemindaian linear |
| Tambah paket | `HashTable` + `Queue` | $O(1)$ | $O(1)$ *amortized* | $O(n)$ saat *rehash* | `enqueue` $O(1)$; *rehash* hanya 3 kali untuk 1.500 paket |
| Cari paket | `HashTable` | $O(1)$ | $O(1)$ | $O(n)$ jika semua *collide* | Rata-rata rantai pendek selama $\alpha \le 0.80$ |
| Rute tujuan (BFS) | `CampusGraph` (*Adjacency List*) | $O(1)$ jika asal = tujuan | $O(V + E)$ | $O(V + E)$ | Hemat memori untuk graf *sparse* ($18.33\%$) |
| Hapus & arsip log | `HashTable` + `Stack` | $O(1)$ | $O(1)$ | $O(n)$ pada rantai penuh | Hapus *node* tanpa *tombstone*; `push` log selalu $O(1)$ |

---

## Catatan Keterbatasan & Selisih Dokumen

1. **Strategi *Resizing* `2x` vs `+150`:** Kode aktual (`modul1/modul_a/hash_table.py`) serta seluruh dokumen `.md` perancangan menerapkan **`FAKTOR_RESIZE = 2` (*doubling*, 3 kali *resize*, kapasitas akhir `2000`, $\alpha = 0.7500$)**, bukan penambahan tetap `+150` (11 kali *resize*, kapasitas `1900`).
2. **Placeholder CSV Modul A vs Vertex Modul B:** File `modul1/data/paket_dummy_1500.csv` masih menyimpan nama `Gedung A` s.d. `Gedung L`. Modul C menjembataninya secara *read-only* ke 12 vertex resmi Modul B; keempat vertex lainnya (`Gerbang`, `IC`, `G. Tarbiyah`, `Kedai Gopal`) tetap aktif dan valid untuk input paket baru maupun penelusuran graf.
3. **Anotasi Tipe `LinkedNode`:** Pada `modul2/modul_b/structures.py`, parameter `data` dianotasikan sebagai `int` untuk indeks vertex graf. Saat dipakai ulang oleh Modul C untuk menyimpan `str` (`nomor_resi`) dan `LogEntry`, kode berjalan normal pada *runtime* Python, namun secara *static typing* anotasi tersebut belum menggunakan `Generic[T]`/`Any`.
