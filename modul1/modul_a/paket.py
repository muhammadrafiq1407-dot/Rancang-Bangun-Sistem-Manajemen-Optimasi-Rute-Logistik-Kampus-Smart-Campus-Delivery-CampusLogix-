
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


# Fungsi: Memvalidasi format resi dan menormalkannya.
def _validasi_dan_normalisasi_resi(nomor_resi: str) -> str:
    if not isinstance(nomor_resi, str) or not nomor_resi.strip():
        raise ValueError("Nomor resi tidak boleh kosong.")

    normal = nomor_resi.strip().upper()
    bagian = normal.split("-")
    if not normal.startswith("ARP-") or len(bagian) < 3:
        raise ValueError("Format nomor resi tidak valid.")

    return normal


# Fungsi: Kelas pembuat nomor resi unik.
class ResiGenerator:

    # Fungsi: Menginisialisasi objek dengan parameter awal.
    def __init__(self) -> None:
        self._counter: int = 0
        self._tahun: int = datetime.now().year

    # Fungsi: Membuat nomor resi baru dari kode barang.
    def generate(self, kode_barang: str) -> str:
        if not isinstance(kode_barang, str) or not kode_barang.strip():
            raise ValueError("Kode barang tidak boleh kosong.")

        self._counter += 1
        kode = kode_barang.strip().upper()
        return f"ARP-{kode}-{self._tahun}{self._counter:04d}"

    # Fungsi: Mengatur ulang penghitung resi.
    def reset(self) -> None:
        self._counter = 0
        self._tahun = datetime.now().year

    # Fungsi: Menyinkronkan penghitung dengan daftar resi yang ada.
    def sync_from_resi(self, daftar_resi: Iterable[str]) -> None:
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


# Fungsi: Model data paket.
class Paket:

    # Fungsi: Menginisialisasi objek dengan parameter awal.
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
        self.nomor_resi: str = _validasi_dan_normalisasi_resi(nomor_resi)
        self.nama_barang: str = nama_barang
        self.pengirim: str = pengirim
        self.penerima: str = penerima
        self.gedung_tujuan: str = gedung_tujuan
        self.berat: Optional[float] = berat
        self.status: str = status

    # Fungsi: Getter/setter nomor resi (dengan validasi).
    @property
    def nomor_resi(self) -> str:
        return self._nomor_resi

    # Fungsi: Getter/setter nomor resi (dengan validasi).
    @nomor_resi.setter
    def nomor_resi(self, value: str) -> None:
        self._nomor_resi = _validasi_dan_normalisasi_resi(value)

    # Fungsi: Getter/setter berat (dengan validasi).
    @property
    def berat(self) -> Optional[float]:
        return self._berat

    # Fungsi: Getter/setter berat (dengan validasi).
    @berat.setter
    def berat(self, value: Optional[float]) -> None:
        if value is None or value == "":
            self._berat = None
            return
        berat_float = float(value)
        if berat_float <= 0:
            raise ValueError("Berat paket harus lebih dari 0 kg.")
        self._berat = berat_float

    # Fungsi: Getter/setter status (dengan validasi).
    @property
    def status(self) -> str:
        return self._status

    # Fungsi: Getter/setter status (dengan validasi).
    @status.setter
    def status(self, value: str) -> None:
        if value not in STATUS_VALID:
            raise ValueError(f"Status tidak valid: {value}")
        self._status = value

    # Fungsi: Mengubah status paket.
    def update_status(self, status_baru: str) -> None:
        self.status = status_baru

    # Fungsi: Mengubah paket menjadi dictionary.
    def to_dict(self) -> Dict[str, object]:
        return {
            "nomor_resi": self.nomor_resi,
            "nama_barang": self.nama_barang,
            "pengirim": self.pengirim,
            "penerima": self.penerima,
            "gedung_tujuan": self.gedung_tujuan,
            "berat": self.berat,
            "status": self.status,
        }

    # Fungsi: Membuat objek Paket dari dictionary.
    @classmethod
    def from_dict(cls, data: Dict[str, object]) -> "Paket":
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

    # Fungsi: Representasi teks objek untuk debugging.
    def __repr__(self) -> str:
        return (
            f"Paket(nomor_resi={self.nomor_resi!r}, "
            f"nama_barang={self.nama_barang!r}, "
            f"gedung_tujuan={self.gedung_tujuan!r}, "
            f"berat={self.berat}, status={self.status!r})"
        )
