"""Paket Modul C CampusLogix: Integrasi Sistem & Analisis Komputasi.

Modul ini mengimpor kelas dari Modul 1 (modul_a) dan Modul 2 (modul_b)
secara read-only tanpa mengubah atau menambahkan file di folder keduanya.
"""

import sys
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
_MODUL1_PATH = _PROJECT_ROOT / "modul1"
_MODUL2_PATH = _PROJECT_ROOT / "modul2"

for _path in (_MODUL1_PATH, _MODUL2_PATH):
    _path_str = str(_path)
    if _path.exists() and _path_str not in sys.path:
        sys.path.insert(0, _path_str)

from modul_c.models import LogEntry, map_gedung_placeholder
from modul_c.system import CampusLogixSystem

__all__ = [
    "LogEntry",
    "CampusLogixSystem",
    "map_gedung_placeholder",
]
