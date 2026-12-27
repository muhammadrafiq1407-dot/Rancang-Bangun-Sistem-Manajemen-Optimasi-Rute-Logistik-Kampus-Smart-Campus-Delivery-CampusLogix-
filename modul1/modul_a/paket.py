"""Entitas data Paket dan generator Nomor Resi dinamis untuk Modul A."""

from datetime import datetime
from typing import Dict, Iterable, Optional

KATALOG_BARANG: Dict[str, str] = {
    "Kabel HDMI": "HDM",
    "Infokus": "INF",
    "Router": "RTR",
    "Switch": "SWT",
    "Modul Arduino": "ARD",
    "Kabel LAN": "LAN",
    "CCTV": "CTV",
    "Bola Voli": "VLI",
    "Al-Qur'an": "QRN",
    "Flashdisk": "FLS",
}

STATUS_VALID: tuple[str, ...] = (
    "Diproses",
    "Dalam Pengiriman",
    "Selesai",
    "Dibatalkan",
)


def _validasi_dan_normalisasi_resi(nomor_resi: str) -> str:
    """Memvalidasi format nomor resi lalu menormalisasi ke huruf besar.

    Args:
        nomor_resi: String nomor resi yang akan divalidasi.

    Returns:
        Nomor resi yang telah di-strip dan diubah menjadi huruf besar.

    Raises:
        ValueError: Jika nomor resi kosong, bukan str, atau formatnya salah.
    """
    if not isinstance(nomor_resi, str) or not nomor_resi.strip():
        raise ValueError("Nomor resi tidak boleh kosong.")

    normal = nomor_resi.strip().upper()
    bagian = normal.split("-")
    if not normal.startswith("ARP-") or len(bagian) < 3:
        raise ValueError("Format nomor resi tidak valid.")

    return normal


class ResiGenerator:
    """Generator nomor resi dinamis berbasis tahun sistem dan counter FIFO."""

    def __init__(self) -> None:
        """Menginisialisasi counter urutan pesanan dan tahun berjalan sistem."""
        self._counter: int = 0
        self._tahun: int = datetime.now().year

    def generate(self, kode_barang: str) -> str:
        """Membuat nomor resi baru dengan pola ARP-<KODE>-<TAHUN><URUTAN>.

        Args:
            kode_barang: Kode barang 3 huruf dari katalog.

        Returns:
            Nomor resi unik terformat.

        Raises:
            ValueError: Jika kode barang kosong atau bukan string.
        """
        if not isinstance(kode_barang, str) or not kode_barang.strip():
            raise ValueError("Kode barang tidak boleh kosong.")

        self._counter += 1
        kode = kode_barang.strip().upper()
        return f"ARP-{kode}-{self._tahun}{self._counter:04d}"

    def reset(self) -> None:
        """Mengatur ulang counter ke 0 dan menyegarkan tahun dari jam sistem."""
        self._counter = 0
        self._tahun = datetime.now().year

    def sync_from_resi(self, daftar_resi: Iterable[str]) -> None:
        """Menyelaraskan counter dengan nomor urut resi tertinggi pada tahun aktif.

        Args:
            daftar_resi: Kumpulan nomor resi yang sudah ada di Hash Table.
        """
        prefix_tahun = str(self._tahun)
        max_urutan = self._counter

        for resi in daftar_resi:
            try:
                normal = _validasi_dan_normalisasi_resi(resi)
            except ValueError:
                continue
            bagian_terakhir = normal.split("-")[-1]
            if bagian_terakhir.startswith(prefix_tahun):
                sisa = bagian_terakhir[len(prefix_tahun):]
                if sisa.isdigit():
                    urutan = int(sisa)
                    if urutan > max_urutan:
                        max_urutan = urutan

        self._counter = max_urutan


class Paket:
    """Merepresentasikan satu data paket inventaris kampus."""

    def __init__(
        self,
        nomor_resi: str,
        nama_barang: str,
        pengirim: str,
        penerima: str,
        gedung_tujuan: str,
        berat: Optional[float] = None,
        status: str = "Diproses",
    ) -> None:
        """Membuat objek Paket sekaligus memvalidasi atribut utamanya.

        Args:
            nomor_resi: Identitas unik paket.
            nama_barang: Nama barang dari katalog kampus.
            pengirim: Nama pengirim atau unit asal.
            penerima: Nama penerima paket.
            gedung_tujuan: Gedung tujuan di area kampus.
            berat: Berat paket dalam kg (> 0), opsional.
            status: Status awal paket yang valid.

        Raises:
            ValueError: Jika nomor resi, berat, atau status tidak valid.
        """
        self.nomor_resi: str = _validasi_dan_normalisasi_resi(nomor_resi)
        self.nama_barang: str = nama_barang
        self.pengirim: str = pengirim
        self.penerima: str = penerima
        self.gedung_tujuan: str = gedung_tujuan
        self.berat: Optional[float] = berat
        self.status: str = status

    @property
    def nomor_resi(self) -> str:
        """Nomor resi paket yang sudah dinormalisasi."""
        return self._nomor_resi

    @nomor_resi.setter
    def nomor_resi(self, value: str) -> None:
        self._nomor_resi = _validasi_dan_normalisasi_resi(value)

    @property
    def berat(self) -> Optional[float]:
        """Berat paket dalam satuan kilogram (opsional)."""
        return self._berat

    @berat.setter
    def berat(self, value: Optional[float]) -> None:
        if value is None or value == "":
            self._berat = None
            return
        berat_float = float(value)
        if berat_float <= 0:
            raise ValueError("Berat paket harus lebih dari 0 kg.")
        self._berat = berat_float

    @property
    def status(self) -> str:
        """Status pengiriman paket saat ini."""
        return self._status

    @status.setter
    def status(self, value: str) -> None:
        if value not in STATUS_VALID:
            raise ValueError(f"Status tidak valid: {value}")
        self._status = value

    def update_status(self, status_baru: str) -> None:
        """Memperbarui status paket setelah validasi.

        Args:
            status_baru: Status baru yang termasuk dalam STATUS_VALID.

        Raises:
            ValueError: Jika status_baru tidak valid.
        """
        self.status = status_baru

    def to_dict(self) -> Dict[str, object]:
        """Mengonversi objek Paket menjadi dictionary untuk serialisasi CSV.

        Returns:
            Dictionary berisi seluruh atribut paket.
        """
        return {
            "nomor_resi": self.nomor_resi,
            "nama_barang": self.nama_barang,
            "pengirim": self.pengirim,
            "penerima": self.penerima,
            "gedung_tujuan": self.gedung_tujuan,
            "berat": self.berat,
            "status": self.status,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, object]) -> "Paket":
        """Membuat objek Paket dari dictionary (misal satu baris CSV).

        Args:
            data: Dictionary dengan kunci sesuai header kolom CSV.

        Returns:
            Objek Paket baru yang sudah tervalidasi.
        """
        berat_raw = data.get("berat")
        berat_val = (
            None if berat_raw is None or str(berat_raw).strip() == "" else float(berat_raw)
        )
        return cls(
            nomor_resi=str(data["nomor_resi"]),
            nama_barang=str(data["nama_barang"]),
            pengirim=str(data["pengirim"]),
            penerima=str(data["penerima"]),
            gedung_tujuan=str(data["gedung_tujuan"]),
            berat=berat_val,
            status=str(data["status"]),
        )

    def __repr__(self) -> str:
        return (
            f"Paket(nomor_resi={self.nomor_resi!r}, "
            f"nama_barang={self.nama_barang!r}, "
            f"gedung_tujuan={self.gedung_tujuan!r}, "
            f"berat={self.berat}, status={self.status!r})"
        )
