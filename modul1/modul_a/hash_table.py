
from typing import Dict, List, Optional

from modul_a.paket import Paket, _validasi_dan_normalisasi_resi

KAPASITAS_AWAL: int = 250
AMBANG_LOAD_FACTOR: float = 0.80
FAKTOR_RESIZE: int = 2
HASH_PRIME: int = 31


# Fungsi: Node linked list untuk rantai bucket (chaining).
class Node:

    # Fungsi: Menginisialisasi objek dengan parameter awal.
    def __init__(
        self,
        key: str,
        value: Paket,
        next_node: Optional["Node"] = None,
    ) -> None:
        self.key: str = key
        self.value: Paket = value
        self.next: Optional[Node] = next_node

    # Fungsi: Representasi teks objek untuk debugging.
    def __repr__(self) -> str:
        return f"Node(key={self.key!r}, has_next={self.next is not None})"


# Fungsi: Hash table dengan separate chaining dan auto-resize.
class HashTable:

    # Fungsi: Menginisialisasi objek dengan parameter awal.
    def __init__(
        self,
        capacity: int = KAPASITAS_AWAL,
        load_factor_threshold: float = AMBANG_LOAD_FACTOR,
        resize_factor: int = FAKTOR_RESIZE,
        auto_resize: bool = True,
    ) -> None:
        if capacity <= 0:
            raise ValueError("Kapasitas awal harus lebih dari 0.")
        if resize_factor < 2:
            raise ValueError("Faktor resize harus minimal 2.")

        self._capacity: int = capacity
        self._buckets: List[Optional[Node]] = [None] * capacity
        self._size: int = 0
        self._load_factor_threshold: float = load_factor_threshold
        self._resize_factor: int = resize_factor
        self._collision_count: int = 0
        self._resize_count: int = 0
        self._auto_resize: bool = auto_resize
        # Menyimpan (tahap, trigger_n, cap_lama, cap_baru, lf_lama, lf_baru, collision).
        self._resize_history: List[tuple] = []

    # Fungsi: Properti jumlah bucket.
    @property
    def capacity(self) -> int:
        return self._capacity

    # Fungsi: Properti jumlah elemen tersimpan.
    @property
    def size(self) -> int:
        return self._size

    # Fungsi: Properti jumlah collision yang terjadi.
    @property
    def collision_count(self) -> int:
        return self._collision_count

    # Fungsi: Properti jumlah resize yang pernah dilakukan.
    @property
    def resize_count(self) -> int:
        return self._resize_count

    # Fungsi: Properti status auto-resize aktif/tidak.
    @property
    def auto_resize(self) -> bool:
        return self._auto_resize

    # Fungsi: Properti riwayat resize.
    @property
    def resize_history(self) -> List[tuple]:
        return list(self._resize_history)

    # Fungsi: Mengubah kunci (resi) menjadi indeks bucket.
    def _hash_function(self, key: str) -> int:
        hash_value = 0
        for ch in key:
            hash_value = hash_value * HASH_PRIME + ord(ch)
        return hash_value % self._capacity

    # Fungsi: Memperbesar kapasitas tabel.
    def _resize(self) -> None:
        buckets_lama = self._buckets
        kapasitas_lama = self._capacity
        lf_sebelum = self._size / kapasitas_lama
        collision_sebelum = self._collision_count

        self._capacity *= self._resize_factor
        self._buckets = [None] * self._capacity
        self._resize_count += 1
        self._rehash(buckets_lama)

        lf_sesudah = self._size / self._capacity
        self._resize_history.append(
            (
                self._resize_count,
                self._size,
                kapasitas_lama,
                self._capacity,
                lf_sebelum,
                lf_sesudah,
                collision_sebelum,
            )
        )

    # Fungsi: Memasukkan ulang semua node ke bucket baru setelah resize.
    def _rehash(self, buckets_lama: List[Optional[Node]]) -> None:
        for head in buckets_lama:
            current = head
            while current is not None:
                # Simpan pointer next sebelum memutus rantai node lama.
                next_node = current.next
                index = self._hash_function(current.key)
                current.next = self._buckets[index]
                self._buckets[index] = current
                current = next_node

    # Fungsi: Menambah paket ke tabel (mengembalikan False jika resi sudah ada).
    def insert(self, paket: Paket) -> bool:
        if not isinstance(paket, Paket):
            raise TypeError("Data harus berupa objek Paket.")

        key = _validasi_dan_normalisasi_resi(paket.nomor_resi)
        index = self._hash_function(key)
        head = self._buckets[index]

        # Cek duplikat sepanjang rantai bucket sebelum menambahkan node baru.
        current = head
        while current is not None:
            if current.key == key:
                return False
            current = current.next

        # Collision dihitung saat bucket tujuan sudah memiliki minimal satu node.
        if head is not None:
            self._collision_count += 1

        new_node = Node(key=key, value=paket, next_node=head)
        self._buckets[index] = new_node
        self._size += 1

        if self._auto_resize and self.get_load_factor() > self._load_factor_threshold:
            self._resize()

        return True

    # Fungsi: Mencari paket berdasarkan nomor resi.
    def search(self, nomor_resi: str) -> Optional[Paket]:
        key = _validasi_dan_normalisasi_resi(nomor_resi)
        index = self._hash_function(key)
        current = self._buckets[index]

        while current is not None:
            if current.key == key:
                return current.value
            current = current.next

        return None

    # Fungsi: Mencari paket berdasarkan kata kunci.
    def search_by_keyword(self, keyword: str = "", limit: int = 15) -> List[Paket]:
        batas = max(0, limit)
        if batas == 0:
            return []

        kata = keyword.strip().lower()
        hasil: List[Paket] = []

        for head in self._buckets:
            current = head
            while current is not None:
                paket = current.value
                if not kata or (
                    kata in paket.nomor_resi.lower()
                    or kata in paket.nama_barang.lower()
                    or kata in paket.pengirim.lower()
                    or kata in paket.penerima.lower()
                    or kata in paket.gedung_tujuan.lower()
                    or kata in paket.status.lower()
                ):
                    hasil.append(paket)
                    if len(hasil) >= batas:
                        return hasil
                current = current.next

        return hasil

    # Fungsi: Menghapus paket berdasarkan nomor resi.
    def delete(self, nomor_resi: str) -> bool:
        key = _validasi_dan_normalisasi_resi(nomor_resi)
        index = self._hash_function(key)
        prev: Optional[Node] = None
        current = self._buckets[index]

        while current is not None:
            if current.key == key:
                if prev is None:
                    self._buckets[index] = current.next
                else:
                    prev.next = current.next
                self._size -= 1
                return True
            prev = current
            current = current.next

        return False

    # Fungsi: Memperbarui status paket berdasarkan nomor resi.
    def update_status(self, nomor_resi: str, status_baru: str) -> bool:
        paket = self.search(nomor_resi)
        if paket is None:
            return False

        paket.update_status(status_baru)
        return True

    # Fungsi: Menghitung load factor tabel.
    def get_load_factor(self) -> float:
        return self._size / self._capacity

    # Fungsi: Mengambil statistik tabel (kapasitas, collision, dll).
    def get_stats(self) -> Dict[str, object]:
        max_chain_length = 0
        bucket_terisi = 0

        for head in self._buckets:
            if head is not None:
                bucket_terisi += 1
                chain_len = 0
                current: Optional[Node] = head
                while current is not None:
                    chain_len += 1
                    current = current.next
                if chain_len > max_chain_length:
                    max_chain_length = chain_len

        return {
            "capacity": self._capacity,
            "size": self._size,
            "load_factor": self.get_load_factor(),
            "collision_count": self._collision_count,
            "resize_count": self._resize_count,
            "bucket_terisi": bucket_terisi,
            "max_chain_length": max_chain_length,
            "auto_resize": self._auto_resize,
        }

    # Fungsi: Mengambil indeks bucket dari sebuah resi.
    def get_bucket_index(self, nomor_resi: str) -> int:
        key = _validasi_dan_normalisasi_resi(nomor_resi)
        return self._hash_function(key)

    # Fungsi: Mengambil isi rantai pada bucket tertentu.
    def get_bucket_chain(self, index: int) -> List[str]:
        if not (0 <= index < self._capacity):
            raise IndexError(f"Indeks bucket {index} di luar rentang 0..{self._capacity - 1}.")
        keys: List[str] = []
        current = self._buckets[index]
        while current is not None:
            keys.append(current.key)
            current = current.next
        return keys

    # Fungsi: Mengambil bucket dengan rantai terpanjang/collision.
    def get_collision_buckets(self, limit: int = 10) -> List[tuple]:
        collisions: List[tuple] = []
        for idx in range(self._capacity):
            current = self._buckets[idx]
            if current is None or current.next is None:
                continue
            keys: List[str] = []
            while current is not None:
                keys.append(current.key)
                current = current.next
            collisions.append((idx, len(keys), keys))

        collisions.sort(key=lambda item: (-item[1], item[0]))
        return collisions[: max(0, limit)]

    # Fungsi: Mengambil distribusi panjang rantai bucket.
    def get_chain_distribution(self) -> List[tuple]:
        max_len = 0
        lengths: List[int] = []
        for head in self._buckets:
            chain_len = 0
            current = head
            while current is not None:
                chain_len += 1
                current = current.next
            lengths.append(chain_len)
            if chain_len > max_len:
                max_len = chain_len

        counts = [0] * (max_len + 1)
        for length in lengths:
            counts[length] += 1

        return [(length, count) for length, count in enumerate(counts) if count > 0]

    # Fungsi: Membuat ringkasan teks bucket.
    def display_bucket_summary(self, limit: int = 10) -> str:
        batas = max(0, min(limit, self._capacity))
        lines: List[str] = []

        for idx in range(batas):
            current = self._buckets[idx]
            if current is None:
                lines.append(f"Bucket [{idx:03d}]: (kosong)")
                continue

            keys: List[str] = []
            while current is not None:
                keys.append(current.key)
                current = current.next
            lines.append(f"Bucket [{idx:03d}]: " + " -> ".join(keys))

        return "\n".join(lines)
