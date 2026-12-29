from __future__ import annotations

import tkinter as tk

from gui.theme import (
    BG_SUBTLE,
    BG_SURFACE,
    DANGER,
    FONT_FAMILY,
    FONT_SMALL,
    TEXT_MUTED,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    WEIGHT_GRADIENT,
    darken,
    gradient_color,
    lighten,
)

GAUGE_STOPS = ("#10B981", "#06B6D4", "#6366F1", "#A855F7", "#EC4899", "#F43F5E")


# Fungsi: Widget gauge visual untuk load factor hash table.
class LoadFactorGauge(tk.Canvas):
    """Gauge horizontal load factor HashTable dengan isian gradasi."""

    # Fungsi: Menginisialisasi widget grafik.
    def __init__(self, parent: tk.Widget, height: int = 58, **kwargs) -> None:
        super().__init__(parent, bg=BG_SURFACE, highlightthickness=0, height=height, **kwargs)
        self._alpha: float = 0.0
        self._threshold: float = 0.80
        self.bind("<Configure>", lambda _e: self.redraw())

    # Fungsi: Memperbarui nilai load factor dan batas ambang resize.
    def set_value(self, alpha: float, threshold: float = 0.80) -> None:
        self._alpha = max(0.0, float(alpha))
        self._threshold = max(0.1, float(threshold))
        self.redraw()

    # Fungsi: Menggambar ulang grafik pada canvas.
    def redraw(self) -> None:
        self.delete("all")
        w = max(self.winfo_width(), 200)
        pad = 12
        bar_w = w - 2 * pad
        bar_y1, bar_y2 = 22, 38

        current = gradient_color(GAUGE_STOPS, min(self._alpha, 1.0))
        self.create_text(
            pad, 11, text=f"Load Factor (α) = {self._alpha:.4f}", anchor="w",
            fill=darken(current, 0.3), font=(FONT_FAMILY, 10, "bold"),
        )
        self.create_text(
            w - pad, 11, text=f"Ambang Rehash: {self._threshold:.2f}", anchor="e",
            fill=TEXT_MUTED, font=FONT_SMALL,
        )

        self.create_rectangle(pad, bar_y1, pad + bar_w, bar_y2, fill=BG_SUBTLE, outline="#DDD6FE")

        ratio = min(self._alpha, 1.0)
        fill_w = int(bar_w * ratio)
        step = 2
        for x in range(0, fill_w, step):
            color = gradient_color(GAUGE_STOPS, x / max(bar_w, 1))
            self.create_rectangle(pad + x, bar_y1 + 1, pad + x + step, bar_y2 - 1, fill=color, outline="")

        tx = pad + bar_w * min(self._threshold, 1.0)
        self.create_line(tx, bar_y1 - 5, tx, bar_y2 + 5, fill=DANGER, width=2, dash=(4, 2))
        self.create_text(tx, bar_y2 + 9, text="ambang", fill=DANGER, font=(FONT_FAMILY, 7, "bold"))


# Fungsi: Widget diagram batang distribusi panjang rantai bucket.
class ChainDistributionChart(tk.Canvas):
    """Diagram batang distribusi panjang rantai bucket — warna batang gradasi."""

    # Fungsi: Menginisialisasi widget grafik.
    def __init__(self, parent: tk.Widget, height: int = 190, **kwargs) -> None:
        super().__init__(parent, bg=BG_SURFACE, highlightthickness=0, height=height, **kwargs)
        self._data: list[tuple[int, int]] = []
        self.bind("<Configure>", lambda _e: self.redraw())

    # Fungsi: Memperbarui data distribusi panjang rantai.
    def set_distribution(self, distribution: dict[int, int]) -> None:
        self._data = sorted(distribution.items(), key=lambda x: x[0])
        self.redraw()

    # Fungsi: Menggambar ulang grafik pada canvas.
    def redraw(self) -> None:
        self.delete("all")
        w = max(self.winfo_width(), 240)
        h = max(self.winfo_height(), 150)

        if not self._data:
            self.create_text(
                w / 2, h / 2, text="Belum ada data distribusi rantai.", fill=TEXT_MUTED, font=(FONT_FAMILY, 10)
            )
            return

        pad_left, pad_right, pad_top, pad_bottom = 46, 18, 26, 36
        plot_w = max(w - pad_left - pad_right, 80)
        plot_h = max(h - pad_top - pad_bottom, 60)

        max_count = max(count for _, count in self._data) or 1
        max_len = max(length for length, _ in self._data) or 1
        n = len(self._data)
        slot_w = plot_w / n
        bar_w = max(16, min(52, slot_w * 0.62))

        for frac in (0.25, 0.5, 0.75, 1.0):
            gy = pad_top + plot_h - plot_h * frac
            self.create_line(pad_left, gy, pad_left + plot_w, gy, fill="#F1EEFB", dash=(3, 3))
            self.create_text(
                pad_left - 6, gy, text=str(int(max_count * frac)), anchor="e", fill=TEXT_MUTED, font=FONT_SMALL
            )
        self.create_line(pad_left, pad_top + plot_h, pad_left + plot_w, pad_top + plot_h, fill="#C4B5FD", width=2)

        for i, (length, count) in enumerate(self._data):
            cx = pad_left + slot_w * i + slot_w / 2
            bh = (count / max_count) * plot_h
            y1 = pad_top + plot_h - bh
            y2 = pad_top + plot_h
            if length == 0:
                color = "#CBD5E1"
            else:
                color = gradient_color(WEIGHT_GRADIENT, (length - 1) / max(max_len - 1, 1))

            # Batang dengan efek gradasi vertikal (atas lebih terang)
            segments = max(int(bh // 3), 1)
            for s in range(segments):
                sy1 = y1 + s * (bh / segments)
                sy2 = y1 + (s + 1) * (bh / segments) + 1
                shade = lighten(color, 0.35 * (1 - s / segments))
                self.create_rectangle(cx - bar_w / 2, sy1, cx + bar_w / 2, sy2, fill=shade, outline="")
            self.create_rectangle(cx - bar_w / 2, y1, cx + bar_w / 2, y2, outline=darken(color, 0.15))

            self.create_text(cx, y1 - 9, text=str(count), fill=darken(color, 0.35), font=(FONT_FAMILY, 9, "bold"))
            self.create_text(cx, y2 + 15, text=f"{length} node", fill=TEXT_SECONDARY, font=FONT_SMALL)
