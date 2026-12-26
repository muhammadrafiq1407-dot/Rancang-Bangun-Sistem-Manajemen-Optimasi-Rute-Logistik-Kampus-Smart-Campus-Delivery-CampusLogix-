"""Modul benchmarking performa Hash Table statis vs dinamis."""

import time
from typing import Dict, List

from modul_a.hash_table import (
    AMBANG_LOAD_FACTOR,
    KAPASITAS_AWAL,
    TAMBAHAN_KAPASITAS,
    HashTable,
)
from modul_a.paket import Paket


class BenchmarkRunner:
    """Mengukur performa penyisipan dan pencarian pada tabel statis vs dinamis."""

    def __init__(self, data: List[Paket]) -> None:
        """Menginisialisasi BenchmarkRunner dengan dataset paket yang sama.

        Args:
            data: Daftar objek Paket yang digunakan pada kedua skenario.
        """
        self._data: List[Paket] = data

    def ukur_waktu_search(self, tabel: HashTable, iterasi: int = 10) -> float:
        """Mengukur rata-rata waktu pencarian per paket dalam mikrodetik.

        Melakukan 1 kali warm-up sebelum pengukuran inti dengan perf_counter_ns().

        Args:
            tabel: Instance HashTable yang sudah terisi data.
            iterasi: Jumlah pengulangan pencarian penuh atas seluruh dataset.

        Returns:
            Rata-rata waktu pencarian per paket dalam satuan mikrodetik (us).
        """
        if not self._data or iterasi <= 0:
            return 0.0

        daftar_resi = [paket.nomor_resi for paket in self._data]

        # Warm-up 1 kali agar hasil pengukuran lebih stabil.
        for resi in daftar_resi:
            tabel.search(resi)

        mulai_ns = time.perf_counter_ns()
        for _ in range(iterasi):
            for resi in daftar_resi:
                tabel.search(resi)
        selesai_ns = time.perf_counter_ns()

        total_pencarian = len(daftar_resi) * iterasi
        rata_rata_ns = (selesai_ns - mulai_ns) / total_pencarian
        return rata_rata_ns / 1000.0

    def jalankan_semua(self) -> Dict[str, Dict[str, object]]:
        """Menjalankan skenario A (statis) dan skenario B (dinamis).

        Returns:
            Dictionary berisi metrik kedua skenario beserta rata-rata waktu search.
        """
        # Skenario A: Statis (kapasitas tetap 250 tanpa resize).
        tabel_statis = HashTable(
            capacity=KAPASITAS_AWAL,
            load_factor_threshold=AMBANG_LOAD_FACTOR,
            resize_step=TAMBAHAN_KAPASITAS,
            auto_resize=False,
        )
        for paket in self._data:
            tabel_statis.insert(paket)

        stats_statis = tabel_statis.get_stats()
        stats_statis["kapasitas_awal"] = KAPASITAS_AWAL
        stats_statis["avg_search_us"] = self.ukur_waktu_search(tabel_statis, iterasi=10)

        # Skenario B: Dinamis (kapasitas awal 250, ambang 0.80, tambah +150).
        tabel_dinamis = HashTable(
            capacity=KAPASITAS_AWAL,
            load_factor_threshold=AMBANG_LOAD_FACTOR,
            resize_step=TAMBAHAN_KAPASITAS,
            auto_resize=True,
        )
        for paket in self._data:
            tabel_dinamis.insert(paket)

        stats_dinamis = tabel_dinamis.get_stats()
        stats_dinamis["kapasitas_awal"] = KAPASITAS_AWAL
        stats_dinamis["avg_search_us"] = self.ukur_waktu_search(tabel_dinamis, iterasi=10)

        return {
            "statis": stats_statis,
            "dinamis": stats_dinamis,
        }
