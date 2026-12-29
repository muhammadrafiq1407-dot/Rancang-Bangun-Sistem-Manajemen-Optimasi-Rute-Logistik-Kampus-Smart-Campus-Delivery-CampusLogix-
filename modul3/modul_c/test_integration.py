
from __future__ import annotations

import sys
import unittest
from pathlib import Path

_MODUL3_DIR = Path(__file__).resolve().parent.parent
_PROJECT_ROOT = _MODUL3_DIR.parent
_CSV_PAKET = _PROJECT_ROOT / "modul1" / "data" / "paket_dummy_1500.csv"
_CSV_GRAF = _PROJECT_ROOT / "modul2" / "data" / "graf_kampus_16v_22e.csv"

for _p in (_MODUL3_DIR, _PROJECT_ROOT / "modul1", _PROJECT_ROOT / "modul2"):
    _ps = str(_p)
    if _p.exists() and _ps not in sys.path:
        sys.path.insert(0, _ps)

from modul_b.graph_loader import POS_UTAMA
from modul_c.models import LogEntry
from modul_c.system import CampusLogixSystem


# Fungsi: Kelas pengujian integrasi untuk CampusLogixSystem.
class TestCampusLogixIntegration(unittest.TestCase):

    # Fungsi: Menyiapkan sistem terintegrasi sebelum setiap pengujian.
    def setUp(self) -> None:
        self.sys = CampusLogixSystem(pos_utama=POS_UTAMA)
        self.info = self.sys.bootstrap(
            csv_paket_path=str(_CSV_PAKET),
            csv_graf_path=str(_CSV_GRAF),
            batch_antrean=30,
        )

    # Fungsi: Menguji bootstrap 1.500 paket dan sinkronisasi 16 gedung.
    def test_bootstrap_1500_dan_sinkronisasi_16_vertex(self) -> None:
        self.assertEqual(self.info["loaded_count"], 1500)
        self.assertEqual(self.info["mapped_count"], 1500)
        self.assertEqual(self.sys.pos_utama, "Gerbang")
        self.assertEqual(self.sys.hash_table.size, 1500)
        self.assertEqual(self.sys.hash_table.capacity, 2000)
        self.assertEqual(self.sys.hash_table.resize_count, 3)
        self.assertAlmostEqual(self.sys.hash_table.get_load_factor(), 0.75, places=4)
        self.assertEqual(self.sys.graph.num_vertices, 16)
        self.assertEqual(self.sys.graph.num_edges, 22)
        self.assertEqual(self.sys.delivery_queue.size, 30)

        # Pastikan seluruh elemen antrean bertipe str (nomor_resi), bukan Paket.
        isi_antrean = self.sys.peek_antrean(limit=30)
        self.assertEqual(len(isi_antrean), 30)
        for item in isi_antrean:
            self.assertIsInstance(item, str)

    # Fungsi: Menguji alur tambah, lacak, hingga selesaikan paket.
    def test_alur_lengkap_tambah_lacak_selesaikan(self) -> None:
        awal_size = self.sys.hash_table.size
        paket = self.sys.tambah_paket(
            kode_barang="ARD",
            nama_barang="Modul Arduino",
            pengirim="Lab TI",
            penerima="Budi",
            gedung_tujuan="GB FST",
            berat=0.35,
        )
        self.assertEqual(self.sys.hash_table.size, awal_size + 1)

        # Lacak dengan huruf kecil & spasi untuk menguji normalisasi resi.
        hasil = self.sys.lacak_dan_rute(f"  {paket.nomor_resi.lower()}  ")
        self.assertTrue(hasil["found"])
        rute = hasil["rute"]
        assert isinstance(rute, dict)
        self.assertTrue(rute["found"])
        self.assertEqual(rute["path"][0], "Gerbang")
        self.assertEqual(rute["path"][-1], "GB FST")
        self.assertGreater(int(rute["total_distance"]), 0)

        entry = self.sys.selesaikan_paket(paket.nomor_resi.lower())
        self.assertIsInstance(entry, LogEntry)
        self.assertEqual(entry.status_akhir, "Selesai")
        self.assertEqual(entry.nomor_resi, paket.nomor_resi)
        self.assertEqual(self.sys.hash_table.size, awal_size)
        self.assertIsNone(self.sys.hash_table.search(paket.nomor_resi))

        riwayat = self.sys.lihat_riwayat_terbaru(limit=5)
        self.assertEqual(len(riwayat), 1)
        self.assertEqual(riwayat[0].nomor_resi, paket.nomor_resi)

        # Penghapusan ganda harus melempar ValueError.
        with self.assertRaises(ValueError):
            self.sys.selesaikan_paket(paket.nomor_resi)

    # Fungsi: Menguji rantai collision tetap utuh setelah penghapusan.
    def test_collision_bucket_tetap_utuh_setelah_delete(self) -> None:
        collisions = self.sys.hash_table.get_collision_buckets(limit=1)
        self.assertTrue(collisions, "Harus terdapat minimal 1 bucket dengan collision.")
        idx, panjang_awal, keys = collisions[0]
        self.assertGreater(panjang_awal, 1)

        target_hapus = keys[0]
        sisa_kunci = keys[1:]
        entry = self.sys.batalkan_paket(target_hapus)
        self.assertEqual(entry.status_akhir, "Dibatalkan")

        rantai_sesudah = self.sys.hash_table.get_bucket_chain(idx)
        self.assertEqual(len(rantai_sesudah), panjang_awal - 1)
        self.assertNotIn(target_hapus, rantai_sesudah)
        for key in sisa_kunci:
            self.assertIn(key, rantai_sesudah)
            self.assertIsNotNone(self.sys.hash_table.search(key))

    # Fungsi: Menguji lazy deletion untuk resi kedaluwarsa di antrean.
    def test_lazy_deletion_pada_queue(self) -> None:
        sys_baru = CampusLogixSystem(pos_utama=POS_UTAMA)
        p1 = sys_baru.tambah_paket("HDM", "Kabel HDMI", "Pos", "Ani", "Rektor", 0.3)
        p2 = sys_baru.tambah_paket("FLS", "Flashdisk", "Pos", "Beni", "Lab", 0.1)

        sys_baru.batalkan_paket(p1.nomor_resi)
        hasil = sys_baru.proses_antrean_berikutnya()
        self.assertIsNotNone(hasil)
        assert hasil is not None
        self.assertEqual(hasil["nomor_resi"], p2.nomor_resi)

    # Fungsi: Menguji penghapusan paket langsung dari sistem.
    def test_hapus_paket_langsung(self) -> None:
        sys_baru = CampusLogixSystem(pos_utama=POS_UTAMA)
        p1 = sys_baru.tambah_paket("HDM", "Kabel HDMI", "Pos", "Ani", "Rektor", 0.3)
        p2 = sys_baru.tambah_paket("FLS", "Flashdisk", "Pos", "Beni", "Lab", 0.1)

        dihapus = sys_baru.hapus_paket(p1.nomor_resi.lower())
        self.assertEqual(dihapus.nomor_resi, p1.nomor_resi)
        self.assertIsNone(sys_baru.hash_table.search(p1.nomor_resi))
        self.assertEqual(sys_baru.history_stack.size, 0)

        # Menghapus ulang atau resi kosong harus melempar ValueError.
        with self.assertRaises(ValueError):
            sys_baru.hapus_paket(p1.nomor_resi)
        with self.assertRaises(ValueError):
            sys_baru.hapus_paket("   ")

        # Lazy deletion tetap melewatkan p1 di antrean.
        hasil = sys_baru.proses_antrean_berikutnya()
        self.assertIsNotNone(hasil)
        assert hasil is not None
        self.assertEqual(hasil["nomor_resi"], p2.nomor_resi)
        self.assertEqual(hasil["skipped_stale"], [p1.nomor_resi])
        self.assertEqual(sys_baru.last_skipped_stale, [p1.nomor_resi])

        # Queue sekarang kosong.
        self.assertIsNone(sys_baru.proses_antrean_berikutnya())

    # Fungsi: Menguji perhitungan rute saat awal dan tujuan sama.
    def test_rute_gerbang_ke_gerbang(self) -> None:
        paket = self.sys.tambah_paket("QRN", "Al-Qur'an", "Gudang", "Staf", "gerbang", 0.5)
        hasil = self.sys.lacak_dan_rute(paket.nomor_resi)
        self.assertTrue(hasil["found"])
        rute = hasil["rute"]
        assert isinstance(rute, dict)
        self.assertEqual(rute["path"], ["Gerbang"])
        self.assertEqual(rute["hops"], 0)
        self.assertEqual(rute["total_distance"], 0)

    # Fungsi: Menguji validasi input dan penanganan struktur kosong.
    def test_edge_cases_validasi_dan_struktur_kosong(self) -> None:
        sys_kosong = CampusLogixSystem()
        self.assertIsNone(sys_kosong.proses_antrean_berikutnya())
        self.assertEqual(sys_kosong.lihat_riwayat_terbaru(5), [])
        self.assertEqual(sys_kosong.peek_antrean(5), [])

        # Format resi invalid.
        with self.assertRaises(ValueError):
            sys_kosong.lacak_dan_rute("Bukan-Resi")

        # Format valid namun tidak ada di HashTable.
        tidak_ada = sys_kosong.lacak_dan_rute("ARP-HDM-20269999")
        self.assertFalse(tidak_ada["found"])

        # Tujuan tidak terdaftar di 16 vertex Modul 2.
        with self.assertRaises(ValueError):
            sys_kosong.tambah_paket("HDM", "Kabel HDMI", "A", "B", "Gedung Fiktif", 0.5)

    # Fungsi: Menguji urutan LIFO riwayat dan konsistensi jumlah data.
    def test_riwayat_lifo_non_destruktif_dan_invarian_jumlah(self) -> None:
        p1 = self.sys.tambah_paket("RTR", "Router", "A", "B", "IC", 0.8)
        p2 = self.sys.tambah_paket("SWT", "Switch", "A", "B", "G. Tarbiyah", 1.2)
        p3 = self.sys.tambah_paket("CTV", "CCTV", "A", "B", "Kedai Gopal", 2.0)

        self.sys.selesaikan_paket(p1.nomor_resi)
        self.sys.batalkan_paket(p2.nomor_resi)
        self.sys.selesaikan_paket(p3.nomor_resi)

        baca_1 = [e.nomor_resi for e in self.sys.lihat_riwayat_terbaru(3)]
        baca_2 = [e.nomor_resi for e in self.sys.lihat_riwayat_terbaru(3)]
        self.assertEqual(baca_1, [p3.nomor_resi, p2.nomor_resi, p1.nomor_resi])
        self.assertEqual(baca_1, baca_2)

        stats = self.sys.get_statistik_sistem()
        self.assertEqual(
            int(stats["size"]) + int(stats["history_size"]),
            int(stats["total_paket_dibuat"]),
        )

    # Fungsi: Menguji DFS menjangkau seluruh 16 gedung kampus.
    def test_dfs_reachability_16_gedung(self) -> None:
        hasil = self.sys.inspeksi_dfs(POS_UTAMA)
        self.assertTrue(hasil["all_reachable"])
        self.assertEqual(hasil["reachable_count"], 16)
        self.assertEqual(len(set(hasil["visit_order"])), 16)

    # Fungsi: Menguji fitur daftar dan cari paket selain dengan resi.
    def test_daftar_dan_cari_paket_tanpa_resi(self) -> None:
        p_baru = self.sys.tambah_paket(
            kode_barang="ARD",
            nama_barang="Sensor Ultrasonik Unik",
            pengirim="Lab Robo",
            penerima="ZaraTester",
            gedung_tujuan="GB FST",
            berat=0.25,
        )

        # Paginasi paket aktif.
        hal1 = self.sys.daftar_paket_aktif(offset=0, limit=15)
        self.assertEqual(hal1["total"], 1501)
        self.assertEqual(len(hal1["items"]), 15)

        # Cari tanpa tahu nomor resi (nama barang / penerima).
        hasil_barang = self.sys.cari_paket_aktif("ultrasonik unik", field="barang")
        self.assertEqual(len(hasil_barang), 1)
        self.assertEqual(hasil_barang[0].nomor_resi, p_baru.nomor_resi)

        hasil_penerima = self.sys.cari_paket_aktif("zaratester", field="penerima")
        self.assertEqual(len(hasil_penerima), 1)
        self.assertEqual(hasil_penerima[0].nomor_resi, p_baru.nomor_resi)

        # Cek filter gedung.
        hasil_gedung = self.sys.cari_paket_aktif("GB FST", field="gedung")
        self.assertTrue(any(p.nomor_resi == p_baru.nomor_resi for p in hasil_gedung))

        # Cek antrean aktif menampilkan detail paket.
        antrean = self.sys.daftar_antrean_aktif(limit=5)
        self.assertEqual(len(antrean), 5)
        self.assertTrue(antrean[0]["aktif"])
        self.assertIsNotNone(antrean[0]["paket"])

        # Validasi kata kunci kosong dan field invalid.
        with self.assertRaises(ValueError):
            self.sys.cari_paket_aktif("   ")
        with self.assertRaises(ValueError):
            self.sys.cari_paket_aktif("test", field="tidak_ada")


if __name__ == "__main__":
    unittest.main(verbosity=2)
