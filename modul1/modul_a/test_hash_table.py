"""Unit test mandiri untuk memverifikasi edge case HashTable Modul A."""

import unittest

from modul_a.generator import PaketGenerator
from modul_a.hash_table import HashTable
from modul_a.paket import Paket


class TestHashTable(unittest.TestCase):
    """Kumpulan pengujian wajib untuk Modul A."""

    def test_insert_dan_search_1500_data(self) -> None:
        """Semua 1.500 data berhasil disimpan dan ditemukan kembali pasca-rehash."""
        dataset = PaketGenerator(seed=42).generate_dataset(1500)
        tabel = HashTable(capacity=250, auto_resize=True)

        for paket in dataset:
            self.assertTrue(tabel.insert(paket))

        self.assertEqual(tabel.size, 1500)
        self.assertEqual(tabel.resize_count, 3)
        self.assertEqual(tabel.capacity, 2000)

        for paket in dataset:
            hasil = tabel.search(paket.nomor_resi)
            self.assertIsNotNone(hasil)
            self.assertEqual(hasil.nomor_resi, paket.nomor_resi)

    def test_penolakan_duplikat(self) -> None:
        """Memasukkan resi yang sudah ada harus mengembalikan False."""
        tabel = HashTable(capacity=10)
        paket = Paket(
            nomor_resi="ARP-HDM-20260001",
            nama_barang="Kabel HDMI",
            pengirim="Gudang Pusat",
            penerima="Budi Santoso",
            gedung_tujuan="Gedung A",
            berat=0.5,
            status="Diproses",
        )

        self.assertTrue(tabel.insert(paket))
        self.assertFalse(tabel.insert(paket))
        self.assertEqual(tabel.size, 1)

    def test_collision_disengaja_head_tengah_tail(self) -> None:
        """Uji search dan delete pada head, tengah, dan tail dengan capacity=1."""
        tabel = HashTable(capacity=1, auto_resize=False)
        p1 = Paket("ARP-HDM-20260001", "Kabel HDMI", "A", "B", "Gedung A", 0.5, "Diproses")
        p2 = Paket("ARP-INF-20260002", "Infokus", "A", "C", "Gedung B", 3.0, "Diproses")
        p3 = Paket("ARP-RTR-20260003", "Router", "A", "D", "Gedung C", 1.2, "Diproses")

        # Karena insert menambah di head, urutan rantai: p3 (head) -> p2 (tengah) -> p1 (tail).
        self.assertTrue(tabel.insert(p1))
        self.assertTrue(tabel.insert(p2))
        self.assertTrue(tabel.insert(p3))
        self.assertEqual(tabel.size, 3)
        self.assertEqual(tabel.collision_count, 2)

        self.assertIsNotNone(tabel.search(p3.nomor_resi))
        self.assertIsNotNone(tabel.search(p2.nomor_resi))
        self.assertIsNotNone(tabel.search(p1.nomor_resi))

        # Hapus posisi tengah.
        self.assertTrue(tabel.delete(p2.nomor_resi))
        self.assertIsNone(tabel.search(p2.nomor_resi))
        self.assertEqual(tabel.size, 2)

        # Hapus posisi head.
        self.assertTrue(tabel.delete(p3.nomor_resi))
        self.assertIsNone(tabel.search(p3.nomor_resi))
        self.assertEqual(tabel.size, 1)

        # Hapus posisi tail.
        self.assertTrue(tabel.delete(p1.nomor_resi))
        self.assertIsNone(tabel.search(p1.nomor_resi))
        self.assertEqual(tabel.size, 0)

    def test_delete_resi_tidak_ada(self) -> None:
        """Menghapus resi yang tidak ada mengembalikan False tanpa mengubah size."""
        tabel = HashTable(capacity=10)
        paket = Paket("ARP-FLS-20260001", "Flashdisk", "A", "B", "Gedung D", 0.1, "Diproses")
        tabel.insert(paket)

        self.assertFalse(tabel.delete("ARP-FLS-20269999"))
        self.assertEqual(tabel.size, 1)

    def test_search_by_keyword(self) -> None:
        """Pencarian kata kunci bebas bekerja untuk resi parsial, barang, penerima, dan limit."""
        tabel = HashTable(capacity=10)
        p1 = Paket("ARP-HDM-20260001", "Kabel HDMI", "Gudang", "Budi Santoso", "Gedung A", 0.5, "Diproses")
        p2 = Paket("ARP-INF-20260002", "Infokus", "Gudang", "Siti Aminah", "Gedung B", 3.0, "Selesai")
        p3 = Paket("ARP-RTR-20260003", "Router", "Lab", "Budi Hartono", "Gedung A", 1.2, "Diproses")
        for p in (p1, p2, p3):
            tabel.insert(p)

        self.assertEqual(len(tabel.search_by_keyword("", limit=2)), 2)
        self.assertEqual(len(tabel.search_by_keyword("budi")), 2)
        self.assertEqual(len(tabel.search_by_keyword("infokus")), 1)
        self.assertEqual(len(tabel.search_by_keyword("0003")), 1)
        self.assertEqual(tabel.search_by_keyword("tidak-ada"), [])

    def test_batas_resizing_tepat(self) -> None:
        """Data ke-200 belum resize (0.80), data ke-201 langsung resize ke 500 (0.804)."""
        dataset = PaketGenerator(seed=42).generate_dataset(201)
        tabel = HashTable(capacity=250, auto_resize=True)

        for paket in dataset[:200]:
            self.assertTrue(tabel.insert(paket))

        self.assertEqual(tabel.capacity, 250)
        self.assertEqual(tabel.resize_count, 0)
        self.assertAlmostEqual(tabel.get_load_factor(), 0.80, places=4)

        self.assertTrue(tabel.insert(dataset[200]))
        self.assertEqual(tabel.capacity, 500)
        self.assertEqual(tabel.resize_count, 1)


if __name__ == "__main__":
    unittest.main()
