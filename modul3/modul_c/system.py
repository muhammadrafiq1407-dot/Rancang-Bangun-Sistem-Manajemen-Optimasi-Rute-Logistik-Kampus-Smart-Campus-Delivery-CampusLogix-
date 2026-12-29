
from __future__ import annotations

import csv
from pathlib import Path
from typing import List, Optional

from modul_a.hash_table import (
    AMBANG_LOAD_FACTOR,
    FAKTOR_RESIZE,
    KAPASITAS_AWAL,
    HashTable,
)
from modul_a.paket import KATALOG_BARANG, Paket, ResiGenerator
from modul_b.graph import CampusGraph
from modul_b.graph_loader import POS_UTAMA, GraphLoader
from modul_b.structures import Queue, Stack

from modul_c.models import LogEntry, map_gedung_placeholder


# Fungsi: Kelas sistem yang mengintegrasikan hash table, graf, queue, dan stack.
class CampusLogixSystem:

    # Fungsi: Menyiapkan semua struktur data sistem.
    def __init__(self, pos_utama: str = POS_UTAMA) -> None:
        self._pos_utama: str = pos_utama
        self._hash_table: HashTable = HashTable(
            capacity=KAPASITAS_AWAL,
            load_factor_threshold=AMBANG_LOAD_FACTOR,
            resize_factor=FAKTOR_RESIZE,
            auto_resize=True,
        )
        self._graph: CampusGraph = GraphLoader.build_default_campus_graph()
        self._delivery_queue: Queue = Queue()
        self._history_stack: Stack = Stack()
        self._resi_gen: ResiGenerator = ResiGenerator()
        self._total_paket_dibuat: int = 0
        self._mapped_destination_count: int = 0
        self._last_skipped_stale: List[str] = []
        self._bootstrapped_resis: List[str] = []

    # Fungsi: Properti hash table paket.
    @property
    def hash_table(self) -> HashTable:
        return self._hash_table

    # Fungsi: Properti graf kampus.
    @property
    def graph(self) -> CampusGraph:
        return self._graph

    # Fungsi: Properti antrean pengiriman.
    @property
    def delivery_queue(self) -> Queue:
        return self._delivery_queue

    # Fungsi: Properti stack riwayat.
    @property
    def history_stack(self) -> Stack:
        return self._history_stack

    # Fungsi: Properti lokasi pos utama.
    @property
    def pos_utama(self) -> str:
        return self._pos_utama

    # Fungsi: Properti total paket yang dibuat.
    @property
    def total_paket_dibuat(self) -> int:
        return self._total_paket_dibuat

    # Fungsi: Properti jumlah tujuan terpetakan ke graf.
    @property
    def mapped_destination_count(self) -> int:
        return self._mapped_destination_count

    # Fungsi: Properti resi yang dilewati karena kedaluwarsa.
    @property
    def last_skipped_stale(self) -> List[str]:
        return list(self._last_skipped_stale)

    # Fungsi: Membuat nomor resi unik.
    def _generate_unique_resi(self, kode_barang: str) -> str:
        while True:
            kandidat = self._resi_gen.generate(kode_barang)
            if self._hash_table.search(kandidat) is None:
                return kandidat

    # Fungsi: Memformat jalur menjadi teks singkat.
    def _format_rute_singkat(self, path: List[str]) -> str:
        if not path:
            return "(rute tidak tersedia)"
        return " -> ".join(path)

    # Fungsi: Menutup paket dan mencatat ke riwayat.
    def _tutup_paket(self, nomor_resi: str, status_akhir: str) -> LogEntry:
        paket = self._hash_table.search(nomor_resi)
        if paket is None:
            resi_normal = nomor_resi.strip().upper()
            raise ValueError(
                f"Paket dengan resi '{resi_normal}' tidak ditemukan atau sudah dihapus."
            )

        rute = self._graph.bfs_shortest_hops(self._pos_utama, paket.gedung_tujuan)
        path = rute["path"]
        if not isinstance(path, list):
            path = []

        paket.update_status(status_akhir)
        entry = LogEntry(
            nomor_resi=paket.nomor_resi,
            nama_barang=paket.nama_barang,
            gedung_tujuan=paket.gedung_tujuan,
            status_akhir=status_akhir,
            rute_singkat=self._format_rute_singkat(path),
            total_jarak=int(rute["total_distance"]) if rute["found"] else 0,
            hops=int(rute["hops"]) if rute["found"] else 0,
        )

        # Catat ke Stack riwayat TERLEBIH DAHULU sebelum menghapus dari HashTable.
        self._history_stack.push(entry)
        self._hash_table.delete(paket.nomor_resi)
        return entry

    # Fungsi: Memuat data awal dan mengisi antrean.
    def bootstrap(
        self,
        csv_paket_path: str,
        csv_graf_path: Optional[str] = None,
        batch_antrean: int = 30,
    ) -> dict[str, object]:
        paket_path = Path(csv_paket_path)
        if not paket_path.exists():
            raise FileNotFoundError(f"File CSV paket tidak ditemukan: {csv_paket_path}")

        if csv_graf_path is not None and Path(csv_graf_path).exists():
            self._graph = GraphLoader.load_from_csv(csv_graf_path)
        else:
            self._graph = GraphLoader.build_default_campus_graph()

        self._pos_utama = self._graph.resolve_vertex_name(self._pos_utama)
        self._hash_table = HashTable(
            capacity=KAPASITAS_AWAL,
            load_factor_threshold=AMBANG_LOAD_FACTOR,
            resize_factor=FAKTOR_RESIZE,
            auto_resize=True,
        )
        self._delivery_queue = Queue()
        self._history_stack = Stack()
        self._resi_gen.reset()
        self._total_paket_dibuat = 0
        self._mapped_destination_count = 0
        self._last_skipped_stale = []
        self._bootstrapped_resis = []

        loaded_count = 0
        enqueued_count = 0

        with paket_path.open(mode="r", encoding="utf-8", newline="") as file_csv:
            reader = csv.DictReader(file_csv)
            for row in reader:
                gedung_awal = str(row["gedung_tujuan"]).strip()
                gedung_mapped = map_gedung_placeholder(gedung_awal)
                if gedung_mapped != gedung_awal:
                    self._mapped_destination_count += 1
                gedung_resmi = self._graph.resolve_vertex_name(gedung_mapped)

                paket = Paket(
                    nomor_resi=str(row["nomor_resi"]),
                    nama_barang=str(row["nama_barang"]),
                    pengirim=str(row["pengirim"]),
                    penerima=str(row["penerima"]),
                    gedung_tujuan=gedung_resmi,
                    berat=float(row["berat"]),
                    status=str(row["status"]),
                )
                if self._hash_table.insert(paket):
                    loaded_count += 1
                    self._total_paket_dibuat += 1
                    self._bootstrapped_resis.append(paket.nomor_resi)
                    if enqueued_count < max(0, batch_antrean):
                        self._delivery_queue.enqueue(paket.nomor_resi)
                        enqueued_count += 1

        return {
            "loaded_count": loaded_count,
            "mapped_count": self._mapped_destination_count,
            "enqueued_count": enqueued_count,
            "capacity": self._hash_table.capacity,
            "load_factor": self._hash_table.get_load_factor(),
            "collision_count": self._hash_table.collision_count,
            "resize_count": self._hash_table.resize_count,
            "graph_vertices": self._graph.num_vertices,
            "graph_edges": self._graph.num_edges,
        }

    # Fungsi: Menambah paket baru ke sistem dan antrean.
    def tambah_paket(
        self,
        kode_barang: str,
        nama_barang: str,
        pengirim: str,
        penerima: str,
        gedung_tujuan: str,
        berat: float,
    ) -> Paket:
        if not isinstance(kode_barang, str) or not kode_barang.strip():
            raise ValueError("Kode barang tidak boleh kosong.")
        if not isinstance(nama_barang, str) or not nama_barang.strip():
            raise ValueError("Nama barang tidak boleh kosong.")
        if not isinstance(pengirim, str) or not pengirim.strip():
            raise ValueError("Nama pengirim tidak boleh kosong.")
        if not isinstance(penerima, str) or not penerima.strip():
            raise ValueError("Nama penerima tidak boleh kosong.")

        gedung_resmi = self._graph.resolve_vertex_name(gedung_tujuan)
        nomor_resi = self._generate_unique_resi(kode_barang)

        paket = Paket(
            nomor_resi=nomor_resi,
            nama_barang=nama_barang.strip(),
            pengirim=pengirim.strip(),
            penerima=penerima.strip(),
            gedung_tujuan=gedung_resmi,
            berat=berat,
            status="Diproses",
        )
        if not self._hash_table.insert(paket):
            raise ValueError(f"Gagal menambahkan: resi duplikat '{paket.nomor_resi}'.")

        self._delivery_queue.enqueue(paket.nomor_resi)
        self._total_paket_dibuat += 1
        return paket

    # Fungsi: Melacak paket dan menghitung rutenya.
    def lacak_dan_rute(self, nomor_resi: str) -> dict[str, object]:
        paket = self._hash_table.search(nomor_resi)
        normal = nomor_resi.strip().upper()
        bucket_idx = self._hash_table.get_bucket_index(normal)
        chain = self._hash_table.get_bucket_chain(bucket_idx)

        if paket is None:
            return {
                "found": False,
                "nomor_resi": normal,
                "bucket_index": bucket_idx,
                "chain_position": -1,
                "chain_length": len(chain),
                "bucket_chain": chain,
                "paket": None,
                "rute": None,
            }

        posisi = chain.index(paket.nomor_resi) + 1
        rute = self._graph.bfs_shortest_hops(self._pos_utama, paket.gedung_tujuan)
        return {
            "found": True,
            "nomor_resi": paket.nomor_resi,
            "bucket_index": bucket_idx,
            "chain_position": posisi,
            "chain_length": len(chain),
            "bucket_chain": chain,
            "paket": paket,
            "rute": rute,
        }

    # Fungsi: Memproses paket berikutnya dalam antrean.
    def proses_antrean_berikutnya(self) -> Optional[dict[str, object]]:
        skipped_stale: List[str] = []

        while not self._delivery_queue.is_empty():
            resi = str(self._delivery_queue.dequeue())
            paket = self._hash_table.search(resi)
            if paket is None:
                skipped_stale.append(resi)
                continue

            if paket.status == "Diproses":
                paket.update_status("Dalam Pengiriman")

            bucket_idx = self._hash_table.get_bucket_index(paket.nomor_resi)
            chain = self._hash_table.get_bucket_chain(bucket_idx)
            rute = self._graph.bfs_shortest_hops(self._pos_utama, paket.gedung_tujuan)
            self._last_skipped_stale = skipped_stale
            return {
                "nomor_resi": paket.nomor_resi,
                "paket": paket,
                "rute": rute,
                "bucket_index": bucket_idx,
                "chain_length": len(chain),
                "skipped_stale": list(skipped_stale),
            }

        self._last_skipped_stale = skipped_stale
        return None

    # Fungsi: Menandai paket selesai dikirim.
    def selesaikan_paket(self, nomor_resi: str) -> LogEntry:
        return self._tutup_paket(nomor_resi, "Selesai")

    # Fungsi: Membatalkan paket.
    def batalkan_paket(self, nomor_resi: str) -> LogEntry:
        return self._tutup_paket(nomor_resi, "Dibatalkan")

    # Fungsi: Menghapus paket secara langsung dari HashTable tanpa arsip Stack.
    def hapus_paket(self, nomor_resi: str) -> Paket:
        if not nomor_resi or not nomor_resi.strip():
            raise ValueError("Nomor resi tidak boleh kosong.")

        resi_normal = nomor_resi.strip().upper()
        paket = self._hash_table.search(resi_normal)
        if paket is None:
            raise ValueError(
                f"Paket dengan resi '{resi_normal}' tidak ditemukan atau sudah dihapus."
            )

        self._hash_table.delete(paket.nomor_resi)
        return paket

    # Fungsi: Mengambil riwayat terbaru.
    def lihat_riwayat_terbaru(self, limit: int = 10) -> List[LogEntry]:
        if limit <= 0 or self._history_stack.is_empty():
            return []

        temp_stack = Stack()
        hasil: List[LogEntry] = []

        while not self._history_stack.is_empty() and len(hasil) < limit:
            entry = self._history_stack.pop()
            hasil.append(entry)
            temp_stack.push(entry)

        # Kembalikan seluruh elemen ke Stack utama dengan urutan semula.
        while not temp_stack.is_empty():
            self._history_stack.push(temp_stack.pop())

        return hasil

    # Fungsi: Melihat isi antrean tanpa menghapus.
    def peek_antrean(self, limit: int = 10) -> List[str]:
        if limit <= 0 or self._delivery_queue.is_empty():
            return []

        temp_queue = Queue()
        hasil: List[str] = []

        while not self._delivery_queue.is_empty():
            item = str(self._delivery_queue.dequeue())
            if len(hasil) < limit:
                hasil.append(item)
            temp_queue.enqueue(item)

        while not temp_queue.is_empty():
            self._delivery_queue.enqueue(temp_queue.dequeue())

        return hasil

    # Fungsi: Mengambil semua paket aktif.
    def _iter_semua_paket_aktif(self) -> List[Paket]:
        semua: List[Paket] = []
        for idx in range(self._hash_table.capacity):
            for key in self._hash_table.get_bucket_chain(idx):
                paket = self._hash_table.search(key)
                if paket is not None:
                    semua.append(paket)
        semua.sort(key=lambda p: p.nomor_resi)
        return semua

    # Fungsi: Mengambil daftar paket aktif dengan paginasi.
    def daftar_paket_aktif(self, offset: int = 0, limit: int = 15) -> dict[str, object]:
        semua = self._iter_semua_paket_aktif()
        total = len(semua)
        safe_limit = max(1, int(limit))
        safe_offset = max(0, int(offset))
        if total == 0:
            safe_offset = 0
        elif safe_offset >= total:
            safe_offset = ((total - 1) // safe_limit) * safe_limit
        items = semua[safe_offset : safe_offset + safe_limit]
        return {
            "items": items,
            "total": total,
            "offset": safe_offset,
            "limit": safe_limit,
        }

    # Fungsi: Mencari paket aktif berdasarkan kata kunci.
    def cari_paket_aktif(self, kata_kunci: str, field: str = "semua") -> List[Paket]:
        if not isinstance(kata_kunci, str) or not kata_kunci.strip():
            raise ValueError("Kata kunci pencarian tidak boleh kosong.")

        field_norm = field.strip().casefold()
        field_valid = {"semua", "barang", "penerima", "pengirim", "gedung", "status", "resi"}
        if field_norm not in field_valid:
            raise ValueError(
                f"Filter pencarian tidak valid: '{field}'. "
                f"Pilih salah satu dari {sorted(field_valid)}."
            )

        query = kata_kunci.strip().casefold()
        hasil: List[Paket] = []

        for paket in self._iter_semua_paket_aktif():
            if field_norm == "semua":
                cocok = (
                    query in paket.nomor_resi.casefold()
                    or query in paket.nama_barang.casefold()
                    or query in paket.penerima.casefold()
                    or query in paket.pengirim.casefold()
                    or query in paket.gedung_tujuan.casefold()
                    or query in paket.status.casefold()
                )
            elif field_norm == "barang":
                cocok = query in paket.nama_barang.casefold()
            elif field_norm == "penerima":
                cocok = query in paket.penerima.casefold()
            elif field_norm == "pengirim":
                cocok = query in paket.pengirim.casefold()
            elif field_norm == "gedung":
                cocok = query in paket.gedung_tujuan.casefold()
            elif field_norm == "status":
                cocok = query in paket.status.casefold()
            else:
                cocok = query in paket.nomor_resi.casefold()

            if cocok:
                hasil.append(paket)

        return hasil

    # Fungsi: Mengambil daftar antrean aktif.
    def daftar_antrean_aktif(self, limit: int = 20) -> List[dict[str, object]]:
        resis = self.peek_antrean(limit=limit)
        hasil: List[dict[str, object]] = []
        for posisi, resi in enumerate(resis, start=1):
            paket = self._hash_table.search(resi)
            hasil.append(
                {
                    "posisi": posisi,
                    "nomor_resi": resi,
                    "aktif": paket is not None,
                    "paket": paket,
                }
            )
        return hasil

    # Fungsi: Menjalankan DFS dari titik awal.
    def inspeksi_dfs(self, start: str = POS_UTAMA) -> dict[str, object]:
        return self._graph.dfs_reachability(start)

    # Fungsi: Mengambil katalog barang.
    def get_katalog_barang(self) -> List[tuple[str, str]]:
        return list(KATALOG_BARANG.items())

    # Fungsi: Mengambil statistik sistem.
    def get_statistik_sistem(self) -> dict[str, object]:
        stats = self._hash_table.get_stats()
        stats["queue_size"] = self._delivery_queue.size
        stats["history_size"] = self._history_stack.size
        stats["graph_vertices"] = self._graph.num_vertices
        stats["graph_edges"] = self._graph.num_edges
        stats["total_paket_dibuat"] = self._total_paket_dibuat
        stats["mapped_destination_count"] = self._mapped_destination_count
        stats["resize_history"] = self._hash_table.resize_history
        return stats

    # Fungsi: Memilih skenario untuk demo.
    def pilih_skenario_demo(self) -> List[dict[str, object]]:
        skenario: List[dict[str, object]] = []
        terpilih: List[str] = []

        resi_pendek: Optional[str] = None
        resi_panjang: Optional[str] = None

        for resi in self._bootstrapped_resis:
            paket = self._hash_table.search(resi)
            if paket is None:
                continue
            rute = self._graph.bfs_shortest_hops(self._pos_utama, paket.gedung_tujuan)
            if not rute["found"]:
                continue
            hops = int(rute["hops"])

            if resi_pendek is None and 1 <= hops <= 2:
                resi_pendek = paket.nomor_resi
            elif (
                resi_panjang is None
                and paket.gedung_tujuan == "GB FST"
                and paket.nomor_resi != resi_pendek
            ):
                resi_panjang = paket.nomor_resi

            if resi_pendek is not None and resi_panjang is not None:
                break

        if resi_pendek is not None:
            skenario.append(
                {
                    "label": "Skenario 1 — Rute Pendek (1–2 transit)",
                    "nomor_resi": resi_pendek,
                    "aksi": "Selesai",
                }
            )
            terpilih.append(resi_pendek)

        if resi_panjang is not None:
            skenario.append(
                {
                    "label": "Skenario 2 — Rute Panjang (menuju GB FST)",
                    "nomor_resi": resi_panjang,
                    "aksi": "Selesai",
                }
            )
            terpilih.append(resi_panjang)

        collision_buckets = self._hash_table.get_collision_buckets(limit=20)
        for _idx, _panjang, keys in collision_buckets:
            kandidat = None
            for key in keys:
                if key not in terpilih:
                    kandidat = key
                    break
            if kandidat is not None:
                skenario.append(
                    {
                        "label": "Skenario 3 — Kasus Collision Bucket (Separate Chaining)",
                        "nomor_resi": kandidat,
                        "aksi": "Dibatalkan",
                    }
                )
                terpilih.append(kandidat)
                break

        return skenario
