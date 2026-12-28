
import time
from typing import Dict, List

from modul_a.hash_table import (
    AMBANG_LOAD_FACTOR,
    FAKTOR_RESIZE,
    KAPASITAS_AWAL,
    HashTable,
)
from modul_a.paket import Paket


# Fungsi: Kelas untuk membandingkan performa hash table.
class BenchmarkRunner:

    # Fungsi: Menyimpan data yang akan diuji.
    def __init__(self, data: List[Paket]) -> None:
        self._data: List[Paket] = data

    # Fungsi: Mengukur rata-rata waktu pencarian pada tabel.
    def ukur_waktu_search(self, tabel: HashTable, iterasi: int = 10) -> float:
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

    # Fungsi: Menjalankan semua skenario benchmark dan mengembalikan hasilnya.
    def jalankan_semua(self) -> Dict[str, Dict[str, object]]:
        # Skenario A: Statis (kapasitas tetap 250 tanpa resize).
        tabel_statis = HashTable(
            capacity=KAPASITAS_AWAL,
            load_factor_threshold=AMBANG_LOAD_FACTOR,
            resize_factor=FAKTOR_RESIZE,
            auto_resize=False,
        )
        for paket in self._data:
            tabel_statis.insert(paket)

        stats_statis = tabel_statis.get_stats()
        stats_statis["kapasitas_awal"] = KAPASITAS_AWAL
        stats_statis["avg_search_us"] = self.ukur_waktu_search(tabel_statis, iterasi=10)

        # Skenario B: Dinamis (kapasitas awal 250, ambang 0.80, doubling 2x).
        tabel_dinamis = HashTable(
            capacity=KAPASITAS_AWAL,
            load_factor_threshold=AMBANG_LOAD_FACTOR,
            resize_factor=FAKTOR_RESIZE,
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
