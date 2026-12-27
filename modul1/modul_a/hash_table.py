"""Implementasi Hash Table from scratch dengan Separate Chaining dan Rehashing."""

from typing import Dict, List, Optional

from modul_a.paket import Paket, _validasi_dan_normalisasi_resi

KAPASITAS_AWAL: int = 250
AMBANG_LOAD_FACTOR: float = 0.80
FAKTOR_RESIZE: int = 2
HASH_PRIME: int = 31


class Node:
    """Simpul tunggal pada Singly Linked List untuk Separate Chaining."""

    def __init__(
        self,
        key: str,
        value: Paket,
        next_node: Optional["Node"] = None,
    ) -> None:
        """Membuat simpul baru yang menyimpan pasangan key dan objek Paket.

        Args:
            key: Nomor resi sebagai kunci pencarian.
            value: Objek Paket yang disimpan.
            next_node: Referensi ke simpul berikutnya pada bucket yang sama.
        """
        self.key: str = key
        self.value: Paket = value
        self.next: Optional[Node] = next_node

    def __repr__(self) -> str:
        return f"Node(key={self.key!r}, has_next={self.next is not None})"


class HashTable:
    """Hash Table from scratch tanpa dict/set internal dengan Separate Chaining."""

    def __init__(
        self,
        capacity: int = KAPASITAS_AWAL,
        load_factor_threshold: float = AMBANG_LOAD_FACTOR,
        resize_factor: int = FAKTOR_RESIZE,
        auto_resize: bool = True,
    ) -> None:
        """Menginisialisasi Hash Table dengan array statis berisi Node.

        Args:
            capacity: Kapasitas awal jumlah slot bucket.
            load_factor_threshold: Ambang batas load factor pemicu resize.
            resize_factor: Faktor pengali kapasitas setiap kali resize terjadi.
            auto_resize: Aktifkan dynamic resizing jika True.

        Raises:
            ValueError: Jika capacity <= 0 atau resize_factor < 2.
        """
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

    @property
    def capacity(self) -> int:
        """Jumlah slot bucket saat ini."""
        return self._capacity

    @property
    def size(self) -> int:
        """Jumlah paket unik yang tersimpan."""
        return self._size

    @property
    def collision_count(self) -> int:
        """Total collision yang tercatat saat operasi insert."""
        return self._collision_count

    @property
    def resize_count(self) -> int:
        """Jumlah proses dynamic resizing yang telah terjadi."""
        return self._resize_count

    @property
    def auto_resize(self) -> bool:
        """Status apakah dynamic resizing aktif."""
        return self._auto_resize

    @property
    def resize_history(self) -> List[tuple]:
        """Riwayat peristiwa dynamic resizing."""
        return list(self._resize_history)

    def _hash_function(self, key: str) -> int:
        """Menghitung indeks bucket menggunakan Polynomial Rolling Hash (Horner).

        Args:
            key: Nomor resi yang sudah divalidasi dan dinormalisasi.

        Returns:
            Indeks bucket pada rentang 0 sampai capacity - 1.
        """
        hash_value = 0
        for ch in key:
            hash_value = hash_value * HASH_PRIME + ord(ch)
        return hash_value % self._capacity

    def _resize(self) -> None:
        """Menggandakan kapasitas bucket sesuai faktor resize lalu melakukan rehashing."""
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

    def _rehash(self, buckets_lama: List[Optional[Node]]) -> None:
        """Memindahkan seluruh node lama ke array bucket berkapasitas baru.

        Args:
            buckets_lama: Array bucket sebelum ukuran kapasitas dinaikkan.
        """
        for head in buckets_lama:
            current = head
            while current is not None:
                # Simpan pointer next sebelum memutus rantai node lama.
                next_node = current.next
                index = self._hash_function(current.key)
                current.next = self._buckets[index]
                self._buckets[index] = current
                current = next_node

    def insert(self, paket: Paket) -> bool:
        """Menyisipkan objek Paket baru ke dalam Hash Table.

        Args:
            paket: Objek Paket yang akan disimpan.

        Returns:
            True jika berhasil disisipkan, False jika nomor resi sudah ada.

        Raises:
            TypeError: Jika argumen paket bukan instance dari kelas Paket.
        """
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

    def search(self, nomor_resi: str) -> Optional[Paket]:
        """Mencari objek Paket berdasarkan nomor resi.

        Args:
            nomor_resi: Nomor resi paket yang dicari.

        Returns:
            Objek Paket jika ditemukan, atau None jika tidak ada.

        Raises:
            ValueError: Jika nomor resi kosong atau formatnya tidak valid.
        """
        key = _validasi_dan_normalisasi_resi(nomor_resi)
        index = self._hash_function(key)
        current = self._buckets[index]

        while current is not None:
            if current.key == key:
                return current.value
            current = current.next

        return None

    def search_by_keyword(self, keyword: str = "", limit: int = 15) -> List[Paket]:
        """Mencari daftar paket berdasarkan kata kunci bebas atau mengambil sebagian data.

        Args:
            keyword: Potongan resi, nama barang, pengirim, penerima, gedung, atau status.
                Jika kosong, mengembalikan hingga ``limit`` paket pertama yang tersimpan.
            limit: Batas maksimum hasil yang dikembalikan.

        Returns:
            Daftar objek Paket yang cocok dengan kata kunci.
        """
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

    def delete(self, nomor_resi: str) -> bool:
        """Menghapus paket dari Hash Table berdasarkan nomor resi.

        Args:
            nomor_resi: Nomor resi paket yang akan dihapus.

        Returns:
            True jika berhasil dihapus, False jika resi tidak ditemukan.

        Raises:
            ValueError: Jika nomor resi kosong atau formatnya tidak valid.
        """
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

    def update_status(self, nomor_resi: str, status_baru: str) -> bool:
        """Memperbarui status pengiriman sebuah paket yang sudah tersimpan.

        Args:
            nomor_resi: Nomor resi paket yang ingin diperbarui.
            status_baru: Status baru yang valid.

        Returns:
            True jika paket ditemukan dan diperbarui, False jika tidak ada.

        Raises:
            ValueError: Jika nomor resi atau status_baru tidak valid.
        """
        paket = self.search(nomor_resi)
        if paket is None:
            return False

        paket.update_status(status_baru)
        return True

    def get_load_factor(self) -> float:
        """Menghitung rasio jumlah elemen terhadap kapasitas bucket saat ini.

        Returns:
            Nilai load factor (size / capacity).
        """
        return self._size / self._capacity

    def get_stats(self) -> Dict[str, object]:
        """Mengumpulkan metrik statistik distribusi dan performa Hash Table.

        Returns:
            Dictionary berisi metrik kapasitas, ukuran, load factor, collision,
            resize count, dan panjang rantai maksimum.
        """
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

    def get_bucket_index(self, nomor_resi: str) -> int:
        """Mengembalikan indeks bucket hasil hash dari nomor resi.

        Args:
            nomor_resi: Nomor resi yang akan dihitung indeksnya.

        Returns:
            Indeks bucket pada rentang 0 sampai capacity - 1.
        """
        key = _validasi_dan_normalisasi_resi(nomor_resi)
        return self._hash_function(key)

    def get_bucket_chain(self, index: int) -> List[str]:
        """Mengembalikan daftar nomor resi pada rantai bucket tertentu.

        Args:
            index: Indeks slot bucket yang valid.

        Returns:
            Daftar key dari head hingga tail pada bucket tersebut.
        """
        if not (0 <= index < self._capacity):
            raise IndexError(f"Indeks bucket {index} di luar rentang 0..{self._capacity - 1}.")
        keys: List[str] = []
        current = self._buckets[index]
        while current is not None:
            keys.append(current.key)
            current = current.next
        return keys

    def get_collision_buckets(self, limit: int = 10) -> List[tuple]:
        """Mengembalikan daftar bucket yang mengalami collision (rantai > 1).

        Args:
            limit: Jumlah maksimum bucket yang dikembalikan.

        Returns:
            List tuple (index, panjang_rantai, list_keys) urut rantai terpanjang.
        """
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

    def get_chain_distribution(self) -> List[tuple]:
        """Menghitung distribusi jumlah bucket berdasarkan panjang rantai.

        Returns:
            List tuple (panjang_rantai, jumlah_bucket) terurut naik.
        """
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

    def display_bucket_summary(self, limit: int = 10) -> str:
        """Menyusun ringkasan visual isi sejumlah bucket pertama dalam bentuk teks.

        Args:
            limit: Jumlah slot bucket awal yang ditampilkan.

        Returns:
            String multi-baris ringkasan rantai node per bucket.
        """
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
