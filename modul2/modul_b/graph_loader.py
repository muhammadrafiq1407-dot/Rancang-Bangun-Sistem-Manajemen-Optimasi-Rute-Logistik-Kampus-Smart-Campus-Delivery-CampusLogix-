"""Loader data peta kampus (16 vertex & 22 edge) untuk Modul B CampusLogix."""

from __future__ import annotations

import csv
from pathlib import Path

from modul_b.graph import CampusGraph

POS_UTAMA: str = "Gerbang"

DEFAULT_VERTICES: list[str] = [
    "Gerbang",
    "Rektor",
    "Perpus",
    "G. Dekom",
    "G. Fekonsos",
    "G. FEIS",
    "G. Psikolog",
    "Lap. Voly",
    "R. Hantu",
    "G. Fashum",
    "GB FST",
    "Mesjid",
    "Lab",
    "IC",
    "G. Tarbiyah",
    "Kedai Gopal",
]

DEFAULT_EDGES: list[tuple[str, str, int]] = [
    ("Gerbang", "G. Dekom", 350),
    ("Gerbang", "Rektor", 100),
    ("Gerbang", "Lab", 300),
    ("Rektor", "Perpus", 150),
    ("Rektor", "Mesjid", 220),
    ("Perpus", "Mesjid", 100),
    ("G. Dekom", "G. Fekonsos", 80),
    ("G. Dekom", "Mesjid", 150),
    ("G. Fekonsos", "G. FEIS", 80),
    ("G. FEIS", "G. Psikolog", 90),
    ("G. Psikolog", "Lap. Voly", 100),
    ("Lap. Voly", "R. Hantu", 70),
    ("R. Hantu", "G. Tarbiyah", 150),
    ("R. Hantu", "G. Fashum", 90),
    ("G. Fashum", "GB FST", 200),
    ("G. Fashum", "G. Tarbiyah", 100),
    ("Mesjid", "Lab", 90),
    ("Mesjid", "G. Tarbiyah", 200),
    ("Lab", "IC", 80),
    ("IC", "G. Tarbiyah", 150),
    ("G. Tarbiyah", "Kedai Gopal", 80),
    ("Kedai Gopal", "GB FST", 120),
]


class GraphLoader:
    """Kelas utilitas untuk membangun objek CampusGraph dari data default atau CSV."""

    @staticmethod
    def build_default_campus_graph() -> CampusGraph:
        """Membangun graf peta kampus standar (16 vertex, 22 edge tak berarah).

        Returns:
            Objek CampusGraph yang sudah terisi seluruh gedung dan jalurnya.
        """
        graph = CampusGraph(directed=False)
        for vertex in DEFAULT_VERTICES:
            graph.add_vertex(vertex)
        for src, dst, weight in DEFAULT_EDGES:
            graph.add_edge(src, dst, weight)
        return graph

    @staticmethod
    def load_from_csv(path: str) -> CampusGraph:
        """Memuat graf tak berarah dari file CSV edge berbobot.

        Format kolom CSV yang didukung:
        - ``src,dst,weight``
        - ``asal,tujuan,bobot``

        Args:
            path: Lokasi file CSV edge graf kampus.

        Returns:
            Objek CampusGraph hasil pemuatan dari CSV.

        Raises:
            FileNotFoundError: Jika file CSV tidak ditemukan.
            ValueError: Jika header CSV tidak sesuai atau nilai bobot tidak valid.
        """
        csv_path = Path(path)
        if not csv_path.exists():
            raise FileNotFoundError(f"File CSV graf tidak ditemukan: {path}")

        graph = CampusGraph(directed=False)
        with csv_path.open(mode="r", encoding="utf-8", newline="") as file:
            reader = csv.DictReader(file)
            fieldnames = reader.fieldnames or []

            if {"src", "dst", "weight"}.issubset(fieldnames):
                src_col, dst_col, weight_col = "src", "dst", "weight"
            elif {"asal", "tujuan", "bobot"}.issubset(fieldnames):
                src_col, dst_col, weight_col = "asal", "tujuan", "bobot"
            else:
                raise ValueError(
                    "Header CSV harus memuat kolom (src, dst, weight) "
                    "atau (asal, tujuan, bobot)."
                )

            for row_num, row in enumerate(reader, start=2):
                src = (row.get(src_col) or "").strip()
                dst = (row.get(dst_col) or "").strip()
                weight_raw = (row.get(weight_col) or "").strip()

                if not src or not dst:
                    raise ValueError(f"Baris {row_num}: nama gedung tidak boleh kosong.")
                try:
                    weight = int(weight_raw)
                except ValueError as exc:
                    raise ValueError(
                        f"Baris {row_num}: bobot jarak bukan bilangan bulat ({weight_raw})."
                    ) from exc

                graph.add_vertex(src)
                graph.add_vertex(dst)
                graph.add_edge(src, dst, weight)

        return graph
