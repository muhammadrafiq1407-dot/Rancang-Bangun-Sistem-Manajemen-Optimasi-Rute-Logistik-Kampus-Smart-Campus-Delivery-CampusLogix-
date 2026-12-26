# Modul A — Perancangan Algoritma & Pemilihan Struktur Data (`CampusLogix`)

Dokumen ini menetapkan keputusan perancangan inti untuk **Modul A: Manajemen Inventaris Paket Berbasis Hash Table** agar implementasi konsisten, memenuhi syarat *from scratch*, serta siap dipertanggungjawabkan secara logika di hadapan penguji.

---

## 1. Spesifikasi Data Paket & Format *Key* (Nomor Resi)

### 1.1 Format Nomor Resi (*Key*)
* **Pola:** `ARP-<KODE_BARANG>-<TAHUN><URUTAN>`
* **Aturan Pembentukan Dinamis:**
  * `<TAHUN>`: Diambil secara otomatis dari **tahun berjalan (sistem)** menggunakan `datetime.now().year` (tidak di-*hardcode*).
  * `<URUTAN>`: Menggunakan ***counter* inkremental (4 digit, *zero-padded* seperti `0001`, `0002`, ..., `1500`)** yang bertambah `+1` setiap ada pesanan masuk, sehingga mencerminkan urutan siapa yang lebih dulu memesan (FIFO).
  * *(Catatan: Jika suatu saat berganti tahun, `<TAHUN>` ikut berubah otomatis sesuai jam sistem.)*
* **Contoh (ilustrasi pada tahun 2026):**
  * `ARP-HDM-20260001` (Kabel HDMI, pemesan ke-1)
  * `ARP-ARD-20260425` (Modul Arduino, pemesan ke-425)
  * `ARP-FLS-20261500` (Flashdisk, pemesan ke-1500)
* **Normalisasi:** Seluruh *key* dinormalisasi dengan `.strip().upper()` agar pencarian tidak gagal akibat perbedaan huruf besar/kecil atau spasi tak sengaja.

### 1.2 Katalog 10 Barang & Pemetaan Kode Barang
| No. | Nama Barang | Kode Barang | Contoh Nomor Resi |
| :-- | :--- | :--- | :--- |
| 1 | Kabel HDMI | `HDM` | `ARP-HDM-20260001` |
| 2 | Infokus | `INF` | `ARP-INF-20260002` |
| 3 | Router | `RTR` | `ARP-RTR-20260003` |
| 4 | Switch | `SWT` | `ARP-SWT-20260004` |
| 5 | Modul Arduino | `ARD` | `ARP-ARD-20260005` |
| 6 | Kabel LAN | `LAN` | `ARP-LAN-20260006` |
| 7 | CCTV | `CTV` | `ARP-CTV-20260007` |
| 8 | Bola Voli | `VLI` | `ARP-VLI-20260008` |
| 9 | Al-Qur'an | `QRN` | `ARP-QRN-20260009` |
| 10 | Flashdisk | `FLS` | `ARP-FLS-20260010` |

### 1.3 Skema Objek `Paket` (*Value*)
Setiap objek `Paket` menyimpan atribut berikut:
* `nomor_resi: str` — identitas unik paket (*key*).
* `nama_barang: str` — salah satu dari 10 jenis barang kampus di atas.
* `pengirim: str` — nama pengirim/unit asal.
* `penerima: str` — nama penerima.
* `gedung_tujuan: str` — titik tujuan (akan terhubung ke vertex graf di Modul B).
* `berat: float` — berat paket dalam satuan kilogram (`kg`), wajib $> 0$.
* `status: str` — nilai valid: `"Diproses"`, `"Dalam Pengiriman"`, `"Selesai"`, `"Dibatalkan"`.

---

## 2. Desain Struktur Data `HashTable` (*From Scratch*)

* **Batasan *From Scratch*:** Kelas `HashTable` **dilarang** memakai `dict` atau `set` bawaan Python sebagai penyimpanan internal. Penyimpanan *bucket* wajib menggunakan `list` berukuran tetap yang diinisialisasi `[None] * capacity`, di mana setiap slot berisi `head` dari *Singly Linked List* buatan sendiri (`Node`).
* **Kapasitas Awal (`m`):** `250` slot.
* **Struktur `Node` (Separate Chaining):**
  * `key: str` (menyimpan Nomor Resi)
  * `value: Paket` (menyimpan objek `Paket`)
  * `next: Node | None` (pointer ke node berikutnya dalam satu *bucket*)

### 2.1 Alasan Memilih *Separate Chaining* (Linked List)
1. **Tidak terpengaruh *primary/secondary clustering*:** Berbeda dengan *Open Addressing*, data yang bertabrakan hanya menumpuk di rantai *bucket* yang sama dan tidak merembet mengganggu slot tetangga.
2. **Operasi `Delete` bersih tanpa *tombstone*:** Menghapus paket cukup memutus pointer `next` pada *Linked List*, tanpa meninggalkan penanda *deleted* yang merumitkan perhitungan *load factor* maupun memperlambat pencarian.
3. **Aman meski mendekati $\alpha = 0.80$:** Pada *Open Addressing*, performa turun drastis ketika *load factor* melewati $0.70$, sedangkan *Separate Chaining* tetap stabil dengan rata-rata panjang rantai $< 1$ selama $\alpha \le 0.80$.

---

## 3. Desain *Custom Hash Function*

### 3.1 Algoritma: *Polynomial Rolling Hash*
Karena format *key* memiliki awalan dan tahun yang seragam (`ARP-...-<TAHUN>...`), fungsi hash biasa yang hanya menjumlahkan kode ASCII karakter akan menghasilkan banyak tabrakan (*collision*). Oleh karena itu, digunakan **Polynomial Rolling Hash** dengan basis bilangan prima `p = 31`:

$$h(k) = \left( \sum_{i=0}^{L-1} \text{ord}(k[i]) \cdot p^{L-1-i} \right) \bmod m$$

Dalam implementasi perulangan (metode Horner agar efisien dan mencegah angka terlalu besar):
1. Inisialisasi `hash_value = 0` dan `prime = 31`.
2. Untuk setiap karakter `ch` pada `key`:
   `hash_value = (hash_value * prime + ord(ch))`
3. Indeks akhir: `index = hash_value % self.capacity`.

### 3.2 Cara Meminimalkan *Collision*
* Mempertimbangkan **posisi karakter**, sehingga perbedaan kecil pada urutan pesanan (misal `0001` vs `0010`) tetap menghasilkan nilai hash yang jauh berbeda.
* Menggunakan basis prima `31` untuk menyebarkan pola karakter alfanumerik secara merata ke seluruh rentang slot `0` sampai `m - 1`.

### 3.3 Contoh Perhitungan Indeks Manual (Untuk Tabel 1.b)
Misal `key = "ARP-HDM-20260001"` (panjang 16 karakter) dengan `prime = 31` dan `capacity = 250`. Inisialisasi awal: `h = 0`.

| Langkah | Karakter | Nilai ASCII | Perhitungan Horner (`h * 31 + ord(ch)`) | Nilai `h` |
| :--: | :--: | :--: | :--- | :--- |
| 1 | `'A'` | `65` | `0 * 31 + 65` | `65` |
| 2 | `'R'` | `82` | `65 * 31 + 82` | `2097` |
| 3 | `'P'` | `80` | `2097 * 31 + 80` | `65087` |
| 4 | `'-'` | `45` | `65087 * 31 + 45` | `2017742` |
| 5 | `'H'` | `72` | `2017742 * 31 + 72` | `62550074` |
| 6 | `'D'` | `68` | `62550074 * 31 + 68` | `1939052362` |
| 7 | `'M'` | `77` | `1939052362 * 31 + 77` | `60110623299` |
| 8 | `'-'` | `45` | `60110623299 * 31 + 45` | `1863429322314` |
| 9 | `'2'` | `50` | `1863429322314 * 31 + 50` | `57766308991784` |
| 10 | `'0'` | `48` | `57766308991784 * 31 + 48` | `1790755578745352` |
| 11 | `'2'` | `50` | `1790755578745352 * 31 + 50` | `55513422941105962` |
| 12 | `'6'` | `54` | `55513422941105962 * 31 + 54` | `1720916111174284876` |
| 13 | `'0'` | `48` | `1720916111174284876 * 31 + 48` | `53348399446402831204` |
| 14 | `'0'` | `48` | `53348399446402831204 * 31 + 48` | `1653800382838487767372` |
| 15 | `'0'` | `48` | `1653800382838487767372 * 31 + 48` | `51267811867993120788580` |
| 16 | `'1'` | `49` | `51267811867993120788580 * 31 + 49` | `1589302167907786744446029` |

* **Perhitungan indeks akhir:**
  `index = h % 250 = 1589302167907786744446029 % 250 = 29`
* Jadi, paket dengan nomor resi **`ARP-HDM-20260001`** ditempatkan pada **bucket indeks ke-29** (berada dalam rentang valid `0` hingga `249`).

---

## 4. Perilaku Operasi Dasar & *Edge Case*

| Operasi | Perilaku Normal | *Edge Case* | Kompleksitas Waktu (Avg / Worst) |
| :--- | :--- | :--- | :--- |
| **`insert(paket)`** | Hitung indeks; jika slot kosong, buat `Node` baru. Jika sudah terisi (*collision*), telusuri rantai untuk cek duplikat lalu tambahkan node baru. | Jika `nomor_resi` sudah ada (duplikat), kembalikan `False` (tolak duplikasi). Cek *load factor* untuk memicu *resize*. | $O(1)$ amortized / $O(n)$ saat *rehash* |
| **`search(nomor_resi)`** | Hitung indeks, telusuri *Linked List* pada *bucket* tersebut sampai `node.key == key`. | Jika tidak ditemukan, kembalikan `None`. | $O(1)$ / $O(n)$ |
| **`delete(nomor_resi)`** | Hitung indeks, telusuri rantai dengan pointer `prev` dan `curr`. Hapus node (kasus *head*, tengah, atau akhir), kurangi `self.size`. | Jika tidak ditemukan, kembalikan `False`. | $O(1)$ / $O(n)$ |
| **`update_status(nomor_resi, status_baru)`** | Panggil `search(nomor_resi)`, validasi `status_baru`, lalu perbarui atribut `paket.status`. | Jika resi tidak ada atau status tidak valid, kembalikan `False` / *raise* `ValueError`. | $O(1)$ / $O(n)$ |

---

## 5. Aturan *Load Factor* & *Dynamic Resizing (Rehashing)*

### 5.1 Spesifikasi Ketentuan
* **Kapasitas awal ($m_0$):** `250`
* **Ambang batas *load factor* ($\alpha$):** $\alpha = \frac{n}{m} > 0.80$
* **Penambahan kapasitas (*incremental step*):** `+150` slot setiap kali *resize* terpicu ($60\%$ dari kapasitas awal `250`).
  * Rumus: `new_capacity = self.capacity + 150`
* **Waktu pengecekan:** Dilakukan **setelah** proses `insert` berhasil menambahkan node baru dan menaikkan `self.size += 1`.
* **Kebijakan penyusutan (*shrinking*):** Tidak diterapkan (*upsizing only*) untuk menjaga stabilitas operasi dan menghindari *thrashing* (naik-turun *resize* berulang) saat paket selesai dihapus.

### 5.2 Peta Perjalanan *Resizing* untuk 1.500 Data Dummy
Dengan kapasitas awal `250`, ambang $\alpha > 0.80$, dan kenaikan tetap `+150`:

| Tahap | Kapasitas ($m$) | Batas Elemen ($\lfloor 0.80 \times m \rfloor$) | Pemicu *Resize* (pada $n$) | Aksi |
| :-- | :--: | :--: | :--: | :--- |
| Awal | `250` | `200` | `n = 201` ($\alpha = 0.804$) | Resize #1 $\rightarrow$ `400` |
| Resize #1 | `400` | `320` | `n = 321` ($\alpha = 0.8025$) | Resize #2 $\rightarrow$ `550` |
| Resize #2 | `550` | `440` | `n = 441` ($\alpha = 0.8018$) | Resize #3 $\rightarrow$ `700` |
| Resize #3 | `700` | `560` | `n = 561` ($\alpha = 0.8014$) | Resize #4 $\rightarrow$ `850` |
| Resize #4 | `850` | `680` | `n = 681` ($\alpha = 0.8012$) | Resize #5 $\rightarrow$ `1000` |
| Resize #5 | `1000` | `800` | `n = 801` ($\alpha = 0.8010$) | Resize #6 $\rightarrow$ `1150` |
| Resize #6 | `1150` | `920` | `n = 921` ($\alpha = 0.8009$) | Resize #7 $\rightarrow$ `1300` |
| Resize #7 | `1300` | `1040` | `n = 1041` ($\alpha = 0.8008$) | Resize #8 $\rightarrow$ `1450` |
| Resize #8 | `1450` | `1160` | `n = 1161` ($\alpha = 0.8007$) | Resize #9 $\rightarrow$ `1600` |
| Resize #9 | `1600` | `1280` | `n = 1281` ($\alpha = 0.8006$) | Resize #10 $\rightarrow$ `1750` |
| Resize #10 | `1750` | `1400` | `n = 1401` ($\alpha = 0.8006$) | Resize #11 $\rightarrow$ `1900` |
| Akhir | `1900` | `1520` | *Berhenti pada `n = 1500`* | $\alpha_{\text{akhir}} = \frac{1500}{1900} \approx \mathbf{0.7895}$ |

---

## 6. Skenario Analisis *Collision* & Performa

* **Definisi 1 *Collision*:** Terjadi ketika saat `insert(paket)` dijalankan, *bucket* `self.buckets[index]` **sudah tidak `None`** (sudah ada minimal satu `Node` di indeks tersebut).
* **Desain Perbandingan (Sebelum vs Sesudah *Resizing*):**
  1. **Tabel Statis (tanpa *resize*, $m = 250$):** Seluruh 1.500 data dipaksa masuk ke 250 slot ($\alpha = 6.0$), sehingga rata-rata panjang rantai adalah 6 node dan jumlah *collision* membengkak.
  2. **Tabel Dinamis (dengan *resize*, $m_0 = 250 \rightarrow 1900$):** Catat jumlah *collision* dan rata-rata waktu pencarian `search` untuk seluruh 1.500 resi, lalu bandingkan dengan tabel statis serta catat *snapshot* sebelum dan sesudah *rehash* terjadi.

---

## 7. Catatan Antisipasi Pertanyaan Dosen (Wajib Dipahami)

1. **"Kenapa naiknya +150 tetap, bukan dikali 2 ($2m$) atau bilangan prima?"**
   * *Jawaban jujur & logis:* Penambahan `+150` ($+60\%$ kapasitas awal) dipilih agar pertumbuhan memori lebih terkendali dan tidak langsung melompat terlalu besar pada skala kampus. Namun kami menyadari *trade-off*-nya: untuk mencapai `n = 1500` diperlukan **11 kali *rehashing*** (kompleksitas *insert* total menjadi sedikit lebih tinggi dibanding strategi penggandaan $2m$ yang hanya membutuhkan 3 kali *rehashing*: $250 \rightarrow 500 \rightarrow 1000 \rightarrow 2000$). Selain itu, kapasitas seperti `250`, `400`, `1000` bukan bilangan prima sehingga kualitas penyebaran sangat bergantung pada basis prima `31` di *Polynomial Rolling Hash*.
2. **"Apakah `insert` di `HashTable` kamu selalu $O(1)$?"**
   * *Jawaban tepat:* **Tidak selalu.** Rata-rata (*average case*) dan *amortized*-nya $O(1)$, tetapi pada saat *load factor* melewati `0.80` dan memicu *rehashing*, kompleksitas *worst-case*-nya adalah $O(n)$ karena seluruh elemen harus dihitung ulang indeksnya dan dipindahkan ke *bucket* baru.
3. **"Di dalam `HashTable`, ada pakai `dict` Python?"**
   * *Jawaban tepat:* **Tidak sama sekali.** Hanya memakai `list` statis untuk slot *bucket* dan kelas `Node` untuk *Singly Linked List*.