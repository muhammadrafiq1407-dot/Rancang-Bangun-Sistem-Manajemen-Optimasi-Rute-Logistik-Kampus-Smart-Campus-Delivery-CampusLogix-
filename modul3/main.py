
from __future__ import annotations

import sys
from pathlib import Path
from typing import Optional

_MODUL3_DIR = Path(__file__).resolve().parent
_PROJECT_ROOT = _MODUL3_DIR.parent
_DEFAULT_CSV_PAKET = _PROJECT_ROOT / "modul1" / "data" / "paket_dummy_1500.csv"
_DEFAULT_CSV_GRAF = _PROJECT_ROOT / "modul2" / "data" / "graf_kampus_16v_22e.csv"

for _p in (_MODUL3_DIR, _PROJECT_ROOT / "modul1", _PROJECT_ROOT / "modul2"):
    _ps = str(_p)
    if _p.exists() and _ps not in sys.path:
        sys.path.insert(0, _ps)

from modul_a.hash_table import FAKTOR_RESIZE, KAPASITAS_AWAL
from modul_c.system import CampusLogixSystem

LEBAR_GARIS = 70


# Fungsi: Kelas antarmuka CLI terintegrasi.
class CampusLogixCLI:

    # Fungsi: Menyiapkan sistem dan state CLI.
    def __init__(self) -> None:
        self._system: CampusLogixSystem = CampusLogixSystem()

    # Fungsi: Membuat garis pemisah.
    def _garis(self, char: str = "─") -> str:
        return char * (LEBAR_GARIS - 2)

    # Fungsi: Mencetak judul section.
    def _judul_section(self, teks: str) -> None:
        print(f"\n┌{self._garis('─')}┐")
        print(f"│ {teks:<{LEBAR_GARIS - 4}} │")
        print(f"└{self._garis('─')}┘")

    # Fungsi: Mencetak header dan menu utama.
    def _cetak_header_menu(self) -> None:
        stats = self._system.get_statistik_sistem()
        lf = float(stats["load_factor"])
        print(f"\n╔{self._garis('═')}╗")
        print(f"║{'CAMPUSLOGIX — SMART CAMPUS DELIVERY (MODUL C)':^{LEBAR_GARIS - 2}}║")
        print(f"╠{self._garis('═')}╣")
        baris_1 = (
            f"Pos: {self._system.pos_utama:<8} │ Aktif: {stats['size']:<4} "
            f"│ Cap: {stats['capacity']:<4} │ α: {lf:.4f} │ Resize: {stats['resize_count']}x (x{FAKTOR_RESIZE})"
        )
        baris_2 = (
            f"Graf: {stats['graph_vertices']}V/{stats['graph_edges']}E "
            f"│ Queue: {stats['queue_size']:<3} │ Stack Log: {stats['history_size']:<3} "
            f"│ Collision: {stats['collision_count']}"
        )
        print(f"║ {baris_1:<{LEBAR_GARIS - 4}} ║")
        print(f"║ {baris_2:<{LEBAR_GARIS - 4}} ║")
        print(f"╠{self._garis('═')}╣")
        print(f"║ {'1. Lacak Paket & Rekomendasi Rute (BFS)':<{LEBAR_GARIS - 4}} ║")
        print(f"║ {'2. Tambah Paket Baru (Masuk HashTable & Queue)':<{LEBAR_GARIS - 4}} ║")
        print(f"║ {'3. Proses Antrean Pengiriman Berikutnya (FIFO)':<{LEBAR_GARIS - 4}} ║")
        print(f"║ {'4. Selesaikan / Batalkan Paket (Arsip Stack & Hapus)':<{LEBAR_GARIS - 4}} ║")
        print(f"║ {'5. Lihat Riwayat Log Terbaru (LIFO)':<{LEBAR_GARIS - 4}} ║")
        print(f"║ {'6. Inspeksi Keterhubungan Kampus (DFS)':<{LEBAR_GARIS - 4}} ║")
        print(f"║ {'7. Statistik Performa HashTable & Sistem':<{LEBAR_GARIS - 4}} ║")
        print(f"║ {'8. Jalankan Mode Demo Otomatis (3 Skenario Laporan)':<{LEBAR_GARIS - 4}} ║")
        print(f"║ {'9. Daftar & Cari Paket Aktif (Tanpa Resi)':<{LEBAR_GARIS - 4}} ║")
        print(f"║ {'0. Keluar':<{LEBAR_GARIS - 4}} ║")
        print(f"╚{self._garis('═')}╝")

    # Fungsi: Mencetak info hasil bootstrap data.
    def _cetak_bootstrap(self, info: dict[str, object]) -> None:
        self._judul_section("Inisialisasi Sistem CampusLogix")
        print(f"  Dataset paket dimuat : {info['loaded_count']} paket (HashTable)")
        print(
            f"  Graf kampus dimuat   : {info['graph_vertices']} vertex, "
            f"{info['graph_edges']} edge (Pos Utama: {self._system.pos_utama})"
        )
        print(f"  Antrean awal (Queue) : {info['enqueued_count']} resi terdaftar (FIFO)")
        print(
            f"  Kapasitas HashTable  : {KAPASITAS_AWAL} -> {info['capacity']} slot "
            f"({info['resize_count']}x resize, α = {float(info['load_factor']):.4f})"
        )
        if int(info["mapped_count"]) > 0:
            print(
                f"  [Adapter Read-Only]  : {info['mapped_count']} tujuan placeholder "
                "('Gedung A..P') dipetakan otomatis ke vertex resmi Modul 2."
            )

    # Fungsi: Mencetak detail rute pengiriman.
    def _cetak_detail_rute(self, rute: dict[str, object]) -> None:
        if not rute["found"]:
            print("    Rute BFS        : Tidak ditemukan jalur ke gedung tujuan.")
            return
        path = rute["path"]
        assert isinstance(path, list)
        print(f"    Rute BFS        : {' -> '.join(path)}")
        print(
            f"    Transit / Jarak : {rute['hops']} transit (edge) | "
            f"{rute['total_distance']} meter"
        )

    # Fungsi: Menu: lacak paket dan rutenya.
    def _menu_lacak_paket(self) -> None:
        self._judul_section("1. Lacak Paket & Rekomendasi Rute (BFS)")
        resi = input("  Masukkan nomor resi: ")
        try:
            hasil = self._system.lacak_dan_rute(resi)
        except ValueError as err:
            print(f"  [!] Input tidak valid: {err}")
            return

        chain = hasil["bucket_chain"]
        assert isinstance(chain, list)
        idx = int(hasil["bucket_index"])
        if not hasil["found"]:
            print(f"  [x] Paket '{hasil['nomor_resi']}' tidak ditemukan (atau sudah dihapus/dibatalkan).")
            print(f"      Bucket Hash : [{idx:04d}] (panjang rantai saat ini: {len(chain)})")
            return

        paket = hasil["paket"]
        rute = hasil["rute"]
        assert paket is not None and isinstance(rute, dict)
        print(
            f"  [v] Ditemukan di Bucket [{idx:04d}] "
            f"(posisi {hasil['chain_position']}/{hasil['chain_length']} pada rantai)"
        )
        print("      Rantai Bucket : " + " -> ".join(chain) + " -> None")
        print(f"      Nomor Resi    : {paket.nomor_resi}")
        print(f"      Barang        : {paket.nama_barang} ({paket.berat} kg)")
        print(f"      Pengirim      : {paket.pengirim}")
        print(f"      Penerima      : {paket.penerima}")
        print(f"      Tujuan        : {paket.gedung_tujuan}")
        print(f"      Status        : {paket.status}")
        self._cetak_detail_rute(rute)

    # Fungsi: Menu: tambah paket baru.
    def _menu_tambah_paket(self) -> None:
        self._judul_section("2. Tambah Paket Baru (HashTable & Queue)")
        katalog = self._system.get_katalog_barang()
        print("  Katalog Barang:")
        for i, (nama, kode) in enumerate(katalog, start=1):
            print(f"    {i:>2}. {nama:<15} ({kode})")

        try:
            pilihan = int(input("\n  Pilih nomor barang (1-10): ").strip()) - 1
            if not (0 <= pilihan < len(katalog)):
                print("  [!] Nomor barang di luar rentang.")
                return
            nama_barang, kode_barang = katalog[pilihan]
            pengirim = input("  Pengirim     : ").strip()
            penerima = input("  Penerima     : ").strip()
            print(
                "  Vertex valid : " + ", ".join(self._system.graph.vertices)
            )
            gedung = input("  Gedung tujuan: ").strip()
            berat = float(input("  Berat (kg)   : ").strip())

            paket = self._system.tambah_paket(
                kode_barang=kode_barang,
                nama_barang=nama_barang,
                pengirim=pengirim,
                penerima=penerima,
                gedung_tujuan=gedung,
                berat=berat,
            )
        except ValueError as err:
            print(f"  [!] Gagal menambahkan paket: {err}")
            return

        hasil = self._system.lacak_dan_rute(paket.nomor_resi)
        rute = hasil["rute"]
        print(f"\n  [v] Paket berhasil ditambahkan ke HashTable dan didaftarkan ke Queue!")
        print(f"      Nomor Resi    : {paket.nomor_resi}")
        print(f"      Bucket Indeks : [{int(hasil['bucket_index']):04d}]")
        print(f"      Tujuan Resmi  : {paket.gedung_tujuan}")
        print(f"      Antrean Queue : {self._system.delivery_queue.size} resi menunggu")
        if isinstance(rute, dict):
            self._cetak_detail_rute(rute)

    # Fungsi: Menu: proses antrean pengiriman berikutnya.
    def _menu_proses_antrean(self) -> None:
        self._judul_section("3. Proses Antrean Pengiriman Berikutnya (FIFO)")
        hasil = self._system.proses_antrean_berikutnya()
        skipped = self._system.last_skipped_stale
        if skipped:
            print(
                f"  [Info Lazy Deletion] {len(skipped)} stale entry dilewati otomatis "
                f"(sudah tidak ada di HashTable): {', '.join(skipped)}"
            )

        if hasil is None:
            print("  [!] Antrean pengiriman kosong (tidak ada paket aktif tersisa).")
            return

        paket = hasil["paket"]
        rute = hasil["rute"]
        assert isinstance(rute, dict)
        print(f"  [v] Memproses resi terdepan: {paket.nomor_resi}")
        print(f"      Barang        : {paket.nama_barang} -> {paket.gedung_tujuan}")
        print(f"      Status Baru   : {paket.status}")
        print(
            f"      Bucket Hash   : [{int(hasil['bucket_index']):04d}] "
            f"(panjang rantai: {hasil['chain_length']})"
        )
        self._cetak_detail_rute(rute)
        print(f"      Sisa Queue    : {self._system.delivery_queue.size} resi")

    # Fungsi: Menu: selesaikan/batalkan paket.
    def _menu_tutup_paket(self) -> None:
        self._judul_section("4. Selesaikan / Batalkan Paket (Stack & Hapus)")
        resi = input("  Masukkan nomor resi: ")
        aksi = input("  Pilih aksi (1 = Selesai, 2 = Dibatalkan): ").strip()
        try:
            if aksi == "1":
                entry = self._system.selesaikan_paket(resi)
            elif aksi == "2":
                entry = self._system.batalkan_paket(resi)
            else:
                print("  [!] Pilihan aksi tidak valid (masukkan 1 atau 2).")
                return
        except ValueError as err:
            print(f"  [!] Gagal memproses: {err}")
            return

        print(f"\n  [v] Paket '{entry.nomor_resi}' ditandai [{entry.status_akhir}].")
        print("      Urutan proses: Update Status -> Push ke Stack Log -> Delete dari HashTable")
        print(f"      Rute Log      : {entry.rute_singkat} ({entry.hops} transit, {entry.total_jarak} m)")
        print(f"      Ukuran Aktif  : HashTable={self._system.hash_table.size}, Stack Log={self._system.history_stack.size}")

    # Fungsi: Menu: lihat riwayat pengiriman.
    def _menu_lihat_riwayat(self) -> None:
        self._judul_section("5. Riwayat Log Terbaru (LIFO — Puncak Stack)")
        raw = input("  Tampilkan berapa log terbaru? (Enter = 10): ").strip()
        limit = 10
        if raw:
            try:
                limit = max(1, int(raw))
            except ValueError:
                print("  [!] Input bukan angka, menampilkan 10 log terbaru.")

        entries = self._system.lihat_riwayat_terbaru(limit=limit)
        if not entries:
            print("  Stack riwayat log masih kosong.")
            return

        print(f"  Menampilkan {len(entries)} catatan paling mutakhir (total di Stack: {self._system.history_stack.size}):\n")
        for i, entry in enumerate(entries, start=1):
            print(
                f"  {i:>2}. [{entry.status_akhir:<10}] {entry.nomor_resi} | "
                f"{entry.nama_barang} -> {entry.gedung_tujuan} | {entry.waktu_aksi}"
            )
            print(f"      Rute: {entry.rute_singkat} ({entry.hops} transit, {entry.total_jarak} m)")

    # Fungsi: Menu: inspeksi keterjangkauan graf (DFS).
    def _menu_inspeksi_dfs(self) -> None:
        self._judul_section("6. Inspeksi Keterhubungan Kampus (DFS Reachability)")
        hasil = self._system.inspeksi_dfs(self._system.pos_utama)
        urutan = hasil["visit_order"]
        assert isinstance(urutan, list)
        print(f"  Titik Awal        : {self._system.pos_utama}")
        print(
            f"  Gedung Terjangkau : {hasil['reachable_count']} / "
            f"{self._system.graph.num_vertices}"
        )
        print(f"  Semua Terhubung   : {'Ya' if hasil['all_reachable'] else 'Tidak'}")
        print(f"  Urutan Kunjungan  : {' -> '.join(urutan)}")

    # Fungsi: Menu: statistik sistem.
    def _menu_statistik(self) -> None:
        self._judul_section("7. Statistik Performa HashTable & Sistem")
        stats = self._system.get_statistik_sistem()
        print(f"  Kapasitas Awal / Akhir : {KAPASITAS_AWAL} / {stats['capacity']} slot")
        print(f"  Paket Aktif (size)     : {stats['size']} paket")
        print(f"  Total Paket Dibuat     : {stats['total_paket_dibuat']} paket")
        print(f"  Load Factor (α)        : {float(stats['load_factor']):.4f} (ambang > 0.80)")
        print(f"  Resize Terjadi         : {stats['resize_count']} kali (strategi 2x doubling)")
        print(f"  Total Collision        : {stats['collision_count']} kali")
        print(f"  Max Chain Length       : {stats['max_chain_length']} node")
        print(f"  Queue Pengiriman       : {stats['queue_size']} resi")
        print(f"  Stack Riwayat Log      : {stats['history_size']} entri")
        print(f"  Cek Invarian           : size + log = {int(stats['size']) + int(stats['history_size'])}")

        riwayat_resize = stats["resize_history"]
        assert isinstance(riwayat_resize, list)
        if riwayat_resize:
            print("\n  Riwayat Dynamic Resizing:")
            for tahap, trigger_n, cap_lama, cap_baru, lf_lama, lf_baru, _coll in riwayat_resize:
                print(
                    f"    #{tahap}: n={trigger_n} | {cap_lama} -> {cap_baru} | "
                    f"α {lf_lama:.4f} -> {lf_baru:.4f}"
                )

    # Fungsi: Menu: demo otomatis.
    def _menu_demo_otomatis(self) -> None:
        self._judul_section("8. MODE DEMO OTOMATIS — 3 SKENARIO LAPORAN")
        skenario_list = self._system.pilih_skenario_demo()
        if not skenario_list:
            print("  [!] Tidak ada paket aktif yang cukup untuk demo otomatis.")
            return

        for skenario in skenario_list:
            label = str(skenario["label"])
            resi = str(skenario["nomor_resi"])
            aksi = str(skenario["aksi"])
            print(f"\n  ─── {label} ───")

            sebelum = self._system.lacak_dan_rute(resi)
            if not sebelum["found"]:
                print(f"  [!] Resi {resi} tidak ditemukan.")
                continue

            idx = int(sebelum["bucket_index"])
            chain_awal = sebelum["bucket_chain"]
            rute = sebelum["rute"]
            paket = sebelum["paket"]
            assert isinstance(chain_awal, list) and isinstance(rute, dict) and paket is not None

            print(f"  Resi Sampel      : {resi} ({paket.nama_barang} -> {paket.gedung_tujuan})")
            print(f"  Bucket Indeks    : [{idx:04d}] ({len(chain_awal)} node sebelum hapus)")
            print(f"  Rantai Sebelum   : {' -> '.join(chain_awal)} -> None")
            self._cetak_detail_rute(rute)

            if aksi == "Selesai":
                entry = self._system.selesaikan_paket(resi)
            else:
                entry = self._system.batalkan_paket(resi)

            chain_akhir = self._system.hash_table.get_bucket_chain(idx)
            chain_teks = (
                " -> ".join(chain_akhir) + " -> None" if chain_akhir else "(kosong)"
            )
            print(f"  Aksi Selesai     : Status -> [{entry.status_akhir}], Push Stack, Delete HashTable")
            print(f"  Rantai Sesudah   : {chain_teks} ({len(chain_akhir)} node tersisa)")

        print("\n  ─── Puncak Stack Riwayat Log (LIFO — Terbaru di Atas) ───")
        for i, entry in enumerate(self._system.lihat_riwayat_terbaru(limit=5), start=1):
            print(
                f"    {i}. [{entry.status_akhir:<10}] {entry.nomor_resi} -> {entry.gedung_tujuan} "
                f"| {entry.rute_singkat}"
            )
        stats = self._system.get_statistik_sistem()
        print(
            f"\n  Ringkasan Akhir  : HashTable={stats['size']}, Stack Log={stats['history_size']}, "
            f"Total={int(stats['size']) + int(stats['history_size'])} (sesuai total dibuat={stats['total_paket_dibuat']})"
        )

    # Fungsi: Mencetak tabel daftar paket.
    def _cetak_tabel_paket(self, daftar: list[object], start_no: int = 1) -> None:
        if not daftar:
            print("  (Tidak ada paket yang ditampilkan.)")
            return
        print(
            f"  {'No':>4} │ {'Nomor Resi':<17} │ {'Barang':<16} │ "
            f"{'Penerima':<16} │ {'Tujuan':<12} │ {'Status'}"
        )
        print("  " + "─" * 92)
        for i, paket in enumerate(daftar, start=start_no):
            barang = str(getattr(paket, "nama_barang", ""))[:16]
            penerima = str(getattr(paket, "penerima", ""))[:16]
            tujuan = str(getattr(paket, "gedung_tujuan", ""))[:12]
            resi = str(getattr(paket, "nomor_resi", ""))
            status = str(getattr(paket, "status", ""))
            print(
                f"  {i:>4} │ {resi:<17} │ {barang:<16} │ "
                f"{penerima:<16} │ {tujuan:<12} │ {status}"
            )

    # Fungsi: Menu: daftar dan cari paket aktif.
    def _menu_daftar_cari_paket(self) -> None:
        self._judul_section("9. Daftar & Cari Paket Aktif (Tanpa Resi)")
        print("  1. Lihat Semua Paket Aktif (per halaman)")
        print("  2. Cari Paket (nama barang / penerima / pengirim / gedung / resi)")
        print("  3. Filter Paket berdasarkan Gedung Tujuan")
        print("  4. Lihat Paket dalam Antrean Pengiriman (Queue)")
        sub = input("  Pilih sub-menu (1-4): ").strip()

        if sub == "1":
            limit = 15
            offset = 0
            while True:
                data = self._system.daftar_paket_aktif(offset=offset, limit=limit)
                items = data["items"]
                total = int(data["total"])
                offset = int(data["offset"])
                assert isinstance(items, list)

                if total == 0:
                    print("  Belum ada paket aktif di HashTable.")
                    return

                akhir = min(offset + len(items), total)
                print(f"\n  Menampilkan paket {offset + 1}–{akhir} dari {total} paket aktif:")
                self._cetak_tabel_paket(items, start_no=offset + 1)

                nav = input("\n  [n] Berikutnya | [p] Sebelumnya | [k] Kembali: ").strip().lower()
                if nav == "n":
                    if offset + limit < total:
                        offset += limit
                    else:
                        print("  [i] Sudah berada di halaman terakhir.")
                elif nav == "p":
                    if offset - limit >= 0:
                        offset -= limit
                    else:
                        print("  [i] Sudah berada di halaman pertama.")
                elif nav == "k" or nav == "":
                    break
                else:
                    print("  [!] Perintah navigasi tidak valid.")

        elif sub == "2":
            kata_kunci = input("  Masukkan kata kunci pencarian: ").strip()
            try:
                hasil = self._system.cari_paket_aktif(kata_kunci, field="semua")
            except ValueError as err:
                print(f"  [!] Input tidak valid: {err}")
                return

            if not hasil:
                print(f"  [x] Tidak ditemukan paket aktif yang cocok dengan '{kata_kunci}'.")
                return

            maks_tampil = 30
            print(f"\n  Ditemukan {len(hasil)} paket aktif yang cocok dengan '{kata_kunci}':")
            self._cetak_tabel_paket(hasil[:maks_tampil], start_no=1)
            if len(hasil) > maks_tampil:
                print(
                    f"  ... dan {len(hasil) - maks_tampil} paket lainnya. "
                    "Persempit kata kunci untuk melihat lebih spesifik."
                )

        elif sub == "3":
            print("  Daftar Gedung (Vertex Valid):")
            print("  " + ", ".join(self._system.graph.vertices))
            gedung = input("  Masukkan nama gedung tujuan: ").strip()
            try:
                hasil = self._system.cari_paket_aktif(gedung, field="gedung")
            except ValueError as err:
                print(f"  [!] Input tidak valid: {err}")
                return

            if not hasil:
                print(f"  [x] Tidak ada paket aktif untuk gedung '{gedung}'.")
                return

            maks_tampil = 30
            print(f"\n  Ditemukan {len(hasil)} paket aktif menuju '{gedung}':")
            self._cetak_tabel_paket(hasil[:maks_tampil], start_no=1)
            if len(hasil) > maks_tampil:
                print(f"  ... dan {len(hasil) - maks_tampil} paket lainnya.")

        elif sub == "4":
            total_q = self._system.delivery_queue.size
            if total_q == 0:
                print("  Antrean pengiriman kosong.")
                return
            limit = 20
            daftar_q = self._system.daftar_antrean_aktif(limit=limit)
            print(f"\n  Menampilkan {len(daftar_q)} dari {total_q} resi terdepan di Queue (FIFO):")
            print(
                f"  {'No':>4} │ {'Nomor Resi':<17} │ {'Barang':<16} │ "
                f"{'Tujuan':<12} │ {'Status'}"
            )
            print("  " + "─" * 76)
            for item in daftar_q:
                pos = int(item["posisi"])
                resi = str(item["nomor_resi"])
                if item["aktif"] and item["paket"] is not None:
                    p = item["paket"]
                    barang = str(getattr(p, "nama_barang", ""))[:16]
                    tujuan = str(getattr(p, "gedung_tujuan", ""))[:12]
                    status = str(getattr(p, "status", ""))
                    print(f"  {pos:>4} │ {resi:<17} │ {barang:<16} │ {tujuan:<12} │ {status}")
                else:
                    print(f"  {pos:>4} │ {resi:<17} │ {'(stale entry)':<16} │ {'-':<12} │ Sudah dihapus")
        else:
            print("  [!] Pilihan sub-menu tidak valid (masukkan 1-4).")

    # Fungsi: Loop utama CLI.
    def jalankan(self, auto_demo: bool = False) -> None:
        try:
            info = self._system.bootstrap(
                csv_paket_path=str(_DEFAULT_CSV_PAKET),
                csv_graf_path=str(_DEFAULT_CSV_GRAF),
                batch_antrean=30,
            )
            self._cetak_bootstrap(info)
        except (FileNotFoundError, ValueError, OSError) as err:
            print(f"[Error Bootstrap] {err}")
            return

        if auto_demo:
            self._menu_demo_otomatis()
            return

        while True:
            self._cetak_header_menu()
            try:
                pilihan = input("  Pilih menu (0-9): ").strip()
            except (KeyboardInterrupt, EOFError):
                print("\n  Program dihentikan. Terima kasih.")
                break

            if pilihan == "1":
                self._menu_lacak_paket()
            elif pilihan == "2":
                self._menu_tambah_paket()
            elif pilihan == "3":
                self._menu_proses_antrean()
            elif pilihan == "4":
                self._menu_tutup_paket()
            elif pilihan == "5":
                self._menu_lihat_riwayat()
            elif pilihan == "6":
                self._menu_inspeksi_dfs()
            elif pilihan == "7":
                self._menu_statistik()
            elif pilihan == "8":
                self._menu_demo_otomatis()
            elif pilihan == "9":
                self._menu_daftar_cari_paket()
            elif pilihan == "0":
                print("\n  Terima kasih telah menggunakan CampusLogix!\n")
                break
            else:
                print("  [!] Pilihan tidak valid. Masukkan angka 0 sampai 9.")


if __name__ == "__main__":
    mode_demo = "--demo" in sys.argv
    CampusLogixCLI().jalankan(auto_demo=mode_demo)
