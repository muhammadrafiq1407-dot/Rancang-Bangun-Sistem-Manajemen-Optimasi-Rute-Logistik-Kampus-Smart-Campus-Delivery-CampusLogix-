"""Model data riwayat log dan adapter pemetaan gedung untuk Modul C."""

from __future__ import annotations

from datetime import datetime
from typing import List, Tuple

# Pemetaan deterministik placeholder Modul 1 (Gedung A..L) ke vertex resmi Modul 2.
# Disimpan sebagai list tuple (tanpa dict) agar tetap selaras dengan prinsip from scratch.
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
]

STATUS_AKHIR_VALID: Tuple[str, ...] = ("Selesai", "Dibatalkan")


def map_gedung_placeholder(nama_gedung: str) -> str:
    """Memetakan nama placeholder 'Gedung A..L' Modul 1 ke vertex resmi Modul 2.

    Jika nama gedung sudah merupakan nama vertex resmi (bukan placeholder),
    nilai asli (setelah dirapikan) dikembalikan apa adanya.

    Args:
        nama_gedung: Nama gedung dari dataset CSV Modul 1 atau input.

    Returns:
        Nama gedung hasil pemetaan ke vertex resmi Modul 2.
    """
    bersih = " ".join(nama_gedung.split())
    target_cf = bersih.casefold()
    for placeholder, vertex_resmi in PEMETAAN_GEDUNG_PLACEHOLDER:
        if placeholder.casefold() == target_cf:
            return vertex_resmi
    return bersih


class LogEntry:
    """Ringkasan catatan riwayat paket yang telah selesai atau dibatalkan."""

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
        """Membuat satu entri log riwayat untuk disimpan pada Stack LIFO.

        Args:
            nomor_resi: Nomor resi unik paket.
            nama_barang: Nama barang yang dikirim.
            gedung_tujuan: Gedung tujuan akhir (vertex resmi Modul 2).
            status_akhir: Status akhir paket ('Selesai' atau 'Dibatalkan').
            rute_singkat: Representasi teks rute BFS dari Pos Utama.
            total_jarak: Total jarak rute dalam meter.
            hops: Jumlah transit (edge) pada rute BFS.
            waktu_aksi: Timestamp ISO/lokal saat aksi dilakukan (opsional).

        Raises:
            ValueError: Jika status_akhir tidak valid atau nomor_resi kosong.
        """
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

    @property
    def nomor_resi(self) -> str:
        """Nomor resi paket."""
        return self._nomor_resi

    @property
    def nama_barang(self) -> str:
        """Nama barang paket."""
        return self._nama_barang

    @property
    def gedung_tujuan(self) -> str:
        """Gedung tujuan resmi paket."""
        return self._gedung_tujuan

    @property
    def status_akhir(self) -> str:
        """Status akhir ('Selesai' atau 'Dibatalkan')."""
        return self._status_akhir

    @property
    def rute_singkat(self) -> str:
        """Teks rute BFS dari Gerbang ke tujuan."""
        return self._rute_singkat

    @property
    def total_jarak(self) -> int:
        """Total jarak tempuh rute dalam meter."""
        return self._total_jarak

    @property
    def hops(self) -> int:
        """Jumlah transit (edge) pada rute."""
        return self._hops

    @property
    def waktu_aksi(self) -> str:
        """Waktu pencatatan log aksi."""
        return self._waktu_aksi

    def to_summary_dict(self) -> dict[str, object]:
        """Mengembalikan ringkasan log sebagai dictionary untuk tampilan CLI."""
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

    def __repr__(self) -> str:
        return (
            f"LogEntry(nomor_resi={self._nomor_resi!r}, "
            f"status_akhir={self._status_akhir!r}, "
            f"gedung_tujuan={self._gedung_tujuan!r}, "
            f"waktu_aksi={self._waktu_aksi!r})"
        )
