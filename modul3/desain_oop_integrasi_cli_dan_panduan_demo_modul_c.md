# Modul C — Desain OOP Integrasi, Antarmuka CLI & Panduan Demo (`CampusLogix`)

Dokumen ini menjadi panduan implementasi penggabungan **Modul A** dan **Modul B** ke dalam satu aplikasi OOP terpadu, lengkap dengan skenario pengujian *end-to-end*, alur video demo maksimal 7 menit, serta *cheat sheet* tanya-jawab dosen.

---

## 1. Struktur Folder Proyek Terpadu

```text
campuslogix/
├── data/
│   ├── paket_dummy_1500.csv       # Dataset Modul A (1.500 paket, seed=42)
│   └── graf_kampus_16v_22e.csv    # Data 16 vertex & 22 edge berbobot
├── modul_a/
│   ├── __init__.py
│   ├── paket.py                   # ResiGenerator & Paket
│   ├── hash_table.py              # Node & HashTable (Separate Chaining + Rehash)
│   ├── generator.py               # PaketGenerator (CSV)
│   └── benchmark.py               # BenchmarkRunner (statis vs dinamis)
├── modul_b/
│   ├── __init__.py
│   ├── structures.py              # LinkedNode, Queue (FIFO), Stack (LIFO) generik
│   ├── graph.py                   # EdgeNode & CampusGraph (BFS & DFS)
│   └── graph_loader.py            # GraphLoader
├── modul_c/
│   ├── __init__.py
│   ├── models.py                  # Kelas LogEntry
│   ├── system.py                  # Kelas CampusLogixSystem (Orkestrator utama)
│   └── test_integration.py        # Pengujian end-to-end
└── main.py                        # Kelas CampusLogixCLI (seluruh print/input di sini)
```

---

## 2. Desain Kelas Orkestrator (`CampusLogixSystem`)

Kelas `CampusLogixSystem` bertindak sebagai **Facade / Controller** yang menyatukan seluruh struktur data melalui **komposisi (*has-a*)**, tanpa satupun perintah `print()` atau `input()` di dalamnya.

| Atribut Internal | Tipe Data | Peran |
| :--- | :--- | :--- |
| `_hash_table` | `HashTable` | Sumber data tunggal (*single source of truth*) paket aktif |
| `_graph` | `CampusGraph` | Peta kampus 16 vertex & 22 edge (BFS & DFS) |
| `_delivery_queue` | `Queue` | Antrean pengiriman harian (menyimpan string `nomor_resi`) |
| `_history_stack` | `Stack` | Riwayat log paket selesai & dibatalkan (`LogEntry`) |
| `_resi_gen` | `ResiGenerator` | Generator nomor resi dinamis sesuai tahun sistem |

### Method Publik Utama `CampusLogixSystem`
* `bootstrap(csv_paket_path: str, batch_antrean: int = 30) -> None` — Memuat 1.500 paket ke `HashTable`, membangun graf 16 vertex/22 edge, lalu memasukkan `batch_antrean` paket pertama ke `Queue`.
* `tambah_paket(kode_barang: str, nama_barang: str, pengirim: str, penerima: str, gedung_tujuan: str, berat: float) -> Paket` — Validasi tujuan ada di graf $\rightarrow$ buat resi & objek `Paket` $\rightarrow$ `insert` ke `HashTable` $\rightarrow$ `enqueue` `nomor_resi` ke `Queue`.
* `lacak_dan_rute(nomor_resi: str) -> dict` — Cari paket di `HashTable` (mengembalikan indeks *bucket* & panjang rantai) $\rightarrow$ panggil `bfs_shortest_hops("Gerbang", paket.gedung_tujuan)`.
* `proses_antrean_berikutnya() -> Optional[dict]` — `dequeue` dari `Queue` dengan *lazy deletion* (otomatis *skip* resi yang sudah tidak ada di `HashTable`), lalu kembalikan data paket + rute BFS.
* `selesaikan_paket(nomor_resi: str) -> LogEntry` — Ubah status ke `"Selesai"`, `push` ke `Stack`, lalu `delete` dari `HashTable`.
* `batalkan_paket(nomor_resi: str) -> LogEntry` — Ubah status ke `"Dibatalkan"`, `push` ke `Stack`, lalu `delete` dari `HashTable`.
* `lihat_riwayat_terbaru(limit: int = 10) -> list[LogEntry]` — Mengambil ringkasan `limit` log teratas dari `Stack` tanpa merusak urutan penyimpanan.
* `inspeksi_dfs(start: str = "Gerbang") -> dict` — Menjalankan `dfs_reachability(start)` pada graf.
* `get_statistik_sistem() -> dict` — Ringkasan `size`, `capacity`, `load_factor`, `collision_count`, `resize_count`, `queue_size`, dan `history_size`.

---

## 3. Desain Menu Antarmuka CLI (`main.py`)

```text
=== CAMPUSLOGIX — SMART CAMPUS DELIVERY ===
1. Lacak Paket & Rekomendasi Rute (BFS)
2. Tambah Paket Baru (Masuk HashTable & Queue)
3. Proses Antrean Pengiriman Berikutnya (FIFO)
4. Selesaikan / Batalkan Paket (Arsip Stack & Hapus)
5. Lihat Riwayat Log Terbaru (LIFO)
6. Inspeksi Keterhubungan Kampus (DFS)
7. Statistik Performa HashTable
8. Jalankan Mode Demo Otomatis (3 Skenario Laporan)
0. Keluar
```

* **Menu 8 (Mode Demo Otomatis):** Menjalankan 3 resi skenario nyata (rute pendek, rute panjang `GB FST`, dan kasus *collision bucket*) secara berurutan, mencetak indeks *bucket*, isi rantai sebelum/sesudah penghapusan, rute BFS, total jarak, serta kondisi `Stack` riwayat log—mengurangi risiko salah ketik saat perekaman video.

---

## 4. Daftar Uji *End-to-End* (`test_integration.py`)

1. **Sinkronisasi gedung tujuan:** Pastikan seluruh 1.500 `gedung_tujuan` pada dataset CSV benar-benar terdaftar sebagai salah satu dari 16 vertex di `CampusGraph`.
2. **Integritas alur lengkap:** `tambah_paket` $\rightarrow$ `lacak_dan_rute` $\rightarrow$ `selesaikan_paket` memastikan data hilang dari `HashTable`, berkurang 1 di `size`, dan muncul paling atas di `Stack`.
3. **Pengujian *lazy deletion* pada `Queue`:** Masukkan 2 resi ke `Queue`, batalkan resi pertama langsung lewat `batalkan_paket`, lalu panggil `proses_antrean_berikutnya()` $\rightarrow$ sistem wajib otomatis melewati resi pertama dan langsung mengembalikan resi kedua.
4. **Rute asal = tujuan (`Gerbang` $\rightarrow$ `Gerbang`):** Menghasilkan `hops == 0` dan `total_distance == 0`.
5. **Konsistensi jumlah data:** Setelah serangkaian tambah, selesai, dan batal, nilai `hash_table.size + history_stack.size` wajib sama dengan total paket yang pernah dibuat.

---

## 5. Panduan Video Demo (Maksimal 7 Menit)

* **0:00 – 0:45 (Intro):** Pengenalan anggota, masalah logistik kampus, dan arsitektur singkat (`HashTable` + `Graph` + `Queue` + `Stack`).
* **0:45 – 2:30 (Anggota 1 — Modul A):** Penjelasan `Polynomial Rolling Hash`, *Separate Chaining*, *resizing* `2x` / *doubling* ($\alpha > 0.80$), dan hasil perbandingan statis vs dinamis pada 1.500 paket.
* **2:30 – 4:15 (Anggota 2 — Modul B):** Peta 16 vertex / 22 edge (`graf sd.jpeg`), alasan kepadatan $18.3\%$ (*Adjacency List*), serta perbedaan hasil BFS vs DFS.
* **4:15 – 6:30 (Anggota 3 — Modul C & Live Demo):** Penjelasan integrasi `Queue` (*lazy deletion*) + `Stack`, lalu jalankan **Menu 8 (Mode Demo Otomatis)** serta tunjukkan satu contoh penyelesaian paket secara langsung.
* **6:30 – 7:00 (Penutup):** Ringkasan *trade-off* dan penutup.

---

## 6. *Cheat Sheet* Pertanyaan Jebakan Dosen Senior

1. **"Kenapa di `Queue` cuma simpan `nomor_resi`, bukan objek `Paket`?"**
   * *Jawaban:* Agar `HashTable` tetap menjadi *single source of truth*. Memori lebih hemat dan tidak ada risiko duplikasi objek yang statusnya tidak sinkron (*stale*).
2. **"Setelah 1 paket dihapus dari `HashTable`, indeksnya langsung kosong ya?"**
   * *Jawaban:* Belum tentu. Karena memakai *Separate Chaining*, kalau di indeks itu terjadi *collision* (lebih dari 1 node), menghapus 1 resi hanya memutus pointer node tersebut—node lain di rantai *Linked List* tetap ada dan indeksnya tidak kosong.
3. **"Di mana titik *worst-case* paling berat pada aplikasimu saat ini?"**
   * *Jawaban:* Saat `insert` memicu *rehashing* ($O(n)$ karena seluruh node dipindahkan ulang), dan pada `HashTable` jika seluruh resi masuk ke satu *bucket* ($O(n)$). Pada rancangan *doubling* `2x` (selaras Modul A), *rehash* hanya terjadi **3 kali** hingga 1.500 data ($250 \rightarrow 500 \rightarrow 1000 \rightarrow 2000$), bukan 11 kali seperti strategi konstan `+150`.
4. **"Kalau besok kampus menambah 1 gedung baru, bagian mana yang harus diubah?"**
   * *Jawaban:* Cukup menambahkan 1 baris vertex/edge di file `data/graf_kampus_16v_22e.csv` tanpa perlu membongkar logika BFS, DFS, `HashTable`, `Queue`, maupun `Stack`.