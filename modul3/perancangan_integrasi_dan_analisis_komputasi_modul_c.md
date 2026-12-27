# Modul C — Perancangan Integrasi Sistem & Analisis Komputasi (`CampusLogix`)

Dokumen ini menyatukan **Modul A (`HashTable`)** dan **Modul B (`CampusGraph`)** menjadi satu sistem logistik kampus yang utuh, efisien, dan konsisten menerapkan prinsip *from scratch* serta *Object-Oriented Programming* (OOP).

---

## 1. Analisis Kebutuhan Sistem & Aktor

### 1.1 Pengguna (*Actors*)
* **Masyarakat Kampus (Mahasiswa, Dosen, Staf):** Pihak pengirim dan penerima paket di 16 titik gedung kampus; membutuhkan pelacakan status paket yang cepat berdasarkan Nomor Resi.
* **Petugas Logistik (Pos Utama / `Gerbang`) & Kurir:** Mengelola antrean pengiriman harian, meminta rekomendasi rute transit terpendek (BFS), melakukan inspeksi keterhubungan jalur (DFS), serta menyelesaikan atau membatalkan paket.
* **Programmer / Maintainer Sistem:** Memantau metrik performa struktur data (`load factor`, jumlah *collision*, riwayat *resize*) serta memastikan modularitas kode mudah dikembangkan (misalnya saat kampus menambah gedung baru).

### 1.2 Kebutuhan Fungsional Inti
1. Menambahkan paket baru ke `HashTable` sekaligus mendaftarkan `nomor_resi`-nya ke antrean pengiriman (`Queue`).
2. Melacak paket berdasarkan `nomor_resi` di `HashTable` $\rightarrow$ mengambil `gedung_tujuan` $\rightarrow$ memanggil `CampusGraph.bfs_shortest_hops("Gerbang", gedung_tujuan)` untuk menampilkan rute transit paling sedikit beserta total jarak (meter).
3. Memproses antrean pengiriman secara berurutan (FIFO) menggunakan `Queue`.
4. Menyelesaikan atau membatalkan paket: memperbarui status $\rightarrow$ mencatat ringkasan ke `Stack` riwayat log $\rightarrow$ menghapus paket dari `HashTable` agar inventaris aktif tetap ramping.
5. Menampilkan riwayat paket terbaru lebih dulu (*Last-In First-Out* / LIFO) dari `Stack`.
6. Menyediakan fitur inspeksi *reachability* seluruh 16 gedung menggunakan DFS dan laporan statistik performa `HashTable`.

---

## 2. Aturan Sinkronisasi Data Antar-Modul

* **Titik Awal (`Pos Utama`):** Dikunci pada vertex **`Gerbang`**.
* **Cakupan Tujuan (`gedung_tujuan`):** Tetap mendukung seluruh **16 vertex** peta kampus (`Gerbang`, `Rektor`, `Perpus`, `G. Dekom`, `G. Fekonsos`, `G. FEIS`, `G. Psikolog`, `Lap. Voly`, `R. Hantu`, `G. Fashum`, `GB FST`, `Mesjid`, `Lab`, `IC`, `G. Tarbiyah`, `Kedai Gopal`).
  * *Edge case* jika ada paket dengan tujuan `Gerbang` sendiri: BFS langsung mengembalikan `path = ["Gerbang"]`, `hops = 0`, `total_distance = 0`.
* **Format Nomor Resi:** Konsisten memakai format Modul A (`ARP-<KODE_BARANG>-<TAHUN><URUTAN>`), bukan contoh `PKG-123-...` dari lembar soal.

---

## 3. Struktur Data Tambahan: `Queue` + `Stack`

Keduanya menggunakan ulang kelas berbasis *Singly Linked List* buatan sendiri dari **Modul B (`modul_b/structures.py`)** agar menerapkan prinsip *DRY (Don't Repeat Yourself)* dan tetap 100% *from scratch* tanpa `list.pop(0)`.

### 3.1 `Queue` (Antrean Pengiriman Harian — FIFO)
* **Data yang disimpan:** **String `nomor_resi` saja** (bukan seluruh objek `Paket`).
* **Alasan:** `HashTable` berperan sebagai ***single source of truth***. Menyimpan string resi mencegah duplikasi objek di memori dan menghindari data tidak sinkron (*stale object*) ketika status paket berubah.
* **Penanganan *Stale Entry* (*Lazy Deletion*):** Jika suatu paket sudah dibatalkan/dihapus dari `HashTable` sebelum gilirannya tiba di `Queue`, maka saat `dequeue()`, sistem mengecek `hash_table.search(resi)`. Jika mengembalikan `None`, resi tersebut **otomatis dilewati (*skip*)** dengan pesan informasi log, lalu sistem lanjut ke antrean berikutnya.

### 3.2 `Stack` (Riwayat Log Selesai & Dibatalkan — LIFO)
* **Data yang disimpan:** Objek ringkasan `LogEntry` (`nomor_resi`, `nama_barang`, `gedung_tujuan`, `status_akhir` [`"Selesai"` / `"Dibatalkan"`], `waktu_aksi`, `rute_singkat`).
* **Alasan memilih `Stack`:** Petugas dan masyarakat kampus paling sering memeriksa **paket yang baru saja selesai atau baru saja dibatalkan**. Sifat LIFO membuat catatan paling mutakhir otomatis berada di puncak (`top`) dan dapat diarsipkan dalam waktu $O(1)$.

---

## 4. Alur Integrasi & Siklus Hidup Paket

```text
[1] Paket Masuk
    Input Paket -> Insert ke HashTable -> Enqueue(nomor_resi) ke Queue

[2] Pelacakan / Proses Pengiriman
    Input/Dequeue nomor_resi
      -> Search(nomor_resi) di HashTable
         |-- Jika None: "Resi tidak ditemukan / sudah dibatalkan" (skip jika dari Queue)
         |-- Jika Ketemu: Ambil gedung_tujuan
              -> Panggil Graph.bfs_shortest_hops("Gerbang", gedung_tujuan)
              -> Tampilkan rute transit, jumlah hops, & total jarak (meter)

[3] Penyelesaian / Pembatalan Paket
    Validasi paket ada di HashTable
      -> Update status ("Selesai" atau "Dibatalkan")
      -> Push(LogEntry) ke Stack riwayat log
      -> Delete(nomor_resi) dari HashTable
```

### Catatan Kritis untuk Pengisian Tabel Modul C.1.a
Saat mengisi kolom **"Output Setiap Proses"** pada laporan:
* Pada `HashTable` dengan *Separate Chaining* (1.500 data pada kapasitas akhir `2000`), menghapus 1 paket di indeks tertentu **tidak otomatis membuat indeks tersebut kosong** apabila masih ada node lain di rantai *Linked List*-nya.
* Karena itu, gunakan 3 resi sampel nyata hasil *seed* tetap (`random.seed(42)`) dengan variasi:
  1. **Kasus rute pendek** (1–2 transit dari `Gerbang`, misal ke `Rektor` atau `Lab`).
  2. **Kasus rute panjang** (menuju `GB FST`).
  3. **Kasus *collision bucket*** (indeks memiliki $> 1$ node sehingga terlihat jelas node lain tetap aman setelah 1 resi dihapus).

---

## 5. Analisis Kompleksitas & *Trade-Off* (Tabel C.2.a)

| Proses | Struktur Data Dipilih | Best Case | Average Case | Worst Case | Alasan Pemilihan vs Alternatif |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **Penyimpanan data paket** | `HashTable` (*Separate Chaining*) | $O(n)$ ruang | $O(n + m)$ ruang | $O(n + m)$ ruang | Akses langsung berbasis resi dibanding *Array/Linked List* yang butuh pemindaian linear. |
| **Tambah data paket** | `HashTable` + `Queue` | $O(1)$ | $O(1)$ *amortized* | $O(n)$ saat *rehash* | `Queue` Linked List menjamin `enqueue` $O(1)$, sedangkan `HashTable` tetap cepat selama $\alpha \le 0.80$. |
| **Cari data paket** | `HashTable` | $O(1)$ | $O(1)$ | $O(n)$ jika semua resi *collide* | Jauh lebih cepat dari *Linear Search* $O(n)$ pada *Array/Linked List* untuk 1.500+ paket. |
| **Mencari rute tujuan** | `CampusGraph` (*Adjacency List*) + BFS | $O(1)$ jika asal = tujuan | $O(V + E)$ | $O(V + E)$ | Kepadatan graf hanya $18.3\%$ (*sparse*); hemat memori dibanding *Adjacency Matrix* $O(V^2)$. |
| **Menghapus data paket** | `HashTable` + `Stack` | $O(1)$ | $O(1)$ | $O(n)$ pada rantai penuh | Penghapusan node Linked List bersih tanpa *tombstone*; pencatatan log ke `Stack` selalu $O(1)$. |

### Evaluasi Jujur *Trade-Off* Strategi *Resizing* `2x` (*Doubling*)
Selaras dengan implementasi aktual Modul A (`FAKTOR_RESIZE = 2`), berikut evaluasi *trade-off*-nya:
* **Kelebihan penggandaan `2x` ($2m$):** Menjaga *amortized cost* operasi `insert` tetap **$O(1)$** dan menekan frekuensi *rehashing*. Dari kapasitas awal `250` menuju `1.500` paket, hanya terjadi **3 kali *rehashing*** ($250 \rightarrow 500 \rightarrow 1000 \rightarrow 2000$) dengan total pemindahan node sebanyak **$201 + 401 + 801 = 1.403$ kali** (jauh lebih efisien dibanding penambahan konstan `+150` yang memicu 11 kali *rehashing* / 8.800 pemindahan node).
* **Kekurangan (*trade-off*):** Menyisakan ruang kosong berlebih pada akhir pemuatan (`500` slot kosong dengan $\alpha_{\text{akhir}} = \frac{1500}{2000} = 0.7500$) serta kapasitas tidak selalu bilangan prima, sehingga pemerataan distribusi *bucket* bertumpu pada basis prima `31` di *Polynomial Rolling Hash*.