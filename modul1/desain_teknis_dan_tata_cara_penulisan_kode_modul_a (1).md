# Modul A — Desain Teknis & Tata Cara Penulisan Kode (`CampusLogix`)

Dokumen ini menjadi panduan implementasi kode Python berbasis **Object-Oriented Programming (OOP)** untuk **Modul A** agar struktur file rapi, modular, mudah dibagi per anggota kelompok saat demo maksimal 7 menit, serta siap menghadapi *code review* dosen senior.

## 1. Lingkungan & Batasan *Library*

* **Bahasa:** Python 3.10+
* **Paradigma:** **Object-Oriented Programming (OOP)** penuh — setiap entitas data, struktur data, pembangkit data, dan *benchmarking* dibungkus dalam kelas yang kohesif.
* **Ketergantungan:** Wajib **murni *Python Standard Library*** (`csv`, `datetime`, `random`, `time`, `typing`). **Dilarang** memakai *library* pihak ketiga seperti `pandas` atau `numpy` untuk menjaga keaslian implementasi *from scratch*.

## 2. Penerapan Prinsip OOP pada Modul A

Agar kode tidak sekadar menaruh fungsi di dalam `class`, berikut 4 aturan OOP yang wajib diterapkan:

1. **Enkapsulasi (*Encapsulation*):**
   * Atribut internal `HashTable` dibuat *private/protected* (diawali `_`), seperti `self._buckets`, `self._capacity`, `self._size`, `self._collision_count`, `self._resize_count`.
   * Akses dari luar dilakukan melalui *method* atau `@property` (misalnya `@property def size(self) -> int:`) agar state tabel tidak bisa dirusak sembarangan dari luar kelas.
   * Validasi input (`berat > 0`, `status` valid, format `nomor_resi`) ditaruh langsung di dalam konstruktor (`__init__`) atau *setter* kelas `Paket`.
2. **Komposisi (*Composition / Has-A Relationship*):**
   * `HashTable` **memiliki** array statis berisi `Node` (`Separate Chaining`).
   * `Node` **memiliki** referensi ke objek `Paket` dan `Node` berikutnya (`next`).
3. **Tanggung Jawab Tunggal (*Single Responsibility Principle*):**
   * Kelas `ResiGenerator` khusus membuat nomor resi dinamis sesuai tahun sistem & urutan pesanan.
   * Kelas `Paket` khusus merepresentasikan dan memvalidasi data satu paket.
   * Kelas `Node` khusus merepresentasikan satu simpul pada *Singly Linked List*.
   * Kelas `HashTable` khusus mengelola penyimpanan, *hashing*, *collision handling*, dan *dynamic resizing*.
   * Kelas `PaketGenerator` khusus membangkitkan dataset CSV 1.500 paket dummy.
   * Kelas `BenchmarkRunner` khusus mengukur performa statis vs dinamis.
4. **Pemisahan Logika & Antarmuka (*Separation of Concerns*):**
   * Seluruh kelas domain (`Paket`, `Node`, `HashTable`, `ResiGenerator`) **dilarang** mengandung perintah `print()` atau `input()`. Semua interaksi CLI hanya ada di `main_modul_a.py` / kelas `CampusLogixCLI`.

## 3. Struktur Folder & Pemecahan File

```text
campuslogix/
├── data/
│   └── paket_dummy_1500.csv       # Dataset hasil generate (1.500 baris)
├── modul_a/
│   ├── __init__.py
│   ├── paket.py                   # Kelas ResiGenerator & Paket
│   ├── hash_table.py              # Kelas Node & HashTable (Separate Chaining + Rehash)
│   ├── generator.py               # Kelas PaketGenerator (1.500 data dummy ke CSV)
│   ├── benchmark.py               # Kelas BenchmarkRunner (statis vs dinamis)
│   └── test_hash_table.py         # Unit test mandiri untuk edge case
└── main_modul_a.py                # Menu/demo CLI untuk Modul A (semua print/input di sini)
```

## 4. Rancangan Daftar Kelas & Method Utama

| File | Kelas | Atribut Inti | Method Publik Utama |
| :--- | :--- | :--- | :--- |
| `paket.py` | `ResiGenerator` | `_counter: int`, `_tahun: int` | `generate(kode_barang: str) -> str`, `reset() -> None` |
| `paket.py` | `Paket` | `nomor_resi`, `nama_barang`, `pengirim`, `penerima`, `gedung_tujuan`, `berat`, `status` | `update_status(status_baru: str) -> None`, `to_dict() -> dict`, `from_dict(data: dict) -> Paket` (`@classmethod`) |
| `hash_table.py` | `Node` | `key: str`, `value: Paket`, `next: Optional[Node]` | `__repr__() -> str` |
| `hash_table.py` | `HashTable` | `_buckets`, `_capacity`, `_size`, `_load_factor_threshold`, `_resize_step`, `_collision_count`, `_resize_count`, `_auto_resize` | `insert(paket: Paket) -> bool`, `search(nomor_resi: str) -> Optional[Paket]`, `delete(nomor_resi: str) -> bool`, `update_status(nomor_resi: str, status_baru: str) -> bool`, `get_load_factor() -> float`, `get_stats() -> dict`, `display_bucket_summary(limit: int = 10) -> str` |
| `generator.py` | `PaketGenerator` | `_seed: int`, `_resi_gen: ResiGenerator` | `generate_dataset(jumlah: int = 1500) -> list[Paket]`, `simpan_ke_csv(path: str, data: list[Paket]) -> None` |
| `benchmark.py` | `BenchmarkRunner` | `_data: list[Paket]` | `jalankan_semua() -> dict`, `ukur_waktu_search(tabel: HashTable, iterasi: int = 10) -> float` |

*(Catatan: Method internal seperti `_hash_function(key: str) -> int`, `_resize() -> None`, dan `_rehash(buckets_lama: list) -> None` wajib diawali garis bawah `_` karena merupakan detail implementasi internal kelas `HashTable`.)*

## 5. Konvensi Penamaan & Gaya Kode (PEP 8)

* **Aturan Penamaan:**
  * Nama kelas: `PascalCase` (`Paket`, `Node`, `HashTable`, `ResiGenerator`).
  * Nama fungsi/method & variabel: `snake_case` (`nomor_resi`, `_hash_function`, `get_load_factor`).
  * Konstanta global: `UPPER_SNAKE_CASE` (`KAPASITAS_AWAL = 250`, `AMBANG_LOAD_FACTOR = 0.80`, `TAMBAHAN_KAPASITAS = 150`, `HASH_PRIME = 31`).
* **Dokumentasi Kode:**
  * Wajib menyertakan **type hints** pada seluruh parameter dan nilai balik method.
  * Gunakan *docstring* ringkas bergaya Google Style (deskripsi, `Args`, `Returns`).
  * Komentar `#` hanya menjelaskan **alasan logika (*why*)**, bukan mengulang isi kode (*what*).

## 6. Validasi Input & *Error Handling*

| Kondisi Input | Validasi | Tindakan |
| :--- | :--- | :--- |
| `nomor_resi` kosong atau bukan `str` | `if not isinstance(key, str) or not key.strip()` | `raise ValueError("Nomor resi tidak boleh kosong.")` |
| Format resi salah | Cek awalan `ARP-` dan minimal 3 segmen dipisah `-` | `raise ValueError("Format nomor resi tidak valid.")` |
| Objek bukan `Paket` saat `insert` | `if not isinstance(paket, Paket)` | `raise TypeError("Data harus berupa objek Paket.")` |
| `berat <= 0` | Validasi di konstruktor `Paket.__init__` | `raise ValueError("Berat paket harus lebih dari 0 kg.")` |
| `status` tidak dikenal | Cek keanggotaan pada `STATUS_VALID` | `raise ValueError(f"Status tidak valid: {status}")` |

## 7. Spesifikasi File CSV & Reprodusibilitas Dataset (`PaketGenerator`)

* **Path:** `data/paket_dummy_1500.csv`
* **Encoding & Separator:** `utf-8`, pemisah koma (`,`), menggunakan `newline=""` saat menulis dengan modul `csv`.
* **Header Kolom:**
  ```text
  nomor_resi,nama_barang,pengirim,penerima,gedung_tujuan,berat,status
  ```
* **Aturan Generate Nomor Resi & 1.500 Baris:**
  * Gunakan `random.seed(42)` agar data dummy selalu identik setiap kali program dijalankan saat demo atau penilaian.
  * Pilih barang secara acak dari daftar 10 barang (`HDM`, `INF`, `RTR`, `SWT`, `ARD`, `LAN`, `CTV`, `VLI`, `QRN`, `FLS`).
  * **Tahun dinamis:** `ResiGenerator` mengambil tahun berjalan dari sistem menggunakan `datetime.now().year` (bukan angka statis).
  * **Urutan sesuai pemesanan:** *Counter* `_counter` bertambah `+1` dari `1` hingga `1500` sesuai urutan pesanan masuk:
    ```python
    nomor_resi = f"ARP-{kode_barang}-{self._tahun}{self._counter:04d}"
    ```
  * `gedung_tujuan` sementara menggunakan *placeholder* 12 gedung kampus (`Gedung A` s.d. `Gedung L`) yang nantinya akan disinkronkan dengan vertex Modul B.
  * `berat` bervariasi realistis sesuai jenis barang (misal `0.1` kg untuk Flashdisk hingga `5.0` kg untuk Infokus/CCTV).

## 8. Standar *Benchmarking* Performa (`BenchmarkRunner`)

1. **Skenario A (Statis):** Buat `HashTable(capacity=250, auto_resize=False)` dan masukkan 1.500 data dari CSV.
2. **Skenario B (Dinamis):** Buat `HashTable(capacity=250, auto_resize=True)` dengan `AMBANG_LOAD_FACTOR = 0.80` dan `TAMBAHAN_KAPASITAS = 150`, lalu masukkan 1.500 data yang sama persis.
3. **Pengukuran Waktu Pencarian:**
   * Gunakan `time.perf_counter_ns()` (nanodetik) untuk akurasi tinggi.
   * Lakukan *warm-up* 1 kali sebelum pengukuran inti.
   * Cari seluruh 1.500 resi dan ulangi sebanyak **10 iterasi**, lalu hitung **rata-rata waktu pencarian per paket (dalam mikrodetik / $\mu\text{s}$)**.
4. **Metrik yang Wajib Dicetak:**
   * Kapasitas awal vs kapasitas akhir (`250` vs `1900`).
   * Jumlah *resize* yang terjadi (`11 kali`).
   * Total *collision* saat proses `insert` (statis vs dinamis).
   * Panjang rantai terpanjang (*max chain length*).
   * Rata-rata waktu pencarian per paket (statis vs dinamis).

## 9. Daftar Uji Wajib (`test_hash_table.py`)

1. **Insert & Search normal:** Semua 1.500 data berhasil disimpan (`table.size == 1500`) dan seluruhnya dapat ditemukan kembali tanpa satu pun data hilang pasca-11 kali *rehashing*.
2. **Penolakan duplikat:** Memasukkan resi yang sudah ada mengembalikan `False` dan tidak menambah `size`.
3. **Penanganan *collision* disengaja:** Uji dengan `capacity = 1` agar semua node menumpuk dalam satu *Linked List*, lalu pastikan `search` dan `delete` di posisi **head**, **tengah**, dan **tail** berjalan benar.
4. **Delete resi tidak ada:** Mengembalikan `False` dan tidak mengubah `size`.
5. **Batas *resizing* tepat:** Pada kapasitas `250`, data ke-`200` ($\alpha = 0.80$) **belum** memicu *resize*, sedangkan data ke-`201` ($\alpha = 0.804$) **langsung** memicu *resize* ke `400`.