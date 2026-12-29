"""Entry point GUI modern untuk CampusLogix — Modul 3."""

from __future__ import annotations

import sys
import tkinter as tk
from pathlib import Path

_MODUL3_DIR = Path(__file__).resolve().parent
_PROJECT_ROOT = _MODUL3_DIR.parent

for _p in (_MODUL3_DIR, _PROJECT_ROOT / "modul1", _PROJECT_ROOT / "modul2"):
    _ps = str(_p)
    if _p.exists() and _ps not in sys.path:
        sys.path.insert(0, _ps)

from gui.app import CampusLogixGUI


# Fungsi: Titik masuk utama untuk menjalankan aplikasi GUI.
def main() -> None:
    root = tk.Tk()
    # Improve DPI sharpness on Windows when supported
    try:
        import ctypes

        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass

    CampusLogixGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
