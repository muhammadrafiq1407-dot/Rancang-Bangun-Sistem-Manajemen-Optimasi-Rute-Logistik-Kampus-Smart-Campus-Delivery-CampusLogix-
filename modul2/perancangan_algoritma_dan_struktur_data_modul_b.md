# Modul B — Perancangan Algoritma & Pemilihan Struktur Data (`CampusLogix`)

Dokumen ini menetapkan keputusan perancangan inti untuk **Modul B: Pemetaan Wilayah & Penelusuran Rute Kampus Berbasis Graph** berdasarkan rancangan visual peta kampus UIN Suska Riau (`graf sd.jpeg`) agar implementasi konsisten, *from scratch*, dan siap dipertanggungjawabkan secara logika di hadapan penguji.

---

## 1. Spesifikasi Graf Peta Kampus

* **Jenis Graf:** Graf Tak Berarah (*Undirected Graph*) dan Berbobot (*Weighted Graph*, satuan jarak meter simulasi).
* **Jumlah Titik (*Vertex*, $V$):** `16` gedung/pos logistik kampus (melampaui batas minimal 12 vertex).
* **Jumlah Jalur (*Edge*, $E$):** `22` jalur penghubung (melampaui batas minimal 18 edge).
* **Titik Awal Utama (*Origin / Pos Utama*):** `Gerbang`
* **Contoh Titik Tujuan Utama (yang disorot hijau pada gambar):** `GB FST`
* **Keterhubungan:** Seluruh 16 vertex terhubung (*connected graph*), sehingga setiap gedung dapat dijangkau dari `Gerbang`.

### 1.1 Daftar Lengkap 16 Vertex
| Indeks | Nama Vertex (Sesuai Gambar) | Keterangan / Peran |
| :--: | :--- | :--- |
| 0 | `Gerbang` | Titik awal / Pos Utama logistik kampus |
| 1 | `Rektor` | Gedung Rektorat |
| 2 | `Perpus` | Perpustakaan |
| 3 | `G. Dekom` | Gedung Dekanat / Komunikasi |
| 4 | `G. Fekonsos` | Gedung Fekonsos |
| 5 | `G. FEIS` | Gedung FEIS |
| 6 | `G. Psikolog` | Gedung Psikologi |
| 7 | `Lap. Voly` | Lapangan Voli |
| 8 | `R. Hantu` | Pos / Kawasan R. Hantu |
| 9 | `G. Fashum` | Gedung Fashum |
| 10 | `GB FST` | Gedung Baru Fakultas Sains & Teknologi |
| 11 | `Mesjid` | Masjid Kampus (hub tengah) |
| 12 | `Lab` | Laboratorium |
| 13 | `IC` | Islamic Center |
| 14 | `G. Tarbiyah` | Gedung Tarbiyah (hub selatan) |
| 15 | `Kedai Gopal` | Kedai Gopal |

### 1.2 Daftar Lengkap 22 Edge (Berbobot Jarak)
| No. | Vertex Asal | Vertex Tujuan | Bobot (m) |
| :--: | :--- | :--- | :--: |
| 1 | `Gerbang` | `G. Dekom` | `350` |
| 2 | `Gerbang` | `Rektor` | `100` |
| 3 | `Gerbang` | `Lab` | `300` |
| 4 | `Rektor` | `Perpus` | `150` |
| 5 | `Rektor` | `Mesjid` | `220` |
| 6 | `Perpus` | `Mesjid` | `100` |
| 7 | `G. Dekom` | `G. Fekonsos` | `80` |
| 8 | `G. Dekom` | `Mesjid` | `150` |
| 9 | `G. Fekonsos` | `G. FEIS` | `80` |
| 10 | `G. FEIS` | `G. Psikolog` | `90` |
| 11 | `G. Psikolog` | `Lap. Voly` | `100` |
| 12 | `Lap. Voly` | `R. Hantu` | `70` |
| 13 | `R. Hantu` | `G. Tarbiyah` | `150` |
| 14 | `R. Hantu` | `G. Fashum` | `90` |
| 15 | `G. Fashum` | `GB FST` | `200` |
| 16 | `G. Fashum` | `G. Tarbiyah` | `100` |
| 17 | `Mesjid` | `Lab` | `90` |
| 18 | `Mesjid` | `G. Tarbiyah` | `200` |
| 19 | `Lab` | `IC` | `80` |
| 20 | `IC` | `G. Tarbiyah` | `150` |
| 21 | `G. Tarbiyah` | `Kedai Gopal` | `80` |
| 22 | `Kedai Gopal` | `GB FST` | `120` |

> **Catatan Visualisasi Rute Hijau pada Gambar:**  
> Jalur hijau yang ditandai pada `graf sd.jpeg` adalah:  
> `Gerbang` $\xrightarrow{100}$ `Rektor` $\xrightarrow{150}$ `Perpus` $\xrightarrow{100}$ `Mesjid` $\xrightarrow{200}$ `G. Tarbiyah` $\xrightarrow{80}$ `Kedai Gopal` $\xrightarrow{120}$ `GB FST`  
> (**6 transit / 6 edge**, total jarak = **750 m**).  
> Pada graf yang sama, **BFS** akan menemukan jalur dengan **jumlah transit lebih sedikit** (misal **4 edge**: `Gerbang` $\xrightarrow{300}$ `Lab` $\xrightarrow{90}$ `Mesjid` $\xrightarrow{200}$ `G. Tarbiyah` $\xrightarrow{100}$ `G. Fashum` $\xrightarrow{200}$ `GB FST` = 5 edge / 890 m, atau `Gerbang` $\xrightarrow{300}$ `Lab` $\xrightarrow{80}$ `IC` $\xrightarrow{150}$ `G. Tarbiyah` $\xrightarrow{80}$ `Kedai Gopal` $\xrightarrow{120}$ `GB FST` = 5 edge / 730 m). Ini menjadi bukti nyata bahwa **BFS meminimalkan jumlah transit (edge), bukan total bobot jarak**.

---

## 2. Pemilihan Representasi Graf: *Adjacency List*

### 2.1 Analisis Kepadatan (*Sparse vs Dense*)
Untuk graf sederhana tak berarah dengan $V = 16$:
$$E_{\max} = \frac{V(V - 1)}{2} = \frac{16 \times 15}{2} = 120 \text{ edge}$$
Dengan jumlah aktual $E = 22$:
$$\text{Kepadatan} = \frac{22}{120} \approx \mathbf{18.3\%}$$
Karena kepadatan hanya **$18.3\%$** (jauh di bawah $50\%$), graf peta kampus ini tergolong **sparse graph**.

### 2.2 Perbandingan Efisiensi: *Adjacency List* vs *Adjacency Matrix*
| Aspek | *Adjacency List* (Dipilih) | *Adjacency Matrix* |
| :--- | :--- | :--- |
| **Kompleksitas Ruang (Memori)** | $O(V + E)$ — hanya menyimpan 16 daftar & 44 entri sisi tak berarah | $O(V^2)$ — membutuhkan matriks $16 \times 16 = 256$ sel (sekitar 81,7% berisi 0/kosong) |
| **Iterasi Tetangga (BFS & DFS)** | $O(\text{deg}(v))$ — sangat cepat, hanya memeriksa jalur yang benar-benar ada | $O(V)$ — harus memindai seluruh 16 kolom setiap kali mengunjungi 1 simpul |
| **Cek Keterhubungan Dua Gedung** | $O(\text{deg}(v))$ | $O(1)$ |
| **Kesesuaian untuk Kampus Ini** | **Sangat tepat** karena graf *sparse* dan operasi utama adalah BFS/DFS | Kurang efisien memori karena mayoritas sel bernilai 0 |

### 2.3 Cara Menyimpan *Adjacency List* Secara *From Scratch*
Agar konsisten dengan prinsip *from scratch* Modul A (tanpa bergantung penuh pada `dict` bawaan Python):
* Daftar nama vertex disimpan pada `list` terindeks `_vertices: list[str]` (`0..15`).
* *Adjacency List* disimpan sebagai `list` berukuran tetap `_adj: list[Optional[EdgeNode]]` yang berisi **Singly Linked List** buatan sendiri (`EdgeNode(target_idx, weight, next)`).

---

## 3. Perancangan Algoritma Traversal: BFS & DFS

### 3.1 Breadth-First Search (BFS) — Rute Transit Paling Sedikit
* **Struktur data pendukung:** **Queue mandiri** (*FIFO / First-In First-Out*, berbasis Linked List).
* **Tujuan di CampusLogix:** Mencari rute dari `Gerbang` (Pos Utama) ke `gedung_tujuan` paket dengan **jumlah transit (edge) paling sedikit**.
* **Mekanisme:**
  1. Tandai `start` sebagai `visited` dan masukkan ke `Queue`.
  2. Simpan larik `parent` berukuran `V` untuk merekonstruksi jalur dari tujuan kembali ke `start`.
  3. Selama `Queue` tidak kosong, *dequeue* simpul `u`, lalu telusuri seluruh tetangga `v` pada `adj[u]`.
  4. Jika `v` belum dikunjungi, tandai `visited[v] = True`, set `parent[v] = u`, dan *enqueue* `v`.
  5. Berhenti lebih awal saat `u == goal`, lalu rekonstruksi jalur + hitung total bobot jaraknya.

### 3.2 Depth-First Search (DFS) — *Reachability* & Inspeksi Jalur Kurir
* **Struktur data pendukung:** **Stack mandiri** (*LIFO / Last-In First-Out*, berbasis Linked List) — pendekatan **iteratif** agar bebas risiko batas rekursi Python dan mudah dilacak urutannya.
* **Tujuan di CampusLogix:** Menelusuri seluruh gedung yang dapat dijangkau (*reachability*) dari titik awal tertentu (simulasi inspeksi jalur kurir).
* **Mekanisme:**
  1. *Push* `start` ke `Stack`.
  2. Selama `Stack` tidak kosong, *pop* simpul `u`.
  3. Jika `u` belum dikunjungi, tandai `visited[u] = True`, catat ke `urutan_kunjungan`, lalu *push* seluruh tetangga `v` yang belum dikunjungi ke `Stack`.

### 3.3 Tabel Perbandingan BFS vs DFS
| Aspek | BFS | DFS (Iteratif) |
| :--- | :--- | :--- |
| **Struktur Data Bantu** | `Queue` (FIFO) | `Stack` (LIFO) |
| **Pola Penelusuran** | Melebar per lapisan (*level-by-level*) | Mendalam ke satu cabang dulu (*backtrack*) |
| **Jaminan Rute Terbaik** | Menjamin **jumlah edge/transit minimum** | **Tidak** menjamin jumlah edge maupun jarak minimum |
| **Kompleksitas Waktu** | $O(V + E)$ | $O(V + E)$ |
| **Kompleksitas Memori** | $O(V)$ | $O(V)$ |

---

## 4. Catatan Antisipasi Pertanyaan Dosen (Wajib Dipahami)

1. **Koreksi Alasan Pemilihan *Adjacency List* ("Simpul Tetap Tanpa Perubahan"):**
   * *Pertanyaan jebakan dosen:* *"Kamu bilang pakai Adjacency List karena simpulnya tetap tidak berubah. Padahal kalau simpul tetap dan jarang berubah, Adjacency Matrix justru tidak perlu repot alokasi ulang baris/kolom. Jadi alasan sebenarnya apa?"*
   * *Jawaban tepat & kuat:* **Faktor penentunya adalah kepadatan graf (*sparse vs dense*), bukan semata tetap atau berubah.** Karena $V = 16$ dan $E = 22$, kepadatan graf hanya $18.3\%$. *Adjacency List* dipilih karena hemat memori $O(V + E)$ dibanding matriks $O(V^2)$ yang $81.7\%$ selnya kosong, serta membuat iterasi tetangga saat BFS/DFS hanya mengecek jalur yang benar-benar ada.
2. **"Graf kalian ada bobot meternya, berarti rute dari BFS itu pasti paling dekat jaraknya ya?"**
   * *Jawaban tepat:* **Tidak.** BFS hanya menjamin **jumlah transit (edge) paling sedikit**. Bobot jarak tetap dihitung dan ditampilkan sebagai informasi total jarak tempuh rute tersebut. Untuk menjamin total bobot meter terkecil pada graf berbobot positif, diperlukan algoritma *Dijkstra*.
3. **"Di graf ini pasti ada siklus (*cycle*). Apa yang terjadi kalau `visited` lupa dicek?"**
   * *Jawaban tepat:* Dengan $V = 16$ dan $E = 22$, terdapat $E - V + 1 = \mathbf{7}$ siklus independen. Tanpa penanda `visited`, BFS/DFS akan terjebak dalam ***infinite loop*** (berputar-putar di siklus seperti `Rektor – Perpus – Mesjid`) hingga memori habis.