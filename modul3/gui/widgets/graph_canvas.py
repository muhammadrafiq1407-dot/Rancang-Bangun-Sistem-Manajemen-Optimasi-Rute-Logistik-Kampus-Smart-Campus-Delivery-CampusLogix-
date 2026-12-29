from __future__ import annotations

import tkinter as tk
from typing import Optional

from modul_b.graph import CampusGraph
from modul_b.visualizer import NODE_POSITIONS

from gui.theme import (
    ACCENT_AMBER,
    ACCENT_EMERALD,
    ACCENT_PINK,
    ACCENT_VIOLET,
    BG_SURFACE,
    BORDER,
    FONT_FAMILY,
    FONT_SMALL,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    WEIGHT_GRADIENT,
    GradientStrip,
    darken,
    lighten,
    weight_color,
)

CANVAS_BG = "#FCFBFF"
GRID_COLOR = "#F1EEFB"
NODE_START = ACCENT_EMERALD
NODE_PATH = ACCENT_VIOLET
NODE_GOAL = ACCENT_PINK
NODE_VISIT = "#EDE9FE"


# Fungsi: Widget canvas interaktif untuk menampilkan peta graf kampus.
class CampusGraphCanvas(tk.Frame):
    """Kanvas graf kampus 16 vertex — bobot (jarak) tiap edge diwarnai gradasi."""

    # Fungsi: Menginisialisasi canvas peta graf dan legendanya.
    def __init__(self, parent: tk.Widget, height: int = 320, **kwargs) -> None:
        super().__init__(
            parent,
            bg=BG_SURFACE,
            highlightbackground=BORDER,
            highlightthickness=1,
            **kwargs,
        )
        self._graph: Optional[CampusGraph] = None
        self._highlight_path: list[str] = []
        self._visit_order: list[str] = []
        self._pos_utama: str = "Gerbang"

        self._canvas = tk.Canvas(self, bg=CANVAS_BG, highlightthickness=0, height=height)
        self._canvas.pack(fill="both", expand=True)
        self._canvas.bind("<Configure>", lambda _e: self.redraw())

        # Legenda node
        legend = tk.Frame(self, bg="#F8F6FF", padx=10, pady=5)
        legend.pack(fill="x")
        self._add_legend_item(legend, NODE_START, "Pos Utama / Mulai")
        self._add_legend_item(legend, NODE_PATH, "Jalur / Transit")
        self._add_legend_item(legend, NODE_GOAL, "Tujuan Akhir")
        self._add_legend_item(legend, "#C4B5FD", "Dikunjungi DFS")

        # Legenda gradasi bobot jarak
        wlegend = tk.Frame(self, bg="#F8F6FF", padx=10)
        wlegend.pack(fill="x", pady=(0, 6))
        tk.Label(
            wlegend, text="Bobot Jarak:", bg="#F8F6FF", fg=TEXT_PRIMARY, font=(FONT_FAMILY, 9, "bold")
        ).pack(side="left", padx=(0, 6))
        self._lbl_wmin = tk.Label(wlegend, text="— m", bg="#F8F6FF", fg=darken(WEIGHT_GRADIENT[0], 0.3), font=FONT_SMALL)
        self._lbl_wmin.pack(side="left", padx=(0, 6))
        strip_wrap = tk.Frame(wlegend, bg="#F8F6FF")
        strip_wrap.pack(side="left", fill="x", expand=True)
        GradientStrip(strip_wrap, WEIGHT_GRADIENT, height=10, bg="#F8F6FF").pack(fill="x", pady=4)
        self._lbl_wmax = tk.Label(wlegend, text="— m", bg="#F8F6FF", fg=darken(WEIGHT_GRADIENT[-1], 0.3), font=FONT_SMALL)
        self._lbl_wmax.pack(side="left", padx=(6, 0))
        tk.Label(
            wlegend, text="dekat → jauh", bg="#F8F6FF", fg=TEXT_SECONDARY, font=FONT_SMALL
        ).pack(side="left", padx=(6, 2))

    # Fungsi: Menambahkan satu item warna dan label pada legenda.
    def _add_legend_item(self, parent: tk.Widget, color: str, label: str) -> None:
        item = tk.Frame(parent, bg="#F8F6FF")
        item.pack(side="left", padx=(0, 14))
        dot = tk.Canvas(item, width=12, height=12, bg="#F8F6FF", highlightthickness=0)
        dot.pack(side="left", padx=(0, 4))
        dot.create_oval(1, 1, 11, 11, fill=color, outline=darken(color, 0.2))
        tk.Label(item, text=label, bg="#F8F6FF", fg=TEXT_SECONDARY, font=FONT_SMALL).pack(side="left")

    # Fungsi: Menyetel data graf, rute sorotan, dan status keterjangkauan.
    def set_data(
        self,
        graph: CampusGraph,
        highlight_path: Optional[list[str]] = None,
        visit_order: Optional[list[str]] = None,
        pos_utama: str = "Gerbang",
    ) -> None:
        self._graph = graph
        self._highlight_path = list(highlight_path) if highlight_path else []
        self._visit_order = list(visit_order) if visit_order else []
        self._pos_utama = pos_utama
        self.redraw()

    # Fungsi: Menghapus sorotan rute pada peta graf.
    def clear_highlight(self) -> None:
        self._highlight_path = []
        self._visit_order = []
        self.redraw()

    # Fungsi: Mengambil daftar sisi unik beserta bobot dari graf.
    def _extract_edges(self) -> list[tuple[str, str, int]]:
        if self._graph is None:
            return []
        seen: set[tuple[str, str]] = set()
        edges: list[tuple[str, str, int]] = []
        for src in self._graph.vertices:
            for dst, weight in self._graph.get_neighbors(src):
                key = (src, dst) if src <= dst else (dst, src)
                if not self._graph.directed and key in seen:
                    continue
                seen.add(key)
                edges.append((src, dst, weight))
        return edges

    # Fungsi: Menggambar ulang simpul, sisi, dan label pada peta graf.
    def redraw(self) -> None:
        c = self._canvas
        c.delete("all")
        if self._graph is None:
            return

        w = max(c.winfo_width(), 320)
        h = max(c.winfo_height(), 220)

        # Grid titik halus sebagai latar
        for gx in range(0, w, 28):
            for gy in range(0, h, 28):
                c.create_rectangle(gx, gy, gx + 1, gy + 1, fill=GRID_COLOR, outline="")

        xs = [pos[0] for pos in NODE_POSITIONS.values()]
        ys = [pos[1] for pos in NODE_POSITIONS.values()]
        min_x, max_x = min(xs), max(xs)
        min_y, max_y = min(ys), max(ys)
        span_x = max(max_x - min_x, 1)
        span_y = max(max_y - min_y, 1)

        pad_x = 60
        pad_y = 40
        scale = min((w - 2 * pad_x) / span_x, (h - 2 * pad_y) / span_y)
        offset_x = (w - span_x * scale) / 2 - min_x * scale
        offset_y = (h - span_y * scale) / 2 - min_y * scale

        # Fungsi: Mengubah koordinat relatif simpul menjadi piksel canvas.
        def to_xy(name: str) -> tuple[float, float]:
            bx, by = NODE_POSITIONS.get(name, (500, 300))
            return bx * scale + offset_x, by * scale + offset_y

        active_edges: set[tuple[str, str]] = set()
        if len(self._highlight_path) >= 2:
            for i in range(len(self._highlight_path) - 1):
                u, v = self._highlight_path[i], self._highlight_path[i + 1]
                active_edges.add((u, v) if u <= v else (v, u))
        has_focus = bool(active_edges)

        edges = self._extract_edges()
        weights = [wt for _, _, wt in edges] or [0]
        wmin, wmax = min(weights), max(weights)
        self._lbl_wmin.configure(text=f"{wmin} m")
        self._lbl_wmax.configure(text=f"{wmax} m")

        # Gambar edge non-aktif dulu, lalu edge aktif di atasnya
        labels: list[tuple[float, float, int, str, bool]] = []
        ordered = sorted(edges, key=lambda e: ((e[0], e[1]) if e[0] <= e[1] else (e[1], e[0])) in active_edges)
        for src, dst, weight in ordered:
            x1, y1 = to_xy(src)
            x2, y2 = to_xy(dst)
            key = (src, dst) if src <= dst else (dst, src)
            is_active = key in active_edges
            color = weight_color(weight, wmin, wmax)

            if is_active:
                c.create_line(x1, y1, x2, y2, fill=lighten(color, 0.6), width=11, capstyle="round")
                c.create_line(x1, y1, x2, y2, fill=color, width=5, capstyle="round")
            elif has_focus:
                c.create_line(x1, y1, x2, y2, fill=lighten(color, 0.7), width=2, capstyle="round")
            else:
                c.create_line(x1, y1, x2, y2, fill=lighten(color, 0.25), width=3, capstyle="round")
            labels.append(((x1 + x2) / 2, (y1 + y2) / 2, weight, color, is_active))

        # Label bobot berwarna (pill)
        for mx, my, weight, color, is_active in labels:
            faded = has_focus and not is_active
            text = f"{weight} m"
            half = 4 + len(text) * 3.2
            if is_active:
                fill, outline, fg = color, darken(color, 0.25), "#FFFFFF"
            elif faded:
                fill, outline, fg = "#FFFFFF", lighten(color, 0.6), lighten(darken(color, 0.3), 0.35)
            else:
                fill, outline, fg = lighten(color, 0.85), color, darken(color, 0.4)
            c.create_rectangle(mx - half, my - 8, mx + half, my + 8, fill=fill, outline=outline, width=1)
            c.create_text(
                mx, my, text=text, fill=fg, font=(FONT_FAMILY, 7, "bold")
            )

        # Node
        path_set = set(self._highlight_path)
        goal_node = self._highlight_path[-1] if len(self._highlight_path) >= 2 else None
        start_node = self._highlight_path[0] if self._highlight_path else self._pos_utama
        visit_index = {name: i + 1 for i, name in enumerate(self._visit_order)}
        n_visit = max(len(self._visit_order), 1)

        radius = max(12, min(17, int(14 * min(w / 900, h / 420) + 7)))

        for name in self._graph.vertices:
            x, y = to_xy(name)
            is_goal = name == goal_node
            is_start = name == start_node and (name in path_set or name in visit_index or not path_set)
            in_path = name in path_set
            in_visit = name in visit_index

            if is_goal:
                fill, outline, text_col, lw = NODE_GOAL, darken(NODE_GOAL, 0.25), "#FFFFFF", 2
            elif is_start:
                fill, outline, text_col, lw = NODE_START, darken(NODE_START, 0.25), "#FFFFFF", 2
            elif in_path:
                fill, outline, text_col, lw = NODE_PATH, darken(NODE_PATH, 0.25), "#FFFFFF", 2
            elif in_visit:
                # Gradasi urutan kunjungan DFS: violet muda → fuchsia
                t = (visit_index[name] - 1) / n_visit
                base = weight_color(t, 0, 1)
                fill, outline, text_col, lw = lighten(base, 0.55), base, darken(base, 0.45), 2
            else:
                fill, outline, text_col, lw = BG_SURFACE, "#A5A1C9", TEXT_PRIMARY, 1.5

            if is_goal or is_start or in_path:
                c.create_oval(
                    x - radius - 5, y - radius - 5, x + radius + 5, y + radius + 5,
                    fill=lighten(fill, 0.75), outline="",
                )

            c.create_oval(x - radius, y - radius, x + radius, y + radius, fill=fill, outline=outline, width=lw)

            badge = ""
            if in_visit:
                badge = str(visit_index[name])
            elif is_start and not goal_node:
                badge = "P"
            elif is_start:
                badge = "S"
            elif is_goal:
                badge = "G"
            elif in_path:
                badge = str(self._highlight_path.index(name))
            if badge:
                c.create_text(x, y, text=badge, fill=text_col, font=(FONT_FAMILY, 9, "bold"))

            emphasized = in_path or is_start or is_goal
            label_y = y + radius + 12
            label_font = (FONT_FAMILY, 8, "bold" if emphasized else "normal")
            # Latar putih di bawah nama agar mudah dibaca
            tw = len(name) * 3.4 + 6
            c.create_rectangle(
                x - tw, label_y - 8, x + tw, label_y + 8,
                fill="#FFFFFF" if not emphasized else lighten(fill, 0.85),
                outline="" if not emphasized else lighten(fill, 0.4),
            )
            c.create_text(
                x, label_y, text=name,
                fill=darken(fill, 0.35) if emphasized else TEXT_SECONDARY,
                font=label_font,
            )
