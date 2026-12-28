
import csv
from pathlib import Path
from typing import List

from modul_a.benchmark import BenchmarkRunner
from modul_a.generator import PaketGenerator
from modul_a.hash_table import FAKTOR_RESIZE, KAPASITAS_AWAL, HashTable
from modul_a.paket import KATALOG_BARANG, STATUS_VALID, Paket, ResiGenerator

CSV_PATH = Path("data") / "paket_dummy_1500.csv"
LEBAR_GARIS = 66


# Fungsi: Membaca file CSV dan mengubahnya menjadi daftar objek Paket.
def muat_dari_csv(path: Path) -> List[Paket]:
    data: List[Paket] = []
    with path.open(mode="r", encoding="utf-8", newline="") as file_csv:
        reader = csv.DictReader(file_csv)
        for row in reader:
            data.append(Paket.from_dict(row))
    return data


# Fungsi: Membuat bar teks sederhana untuk visualisasi rasio.
def buat_bar(rasio: float, panjang: int = 20, isi: str = "█", kosong: str = "░") -> str:
    rasio_aman = max(0.0, min(1.0, rasio))
    jumlah_isi = int(round(rasio_aman * panjang))
    return isi * jumlah_isi + kosong * (panjang - jumlah_isi)


# Fungsi: Kelas antarmuka CLI untuk Modul A.
class CampusLogixCLI:

    # Fungsi: Menyiapkan state awal CLI (tabel hash, generator).
    def __init__(self) -> None:
        self._tabel: HashTable = HashTable()
        self._resi_gen: ResiGenerator = ResiGenerator()
        self._dataset_path: Path = CSV_PATH

    # Fungsi: Mencetak judul section di terminal.
    def _judul_section(self, teks: str) -> None:
        print(f"\n┌{'─' * (LEBAR_GARIS - 2)}┐")
        print(f"│ {teks:<{LEBAR_GARIS - 4}} │")
        print(f"└{'─' * (LEBAR_GARIS - 2)}┘")

    # Fungsi: Menampilkan menu utama.
    def _cetak_menu(self) -> None:
        lf = self._tabel.get_load_factor()
        bar_lf = buat_bar(lf / 1.0, panjang=14)

        print(f"\n╔{'═' * (LEBAR_GARIS - 2)}╗")
        print(f"║{'CAMPUSLOGIX  •  MODUL A: HASH TABLE INVENTORY':^{LEBAR_GARIS - 2}}║")
        print(f"╠{'═' * (LEBAR_GARIS - 2)}╣")
        status_1 = (
            f"Data: {self._tabel.size:<5} │ Kapasitas: {self._tabel.capacity:<5} "
            f"│ Resize: {self._tabel.resize_count}x (x{FAKTOR_RESIZE})"
        )
        status_2 = (
            f"Load Factor: [{bar_lf}] {lf * 100:5.2f}%  │ Collision: {self._tabel.collision_count}"
        )
        print(f"║ {status_1:<{LEBAR_GARIS - 4}} ║")
        print(f"║ {status_2:<{LEBAR_GARIS - 4}} ║")
        print(f"╠{'═' * (LEBAR_GARIS - 2)}╣")
        print(f"║ {'[ DATA & DATASET ]':<{LEBAR_GARIS - 4}} ║")
        print(f"║ {'  1. Generate Dataset CSV (1.500 Paket)':<{LEBAR_GARIS - 4}} ║")
        print(f"║ {'  2. Muat Dataset CSV ke Hash Table Dinamis':<{LEBAR_GARIS - 4}} ║")
        print(f"╠{'─' * (LEBAR_GARIS - 2)}╣")
        print(f"║ {'[ OPERASI PAKET (CRUD) ]':<{LEBAR_GARIS - 4}} ║")
        print(f"║ {'  3. Cari Paket (Nomor Resi + Letak Bucket)':<{LEBAR_GARIS - 4}} ║")
        print(f"║ {'  4. Tambah Paket Baru (Deteksi Collision & Resize)':<{LEBAR_GARIS - 4}} ║")
        print(f"║ {'  5. Update Status Paket':<{LEBAR_GARIS - 4}} ║")
        print(f"║ {'  6. Hapus Paket (Cari / Pilih dari Daftar)':<{LEBAR_GARIS - 4}} ║")
        print(f"╠{'─' * (LEBAR_GARIS - 2)}╣")
        print(f"║ {'[ VISUALISASI & ANALISIS HASH TABLE ]':<{LEBAR_GARIS - 4}} ║")
        print(f"║ {'  7. Statistik, Distribusi Rantai & Peta Bucket':<{LEBAR_GARIS - 4}} ║")
        print(f"║ {'  8. Lihat Contoh Collision (Separate Chaining)':<{LEBAR_GARIS - 4}} ║")
        print(f"║ {'  9. Riwayat Penambahan / Resize Hash Table':<{LEBAR_GARIS - 4}} ║")
        print(f"║ {' 10. Benchmark Performa (Statis vs Dinamis)':<{LEBAR_GARIS - 4}} ║")
        print(f"╠{'─' * (LEBAR_GARIS - 2)}╣")
        print(f"║ {'  0. Keluar':<{LEBAR_GARIS - 4}} ║")
        print(f"╚{'═' * (LEBAR_GARIS - 2)}╝")

    # Fungsi: Mencetak statistik hash table.
    def _cetak_stats(self, label: str, stats: dict) -> None:
        self._judul_section(label)
        lf = float(stats["load_factor"])
        bar_lf = buat_bar(lf if lf <= 1.0 else 1.0, panjang=24)
        cap = int(stats["capacity"])
        terisi = int(stats["bucket_terisi"])
        kosong = cap - terisi

        if "kapasitas_awal" in stats:
            print(f"  Kapasitas Awal      : {stats['kapasitas_awal']} slot")
            print(f"  Kapasitas Akhir     : {cap} slot")
        else:
            print(f"  Kapasitas Saat Ini  : {cap} slot")
        print(f"  Jumlah Data (size)  : {stats['size']} paket")
        print(f"  Bucket Terisi/Kosong: {terisi} terisi / {kosong} kosong")
        print(f"  Load Factor (α)     : {lf:.4f}  [{bar_lf}] ({lf * 100:.2f}%)")
        print(f"  Jumlah Resize       : {stats['resize_count']} kali")
        print(f"  Total Collision     : {stats['collision_count']} kali")
        print(f"  Max Chain Length    : {stats['max_chain_length']} node")
        if "avg_search_us" in stats:
            print(f"  Rata-rata Search    : {stats['avg_search_us']:.4f} us/paket")

    # Fungsi: Mencetak riwayat penambahan dan resize tabel.
    def _cetak_riwayat_resize(self, tabel: HashTable, judul: str = "Riwayat Penambahan / Resize") -> None:
        self._judul_section(judul)
        riwayat = tabel.resize_history
        if not riwayat:
            print("  Belum ada resize yang terjadi.")
            print(
                f"  Kapasitas saat ini tetap {tabel.capacity} slot "
                f"(size={tabel.size}, α={tabel.get_load_factor():.4f})."
            )
            print("  Resize otomatis terpicu setiap kali Load Factor melewati 0.80.")
            return

        print(
            f"  {'#':>2} │ {'Trigger n':>9} │ {'Kapasitas Lama → Baru':^21} │ "
            f"{'α Sebelum':>9} │ {'α Sesudah':>9} │ {'Collision':>9}"
        )
        print(f"  {'─' * 2}─┼─{'─' * 9}─┼─{'─' * 21}─┼─{'─' * 9}─┼─{'─' * 9}─┼─{'─' * 9}")
        for tahap, trigger_n, cap_lama, cap_baru, lf_lama, lf_baru, coll in riwayat:
            transisi = f"{cap_lama:>4} → {cap_baru:<4} (x{cap_baru // cap_lama})"
            print(
                f"  {tahap:>2} │ {trigger_n:>9} │ {transisi:^21} │ "
                f"{lf_lama:>9.4f} │ {lf_baru:>9.4f} │ {coll:>9}"
            )

        # Bar pertumbuhan kapasitas visual.
        cap_max = tabel.capacity
        print("\n  Visualisasi Pertumbuhan Kapasitas:")
        bar_awal = buat_bar(KAPASITAS_AWAL / cap_max, panjang=30)
        print(f"  Awal       : [{bar_awal}] {KAPASITAS_AWAL:>4} slot")
        for tahap, _n, _lama, cap_baru, _lfl, _lfb, _c in riwayat:
            bar_tahap = buat_bar(cap_baru / cap_max, panjang=30)
            print(f"  Resize #{tahap:<2} : [{bar_tahap}] {cap_baru:>4} slot")

    # Fungsi: Mencetak distribusi panjang rantai bucket.
    def _cetak_distribusi_rantai(self, tabel: HashTable) -> None:
        distribusi = tabel.get_chain_distribution()
        if not distribusi:
            return
        total_bucket = tabel.capacity
        max_count = max(count for _, count in distribusi)

        print("\n  Distribusi Panjang Rantai (Chain Length) per Bucket:")
        print(f"  {'Panjang':>7} │ {'Jumlah Bucket':>13} │ {'Persen':>6} │ Grafik")
        print(f"  {'─' * 7}─┼─{'─' * 13}─┼─{'─' * 6}─┼─{'─' * 24}")
        for length, count in distribusi:
            persen = (count / total_bucket) * 100
            bar = buat_bar(count / max_count, panjang=24, isi="■", kosong=" ")
            label_len = "Kosong" if length == 0 else f"{length} node"
            print(f"  {label_len:>7} │ {count:>13} │ {persen:>5.1f}% │ {bar}")

    # Fungsi: Membangkitkan dataset dummy lalu menyimpannya ke CSV.
    def _generate_csv(self) -> None:
        self._judul_section("Generate Dataset CSV")
        generator = PaketGenerator(seed=42)
        dataset = generator.generate_dataset(1500)
        generator.simpan_ke_csv(str(self._dataset_path), dataset)
        print(f"  ✔ Berhasil membuat {len(dataset)} data di: {self._dataset_path}")

    # Fungsi: Memuat data CSV ke dalam hash table.
    def _muat_csv_ke_tabel(self) -> None:
        if not self._dataset_path.exists():
            print(f"\n  [!] File {self._dataset_path} belum ada. Jalankan menu 1 terlebih dahulu.")
            return

        data = muat_dari_csv(self._dataset_path)
        self._tabel = HashTable()
        self._resi_gen.reset()
        berhasil = 0
        for paket in data:
            if self._tabel.insert(paket):
                berhasil += 1
        self._resi_gen.sync_from_resi(p.nomor_resi for p in data)

        print(f"\n  ✔ Berhasil memuat {berhasil}/{len(data)} paket ke Hash Table Dinamis.")
        stats = self._tabel.get_stats()
        stats["kapasitas_awal"] = KAPASITAS_AWAL
        self._cetak_stats("Statistik Hash Table Dinamis", stats)
        self._cetak_riwayat_resize(self._tabel, "Ringkasan Penambahan Kapasitas Selama Pemuatan")

    # Fungsi: Mencari paket berdasarkan nomor resi/kata kunci.
    def _cari_paket(self) -> None:
        self._judul_section("Cari Paket")
        resi = input("  Masukkan nomor resi: ")
        try:
            paket = self._tabel.search(resi)
            if paket is None:
                idx = self._tabel.get_bucket_index(resi)
                print(f"  ✖ Paket tidak ditemukan (indeks bucket hash: [{idx:03d}]).")
                return
            idx = self._tabel.get_bucket_index(paket.nomor_resi)
            chain = self._tabel.get_bucket_chain(idx)
            posisi = chain.index(paket.nomor_resi) + 1
        except ValueError as err:
            print(f"  [!] Input tidak valid: {err}")
            return

        print(f"\n  ✔ Paket ditemukan di Bucket [{idx:03d}] (posisi {posisi}/{len(chain)} pada rantai)")
        if len(chain) > 1:
            print("    Rantai bucket : " + " ──▶ ".join(chain) + " ──▶ None  (ada collision)")
        else:
            print(f"    Rantai bucket : {chain[0]} ──▶ None  (tanpa collision)")
        print("  Detail paket:")
        for key, val in paket.to_dict().items():
            if key == "berat" and val is None:
                continue
            print(f"    • {key:<13}: {val}")

    # Fungsi: Menambah paket baru lewat input pengguna.
    def _tambah_paket(self) -> None:
        self._judul_section("Tambah Paket Baru")
        print("  Katalog Barang:")
        daftar = list(KATALOG_BARANG.items())
        for idx, (nama, kode) in enumerate(daftar, start=1):
            print(f"    {idx:>2}. {nama:<15} ({kode})")

        try:
            pilihan = int(input("\n  Pilih nomor barang: ")) - 1
            if not (0 <= pilihan < len(daftar)):
                print("  [!] Pilihan barang tidak valid.")
                return
            nama_barang, kode_barang = daftar[pilihan]
            nomor_resi = self._resi_gen.generate(kode_barang)
            pengirim = input("  Pengirim     : ").strip()
            penerima = input("  Penerima     : ").strip()
            gedung = input("  Gedung tujuan: ").strip()
            status = input(f"  Status {STATUS_VALID}: ").strip()

            paket = Paket(
                nomor_resi=nomor_resi,
                nama_barang=nama_barang,
                pengirim=pengirim,
                penerima=penerima,
                gedung_tujuan=gedung,
                status=status,
            )

            cap_sebelum = self._tabel.capacity
            coll_sebelum = self._tabel.collision_count
            resize_sebelum = self._tabel.resize_count
            idx_sebelum = self._tabel.get_bucket_index(paket.nomor_resi)

            if not self._tabel.insert(paket):
                print("  [!] Gagal menambahkan: nomor resi duplikat.")
                return

            terjadi_collision = self._tabel.collision_count > coll_sebelum
            terjadi_resize = self._tabel.resize_count > resize_sebelum
            idx_sesudah = self._tabel.get_bucket_index(paket.nomor_resi)
            chain = self._tabel.get_bucket_chain(idx_sesudah)
            posisi = chain.index(paket.nomor_resi) + 1
            lebar_idx = max(3, len(str(self._tabel.capacity - 1)))

            self._judul_section("BERHASIL: Paket Baru Telah Ditambahkan")
            print("  Ringkasan Data Paket:")
            print(f"    • Nomor Resi    : {paket.nomor_resi}")
            print(f"    • Nama Barang   : {paket.nama_barang}")
            print(f"    • Pengirim      : {paket.pengirim}")
            print(f"    • Penerima      : {paket.penerima}")
            print(f"    • Gedung Tujuan : {paket.gedung_tujuan}")
            print(f"    • Status        : {paket.status}")

            print("\n  Lokasi Penyimpanan di Hash Table:")
            if terjadi_resize:
                print(
                    f"    • Bucket Awal   : [{idx_sebelum:0{lebar_idx}d}] "
                    "(sebelum rehashing)"
                )
                print(
                    f"    • Bucket Lokasi : [{idx_sesudah:0{lebar_idx}d}] "
                    "(lokasi akhir setelah rehashing)"
                )
            else:
                print(
                    f"    • Bucket Lokasi : [{idx_sesudah:0{lebar_idx}d}] "
                    f"(dari {self._tabel.capacity} bucket)"
                )
            print(
                f"    • Posisi Node   : posisi {posisi}/{len(chain)} pada rantai bucket"
            )
            rantai_tampil = [
                f"{resi} [BARU]" if resi == paket.nomor_resi else resi
                for resi in chain
            ]
            print(
                "    • Rantai Bucket : "
                + " ──▶ ".join(rantai_tampil)
                + " ──▶ None"
            )

            print("\n  Info Hash Table:")
            if terjadi_collision:
                print(
                    f"    • Collision     : YA (bucket [{idx_sebelum:0{lebar_idx}d}] "
                    "sudah terisi, ditambahkan ke Linked List)"
                )
            else:
                print("    • Collision     : TIDAK (slot bucket kosong)")

            if terjadi_resize:
                print(
                    f"    • Resize        : YA! Kapasitas {cap_sebelum} → "
                    f"{self._tabel.capacity} (x{self._tabel.capacity // cap_sebelum})"
                )
            else:
                print("    • Resize        : TIDAK")
            print(
                f"    • Load Factor   : {self._tabel.get_load_factor():.4f} "
                f"(resize aktif saat α > 0.80)"
            )
            input("\n  Tekan Enter untuk kembali ke menu...")
        except (ValueError, TypeError) as err:
            print(f"  [!] Gagal menambahkan paket: {err}")

    # Fungsi: Mengubah status paket.
    def _update_status(self) -> None:
        self._judul_section("Update Status Paket")
        resi = input("  Masukkan nomor resi: ")
        status_baru = input(f"  Status baru {STATUS_VALID}: ").strip()
        try:
            if self._tabel.update_status(resi, status_baru):
                print("  ✔ Status paket berhasil diperbarui.")
            else:
                print("  ✖ Paket tidak ditemukan.")
        except ValueError as err:
            print(f"  [!] Gagal memperbarui status: {err}")

    # Fungsi: Menghapus paket dari tabel.
    def _hapus_paket(self) -> None:
        self._judul_section("Hapus Paket")
        if self._tabel.size == 0:
            print("  Hash Table masih kosong. Belum ada paket yang bisa dihapus.")
            return

        keyword = input(
            "  Cari resi / nama barang / penerima / gedung\n"
            "  (kosongkan & Enter untuk lihat daftar): "
        ).strip()

        kandidat: List[Paket] = []
        if keyword:
            try:
                paket_tepat = self._tabel.search(keyword)
                if paket_tepat is not None:
                    kandidat = [paket_tepat]
            except ValueError:
                pass

        if not kandidat:
            kandidat = self._tabel.search_by_keyword(keyword, limit=15)

        if not kandidat:
            print("  ✖ Tidak ada paket yang cocok dengan kata kunci tersebut.")
            return

        print(
            f"\n  {'No':>2} │ {'Nomor Resi':<16} │ {'Nama Barang':<14} │ "
            f"{'Penerima':<15} │ {'Gedung':<10} │ Status"
        )
        print(
            f"  {'─' * 2}─┼─{'─' * 16}─┼─{'─' * 14}─┼─"
            f"{'─' * 15}─┼─{'─' * 10}─┼─{'─' * 16}"
        )
        for no, paket in enumerate(kandidat, start=1):
            print(
                f"  {no:>2} │ {paket.nomor_resi:<16} │ {paket.nama_barang[:14]:<14} │ "
                f"{paket.penerima[:15]:<15} │ {paket.gedung_tujuan[:10]:<10} │ {paket.status}"
            )
        if len(kandidat) == 15 and self._tabel.size > 15:
            print("  (Menampilkan hingga 15 paket pertama. Ketik kata kunci untuk mempersempit.)")

        raw_pilih = input("\n  Pilih nomor paket yang ingin dihapus (0 untuk batal): ").strip()
        if not raw_pilih or raw_pilih == "0":
            print("  Penghapusan dibatalkan.")
            return

        try:
            nomor_pilih = int(raw_pilih)
        except ValueError:
            print("  [!] Input harus berupa angka nomor urut.")
            return

        if not (1 <= nomor_pilih <= len(kandidat)):
            print("  [!] Nomor urut tidak valid.")
            return

        paket_terpilih = kandidat[nomor_pilih - 1]
        konfirmasi = input(
            f"  Hapus {paket_terpilih.nomor_resi} "
            f"({paket_terpilih.nama_barang} - {paket_terpilih.penerima})? (y/n): "
        ).strip().lower()
        if konfirmasi not in ("y", "ya"):
            print("  Penghapusan dibatalkan.")
            return

        if self._tabel.delete(paket_terpilih.nomor_resi):
            print(f"  ✔ Paket {paket_terpilih.nomor_resi} berhasil dihapus dari rantai bucket.")
        else:
            print("  ✖ Paket tidak ditemukan.")

    # Fungsi: Menampilkan statistik hash table.
    def _tampilkan_statistik(self) -> None:
        stats = self._tabel.get_stats()
        self._cetak_stats("Statistik Hash Table Saat Ini", stats)
        self._cetak_distribusi_rantai(self._tabel)

        raw = input("\n  Tampilkan berapa bucket awal? (Enter = 15): ").strip()
        limit = 15
        if raw:
            try:
                limit = max(1, int(raw))
            except ValueError:
                print("  [!] Input bukan angka, menampilkan 15 bucket awal.")

        self._judul_section(f"Peta {min(limit, self._tabel.capacity)} Bucket Pertama")
        print(self._tabel.display_bucket_summary(limit=limit))

    # Fungsi: Menampilkan bucket yang mengalami collision.
    def _lihat_collision(self) -> None:
        self._judul_section("Visualisasi Collision (Separate Chaining)")
        if self._tabel.size == 0:
            print("  Hash Table masih kosong. Muat data (menu 2) atau tambah paket (menu 4).")
            return

        collision_buckets = self._tabel.get_collision_buckets(limit=10)
        print(f"  Total event collision (saat insert) : {self._tabel.collision_count}")
        if not collision_buckets:
            print("  Saat ini tidak ada bucket dengan lebih dari 1 node (semua tersebar rata).")
            return

        print("  Menampilkan hingga 10 bucket dengan rantai terpanjang saat ini:\n")
        for idx, panjang, keys in collision_buckets:
            rantai = " ──▶ ".join(keys) + " ──▶ None"
            print(f"  Bucket [{idx:04d}] ({panjang} node) : {rantai}")

        print(
            "\n  Catatan: Setiap panah '──▶' menunjukkan pointer `next` pada "
            "Singly Linked List\n  yang menangani collision tanpa mengganggu bucket lain."
        )

    # Fungsi: Menampilkan riwayat resize.
    def _lihat_riwayat_resize(self) -> None:
        self._cetak_riwayat_resize(self._tabel)

    # Fungsi: Menjalankan dan menampilkan benchmark performa.
    def _jalankan_benchmark(self) -> None:
        if not self._dataset_path.exists():
            print(f"\n  [!] File {self._dataset_path} belum ada. Jalankan menu 1 terlebih dahulu.")
            return

        data = muat_dari_csv(self._dataset_path)
        hasil = BenchmarkRunner(data).jalankan_semua()
        statis = hasil["statis"]
        dinamis = hasil["dinamis"]

        self._judul_section("Perbandingan Performa: Statis vs Dinamis (1.500 Paket)")
        print(f"  {'Metrik':<24} │ {'Statis (Tanpa Resize)':>21} │ {'Dinamis (Auto Resize)':>21}")
        print(f"  {'─' * 24}─┼─{'─' * 21}─┼─{'─' * 21}")
        print(f"  {'Kapasitas Awal':<24} │ {statis['kapasitas_awal']:>21} │ {dinamis['kapasitas_awal']:>21}")
        print(f"  {'Kapasitas Akhir':<24} │ {statis['capacity']:>21} │ {dinamis['capacity']:>21}")
        print(f"  {'Jumlah Resize':<24} │ {statis['resize_count']:>21} │ {dinamis['resize_count']:>21}")
        print(f"  {'Load Factor Akhir (α)':<24} │ {statis['load_factor']:>21.4f} │ {dinamis['load_factor']:>21.4f}")
        print(f"  {'Total Collision':<24} │ {statis['collision_count']:>21} │ {dinamis['collision_count']:>21}")
        print(f"  {'Max Chain Length':<24} │ {statis['max_chain_length']:>21} │ {dinamis['max_chain_length']:>21}")
        print(
            f"  {'Avg Search (us/paket)':<24} │ {statis['avg_search_us']:>21.4f} │ "
            f"{dinamis['avg_search_us']:>21.4f}"
        )

        # Ringkasan percepatan pencarian.
        s_us = float(statis["avg_search_us"])
        d_us = float(dinamis["avg_search_us"])
        if d_us > 0:
            rasio = s_us / d_us
            print(f"\n  Kesimpulan: Hash Table Dinamis ~{rasio:.2f}x lebih cepat saat pencarian.")
        print(
            f"  Dengan auto-resize (x{FAKTOR_RESIZE} tiap α > 0.80), panjang rantai tetap pendek\n"
            "  sehingga waktu pencarian tetap mendekati O(1)."
        )

    # Fungsi: Loop utama menu CLI.
    def run(self) -> None:
        while True:
            self._cetak_menu()
            pilihan = input("  Pilih menu (0-10): ").strip()

            if pilihan == "1":
                self._generate_csv()
            elif pilihan == "2":
                self._muat_csv_ke_tabel()
            elif pilihan == "3":
                self._cari_paket()
            elif pilihan == "4":
                self._tambah_paket()
            elif pilihan == "5":
                self._update_status()
            elif pilihan == "6":
                self._hapus_paket()
            elif pilihan == "7":
                self._tampilkan_statistik()
            elif pilihan == "8":
                self._lihat_collision()
            elif pilihan == "9":
                self._lihat_riwayat_resize()
            elif pilihan == "10":
                self._jalankan_benchmark()
            elif pilihan == "0":
                print("\n  Terima kasih telah menggunakan CampusLogix Modul A!\n")
                break
            else:
                print("  [!] Menu tidak dikenal. Silakan pilih angka 0 sampai 10.")


if __name__ == "__main__":
    CampusLogixCLI().run()
