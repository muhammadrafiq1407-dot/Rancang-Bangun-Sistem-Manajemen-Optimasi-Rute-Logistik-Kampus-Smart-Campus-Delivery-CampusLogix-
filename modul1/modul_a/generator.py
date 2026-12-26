"""Pembangkit dataset dummy CSV 1.500 paket yang reprodusibel untuk Modul A."""

import csv
import random
from pathlib import Path
from typing import Dict, List, Tuple

from modul_a.paket import KATALOG_BARANG, STATUS_VALID, Paket, ResiGenerator

DAFTAR_GEDUNG: List[str] = [f"Gedung {chr(ord('A') + i)}" for i in range(12)]

DAFTAR_PENGIRIM: List[str] = [
    "Gudang Pusat",
    "Unit Sarpras",
    "Laboratorium Komputer",
    "Biro Umum",
    "UPT Jaringan",
    "Fakultas Teknik",
]

DAFTAR_PENERIMA: List[str] = [
    "Ahmad Fauzi",
    "Siti Aminah",
    "Budi Santoso",
    "Dewi Lestari",
    "Rizky Pratama",
    "Nadia Putri",
    "Hendra Wijaya",
    "Laila Rahma",
]

RENTANG_BERAT: Dict[str, Tuple[float, float]] = {
    "Kabel HDMI": (0.2, 0.8),
    "Infokus": (2.5, 5.0),
    "Router": (0.5, 1.5),
    "Switch": (1.0, 2.8),
    "Modul Arduino": (0.1, 0.5),
    "Kabel LAN": (0.5, 2.5),
    "CCTV": (1.5, 5.0),
    "Bola Voli": (0.3, 0.6),
    "Al-Qur'an": (0.4, 1.2),
    "Flashdisk": (0.1, 0.2),
}

HEADER_CSV: List[str] = [
    "nomor_resi",
    "nama_barang",
    "pengirim",
    "penerima",
    "gedung_tujuan",
    "berat",
    "status",
]


class PaketGenerator:
    """Kelas khusus untuk membangkitkan dataset dummy paket dan menyimpannya ke CSV."""

    def __init__(self, seed: int = 42) -> None:
        """Menginisialisasi generator dengan seed tetap agar hasil reprodusibel.

        Args:
            seed: Seed acak (default 42).
        """
        self._seed: int = seed
        self._resi_gen: ResiGenerator = ResiGenerator()

    def generate_dataset(self, jumlah: int = 1500) -> List[Paket]:
        """Membangkitkan sejumlah objek Paket dummy secara deterministik.

        Args:
            jumlah: Banyaknya baris paket yang dibuat (default 1500).

        Returns:
            Daftar objek Paket sebanyak jumlah yang diminta.
        """
        random.seed(self._seed)
        self._resi_gen.reset()

        daftar_barang = list(KATALOG_BARANG.items())
        dataset: List[Paket] = []

        for _ in range(jumlah):
            nama_barang, kode_barang = random.choice(daftar_barang)
            nomor_resi = self._resi_gen.generate(kode_barang)
            pengirim = random.choice(DAFTAR_PENGIRIM)
            penerima = random.choice(DAFTAR_PENERIMA)
            gedung_tujuan = random.choice(DAFTAR_GEDUNG)
            berat_min, berat_max = RENTANG_BERAT[nama_barang]
            berat = round(random.uniform(berat_min, berat_max), 2)
            status = random.choice(STATUS_VALID)

            dataset.append(
                Paket(
                    nomor_resi=nomor_resi,
                    nama_barang=nama_barang,
                    pengirim=pengirim,
                    penerima=penerima,
                    gedung_tujuan=gedung_tujuan,
                    berat=berat,
                    status=status,
                )
            )

        return dataset

    def simpan_ke_csv(self, path: str, data: List[Paket]) -> None:
        """Menyimpan daftar objek Paket ke dalam file CSV ber-encoding UTF-8.

        Args:
            path: Lokasi file CSV tujuan.
            data: Daftar objek Paket yang akan ditulis.
        """
        file_path = Path(path)
        file_path.parent.mkdir(parents=True, exist_ok=True)

        with file_path.open(mode="w", encoding="utf-8", newline="") as file_csv:
            writer = csv.DictWriter(file_csv, fieldnames=HEADER_CSV)
            writer.writeheader()
            for paket in data:
                writer.writerow(paket.to_dict())
