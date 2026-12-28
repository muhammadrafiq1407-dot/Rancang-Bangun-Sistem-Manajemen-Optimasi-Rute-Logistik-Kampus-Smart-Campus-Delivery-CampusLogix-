
from __future__ import annotations

from datetime import datetime
from typing import List, Tuple

# Pemetaan deterministik placeholder Modul 1 (Gedung A..P) ke 16 vertex resmi Modul 2.
# Disimpan sebagai list tuple (tanpa dict) agar tetap selaras dengan prinsip from scratch.
# Root graf (Pos Utama) tetap "Gerbang" (POS_UTAMA di modul_b.graph_loader).
PEMETAAN_GEDUNG_PLACEHOLDER: List[Tuple[str, str]] = [
    ("Gedung A", "Rektor"),
    ("Gedung B", "Perpus"),
    ("Gedung C", "G. Dekom"),
    ("Gedung D", "G. Fekonsos"),
    ("Gedung E", "G. FEIS"),
    ("Gedung F", "G. Psikolog"),
    ("Gedung G", "Lap. Voly"),
    ("Gedung H", "R. Hantu"),
    ("Gedung I", "G. Fashum"),
    ("Gedung J", "GB FST"),
    ("Gedung K", "Mesjid"),
    ("Gedung L", "Lab"),
    ("Gedung M", "IC"),
    ("Gedung N", "G. Tarbiyah"),
    ("Gedung O", "Kedai Gopal"),
    ("Gedung P", "Gerbang"),
]

STATUS_AKHIR_VALID: Tuple[str, ...] = ("Selesai", "Dibatalkan")


# Fungsi: Memetakan nama gedung dataset ke simpul graf.
def map_gedung_placeholder(nama_gedung: str) -> str:
    bersih = " ".join(nama_gedung.split())
    target_cf = bersih.casefold()
    for placeholder, vertex_resmi in PEMETAAN_GEDUNG_PLACEHOLDER:
        if placeholder.casefold() == target_cf:
            return vertex_resmi
    return bersih


# Fungsi: Model catatan riwayat pengiriman.
class LogEntry:

    # Fungsi: Menginisialisasi objek dengan parameter awal.
    def __init__(
        self,
        nomor_resi: str,
        nama_barang: str,
        gedung_tujuan: str,
        status_akhir: str,
        rute_singkat: str,
        total_jarak: int = 0,
        hops: int = 0,
        waktu_aksi: str | None = None,
    ) -> None:
        if not isinstance(nomor_resi, str) or not nomor_resi.strip():
            raise ValueError("Nomor resi pada LogEntry tidak boleh kosong.")
        if status_akhir not in STATUS_AKHIR_VALID:
            raise ValueError(
                f"Status akhir log tidak valid: {status_akhir}. "
                f"Harus salah satu dari {STATUS_AKHIR_VALID}."
            )

        self._nomor_resi: str = nomor_resi.strip().upper()
        self._nama_barang: str = nama_barang
        self._gedung_tujuan: str = gedung_tujuan
        self._status_akhir: str = status_akhir
        self._rute_singkat: str = rute_singkat
        self._total_jarak: int = int(total_jarak)
        self._hops: int = int(hops)
        self._waktu_aksi: str = (
            waktu_aksi
            if waktu_aksi is not None
            else datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        )

    # Fungsi: Properti nomor resi.
    @property
    def nomor_resi(self) -> str:
        return self._nomor_resi

    # Fungsi: Properti nama barang.
    @property
    def nama_barang(self) -> str:
        return self._nama_barang

    # Fungsi: Properti gedung tujuan.
    @property
    def gedung_tujuan(self) -> str:
        return self._gedung_tujuan

    # Fungsi: Properti status akhir.
    @property
    def status_akhir(self) -> str:
        return self._status_akhir

    # Fungsi: Properti ringkasan rute.
    @property
    def rute_singkat(self) -> str:
        return self._rute_singkat

    # Fungsi: Properti total jarak rute.
    @property
    def total_jarak(self) -> int:
        return self._total_jarak

    # Fungsi: Properti jumlah hop rute.
    @property
    def hops(self) -> int:
        return self._hops

    # Fungsi: Properti waktu aksi dicatat.
    @property
    def waktu_aksi(self) -> str:
        return self._waktu_aksi

    # Fungsi: Mengubah catatan menjadi dictionary ringkasan.
    def to_summary_dict(self) -> dict[str, object]:
        return {
            "nomor_resi": self._nomor_resi,
            "nama_barang": self._nama_barang,
            "gedung_tujuan": self._gedung_tujuan,
            "status_akhir": self._status_akhir,
            "waktu_aksi": self._waktu_aksi,
            "rute_singkat": self._rute_singkat,
            "hops": self._hops,
            "total_jarak": self._total_jarak,
        }

    # Fungsi: Representasi teks objek untuk debugging.
    def __repr__(self) -> str:
        return (
            f"LogEntry(nomor_resi={self._nomor_resi!r}, "
            f"status_akhir={self._status_akhir!r}, "
            f"gedung_tujuan={self._gedung_tujuan!r}, "
            f"waktu_aksi={self._waktu_aksi!r})"
        )
