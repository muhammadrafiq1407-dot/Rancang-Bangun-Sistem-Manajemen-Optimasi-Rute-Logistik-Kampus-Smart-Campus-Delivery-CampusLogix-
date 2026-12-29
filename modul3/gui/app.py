from __future__ import annotations

import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk
from typing import Callable, Optional

from modul_a.hash_table import AMBANG_LOAD_FACTOR, FAKTOR_RESIZE, KAPASITAS_AWAL
from modul_c.system import CampusLogixSystem

from gui.theme import (
    ACCENT_AMBER,
    ACCENT_CYAN,
    ACCENT_EMERALD,
    ACCENT_FUCHSIA,
    ACCENT_INDIGO,
    ACCENT_ORANGE,
    ACCENT_PINK,
    ACCENT_ROSE,
    ACCENT_SKY,
    ACCENT_TEAL,
    ACCENT_VIOLET,
    BERAT_KATEGORI,
    HEADER_GRADIENT,
    WEIGHT_GRADIENT,
    GradientStrip,
    berat_kategori,
    berat_range_text,
    darken,
    gradient_color,
    lighten,
    BG_APP,
    BG_HEADER,
    BG_SUBTLE,
    BG_SURFACE,
    BORDER,
    DANGER,
    DANGER_BG,
    FONT_BODY,
    FONT_BODY_BOLD,
    FONT_BTN,
    FONT_CARD_TITLE,
    FONT_FAMILY,
    FONT_LABEL,
    FONT_MONO_BODY,
    FONT_MONO_SMALL,
    FONT_SECTION,
    FONT_SMALL,
    FONT_SUBTITLE,
    FONT_TITLE,
    PRIMARY,
    PRIMARY_LIGHT,
    SUCCESS,
    SUCCESS_BG,
    TEXT_MUTED,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    WARNING,
    WARNING_BG,
    Card,
    HoverButton,
    KpiCard,
    ToastBanner,
    apply_theme,
    configure_treeview_tags,
)
from gui.widgets.charts import ChainDistributionChart, LoadFactorGauge
from gui.widgets.graph_canvas import CampusGraphCanvas

_MODUL3_DIR = Path(__file__).resolve().parent.parent
_PROJECT_ROOT = _MODUL3_DIR.parent
DEFAULT_CSV_PAKET = _PROJECT_ROOT / "modul1" / "data" / "paket_dummy_1500.csv"
DEFAULT_CSV_GRAF = _PROJECT_ROOT / "modul2" / "data" / "graf_kampus_16v_22e.csv"


# Fungsi: Kelas utama antarmuka grafis (GUI) CampusLogix.
class CampusLogixGUI:
    """Modern, responsive light-mode GUI for CampusLogix Modul 3."""

    TABS = [
        ("lacak", "⌕  Lacak & Rute"),
        ("tambah", "＋  Tambah Paket"),
        ("antrean", "⇄  Antrean FIFO"),
        ("riwayat", "☰  Tutup & Riwayat"),
        ("daftar", "▤  Daftar & Cari"),
        ("dfs", "◎  Graf & DFS"),
        ("statistik", "▥  Statistik & Demo"),
    ]

    TAB_ACCENTS = {
        "lacak": ACCENT_INDIGO,
        "tambah": ACCENT_EMERALD,
        "antrean": ACCENT_ORANGE,
        "riwayat": ACCENT_ROSE,
        "daftar": ACCENT_CYAN,
        "dfs": ACCENT_VIOLET,
        "statistik": ACCENT_PINK,
    }

    # Fungsi: Menyiapkan root window, sistem, dan state awal GUI.
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.system = CampusLogixSystem()
        self._active_tab: str = "lacak"
        self._tab_buttons: dict[str, tk.Button] = {}
        self._tab_frames: dict[str, tk.Frame] = {}

        # State for pagination / active selection
        self._daftar_offset: int = 0
        self._daftar_limit: int = 25
        self._daftar_mode: str = "all"  # "all" | "search" | "gedung"
        self._last_tracked_resi: str = ""
        self._last_dequeued_resi: str = ""
        self._katalog_map: list[tuple[str, str]] = []
        self._riwayat_cache: list[object] = []

        self._setup_window()
        apply_theme(self.root)
        self._build_shell()
        self._build_all_tabs()
        self._switch_tab("lacak")

        # Defer bootstrap slightly so window renders immediately with loading indicator
        self.root.after(80, self._bootstrap_system)

    # ------------------------------------------------------------------
    # Window & Shell
    # ------------------------------------------------------------------

    # Fungsi: Mengatur judul, ukuran, dan posisi awal jendela.
    def _setup_window(self) -> None:
        self.root.title("CampusLogix — Smart Campus Delivery (Modul 3)")
        self.root.minsize(960, 650)

        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        w = min(1320, max(1060, sw - 100))
        h = min(840, max(680, sh - 90))
        x = (sw - w) // 2
        y = (sh - h) // 2
        self.root.geometry(f"{w}x{h}+{x}+{y}")
        try:
            self.root.state("zoomed")  # Windows: buka maximized agar semua panel lega
        except tk.TclError:
            pass

    # Fungsi: Membangun kerangka utama (header, tab, dan status bar).
    def _build_shell(self) -> None:
        self.root.grid_rowconfigure(4, weight=1)
        self.root.grid_columnconfigure(0, weight=1)

        # 1. Top Header Bar — kanvas gradasi Indigo → Violet → Fuchsia → Pink
        self._header = tk.Canvas(self.root, height=66, highlightthickness=0, bd=0, bg=HEADER_GRADIENT[0])
        self._header.grid(row=0, column=0, sticky="ew")

        right_bg = HEADER_GRADIENT[-1]
        self._header_right = tk.Frame(self._header, bg=right_bg)
        self._invariant_badge = tk.Label(
            self._header_right,
            text="Memuat data...",
            bg="#FFFFFF",
            fg=TEXT_SECONDARY,
            font=FONT_SMALL,
            padx=10,
            pady=4,
        )
        self._invariant_badge.pack(side="left", padx=(0, 10))

        self._btn_reload = HoverButton(
            self._header_right,
            text="⟳  Muat Ulang Data",
            command=self._bootstrap_system,
            variant="glass",
            padx=10,
            pady=4,
            font=(FONT_FAMILY, 9, "bold"),
        )
        self._btn_reload.pack(side="left")
        self._header.bind("<Configure>", lambda _e: self._draw_header())

        # Indeterminate thin loading bar
        self._loading_bar = ttk.Progressbar(
            self.root,
            mode="indeterminate",
            style="Accent.Horizontal.TProgressbar",
        )
        self._loading_bar.grid(row=1, column=0, sticky="ew")
        self._loading_bar.grid_remove()

        # 2. KPI Summary Strip
        kpi_wrap = tk.Frame(self.root, bg=BG_APP, padx=20, pady=8)
        kpi_wrap.grid(row=2, column=0, sticky="ew")
        for col in range(5):
            kpi_wrap.grid_columnconfigure(col, weight=1, uniform="kpi")

        self._kpi_aktif = KpiCard(kpi_wrap, "Paket Aktif", "—", "HashTable", ACCENT_INDIGO, icon="▣")
        self._kpi_aktif.grid(row=0, column=0, sticky="ew", padx=(0, 8))

        self._kpi_queue = KpiCard(kpi_wrap, "Antrean FIFO", "—", "Queue Pengiriman", ACCENT_ORANGE, icon="⇄")
        self._kpi_queue.grid(row=0, column=1, sticky="ew", padx=4)

        self._kpi_stack = KpiCard(kpi_wrap, "Riwayat Log", "—", "Stack LIFO", ACCENT_EMERALD, icon="☰")
        self._kpi_stack.grid(row=0, column=2, sticky="ew", padx=4)

        self._kpi_alpha = KpiCard(kpi_wrap, "Load Factor (α)", "—", "Ambang > 0.80", ACCENT_FUCHSIA, icon="α")
        self._kpi_alpha.grid(row=0, column=3, sticky="ew", padx=4)

        self._kpi_graf = KpiCard(kpi_wrap, "Graf Kampus", "—", "Pos Utama: Gerbang", ACCENT_CYAN, icon="◎")
        self._kpi_graf.grid(row=0, column=4, sticky="ew", padx=(8, 0))

        # 3. Navigation Tabs + Inline Toast
        nav_outer = tk.Frame(self.root, bg=BG_APP, padx=20)
        nav_outer.grid(row=3, column=0, sticky="ew")

        nav_bar = tk.Frame(
            nav_outer,
            bg=BG_SURFACE,
            highlightbackground=BORDER,
            highlightthickness=1,
            padx=4,
            pady=3,
        )
        nav_bar.pack(fill="x")

        for tab_id, label in self.TABS:
            accent = self.TAB_ACCENTS[tab_id]
            btn = tk.Button(
                nav_bar,
                text=label,
                command=lambda tid=tab_id: self._switch_tab(tid),
                bg=BG_SURFACE,
                fg=darken(accent, 0.15),
                activebackground=lighten(accent, 0.85),
                activeforeground=darken(accent, 0.3),
                relief="flat",
                bd=0,
                padx=11,
                pady=5,
                font=(FONT_FAMILY, 9, "bold"),
                cursor="hand2",
            )
            btn.pack(side="left", padx=2)
            btn.bind("<Enter>", lambda _e, tid=tab_id: self._on_tab_hover(tid, True))
            btn.bind("<Leave>", lambda _e, tid=tab_id: self._on_tab_hover(tid, False))
            self._tab_buttons[tab_id] = btn

        self.toast = ToastBanner(nav_outer)
        self.toast.pack(fill="x", pady=(6, 0))

        # 4. Main Content Area
        self._content_host = tk.Frame(self.root, bg=BG_APP, padx=20, pady=8)
        self._content_host.grid(row=4, column=0, sticky="nsew")
        self._content_host.grid_rowconfigure(0, weight=1)
        self._content_host.grid_columnconfigure(0, weight=1)

        # 5. Status Footer
        footer_outer = tk.Frame(self.root, bg=BG_APP)
        footer_outer.grid(row=5, column=0, sticky="ew")
        GradientStrip(footer_outer, HEADER_GRADIENT, height=3, bg=BG_APP).pack(fill="x")
        footer = tk.Frame(footer_outer, bg="#1E1B4B", padx=20, pady=3)
        footer.pack(fill="x")
        tk.Label(footer, text="●", bg="#1E1B4B", fg="#34D399", font=FONT_SMALL).pack(side="left", padx=(0, 6))
        self._footer_status = tk.Label(
            footer,
            text="Siap",
            bg="#1E1B4B",
            fg="#E0E7FF",
            font=FONT_SMALL,
            anchor="w",
        )
        self._footer_status.pack(side="left")
        tk.Label(
            footer,
            text="Pure Python Standard Library (Tkinter / TTK)  •  Clean Architecture",
            bg="#1E1B4B",
            fg="#A5B4FC",
            font=FONT_SMALL,
            anchor="e",
        ).pack(side="right")

    # Fungsi: Menggambar latar gradasi dan judul pada header.
    def _draw_header(self) -> None:
        c = self._header
        c.delete("grad", "txt")
        w = max(c.winfo_width(), 400)
        h = max(c.winfo_height(), 60)
        step = 3
        for x in range(0, w, step):
            color = gradient_color(HEADER_GRADIENT, x / max(w - 1, 1))
            c.create_rectangle(x, 0, x + step, h, fill=color, outline="", tags="grad")
        # Lingkaran dekoratif lembut
        c.create_oval(w * 0.62, -60, w * 0.62 + 160, 100, fill="", outline=lighten(HEADER_GRADIENT[2], 0.25), width=2, tags="grad")
        c.create_oval(w * 0.70, 30, w * 0.70 + 90, 120, fill="", outline=lighten(HEADER_GRADIENT[2], 0.35), width=1, tags="grad")

        # Logo badge
        c.create_rectangle(20, 15, 56, 51, fill="#FFFFFF", outline="", tags="txt")
        c.create_text(38, 33, text="CL", fill=HEADER_GRADIENT[1], font=(FONT_FAMILY, 13, "bold"), tags="txt")

        c.create_text(70, 24, text="CampusLogix", anchor="w", fill="#FFFFFF", font=(FONT_FAMILY, 16, "bold"), tags="txt")
        bbox = c.bbox(c.find_withtag("txt")[-1]) or (0, 0, 232, 0)
        px = bbox[2] + 12
        pill = c.create_text(
            px + 10, 25, text="Modul 3 — Integrasi Terpadu", anchor="w",
            fill="#7C2D12", font=(FONT_FAMILY, 8, "bold"), tags="txt",
        )
        pb = c.bbox(pill)
        if pb:
            rect = c.create_rectangle(pb[0] - 10, pb[1] - 3, pb[2] + 10, pb[3] + 3, fill="#FDE68A", outline="", tags="txt")
            c.tag_lower(rect, pill)
        c.create_text(
            70, 48,
            text="HashTable  •  Graf BFS/DFS  •  Queue FIFO  •  Stack LIFO",
            anchor="w", fill="#EDE9FE", font=(FONT_FAMILY, 9), tags="txt",
        )
        c.delete("right")
        c.create_window(w - 20, h / 2, window=self._header_right, anchor="e", tags="right")

    # Fungsi: Mengubah tampilan tombol tab saat kursor diarahkan.
    def _on_tab_hover(self, tab_id: str, entering: bool) -> None:
        btn = self._tab_buttons[tab_id]
        if tab_id == self._active_tab:
            return
        accent = self.TAB_ACCENTS[tab_id]
        btn.configure(bg=lighten(accent, 0.88) if entering else BG_SURFACE)

    # Fungsi: Berpindah ke halaman tab yang dipilih.
    def _switch_tab(self, tab_id: str) -> None:
        self._active_tab = tab_id
        for tid, btn in self._tab_buttons.items():
            accent = self.TAB_ACCENTS[tid]
            if tid == tab_id:
                btn.configure(bg=accent, fg="#FFFFFF", activebackground=darken(accent, 0.1), activeforeground="#FFFFFF")
            else:
                btn.configure(
                    bg=BG_SURFACE, fg=darken(accent, 0.15),
                    activebackground=lighten(accent, 0.85), activeforeground=darken(accent, 0.3),
                )

        for tid, frame in self._tab_frames.items():
            if tid == tab_id:
                frame.grid(row=0, column=0, sticky="nsew")
            else:
                frame.grid_remove()

        # Refresh contextual data when switching tabs
        if self.system.total_paket_dibuat > 0:
            if tab_id == "antrean":
                self._refresh_antrean_table()
            elif tab_id == "riwayat":
                self._refresh_riwayat_table()
            elif tab_id == "daftar":
                self._load_daftar_page()
            elif tab_id == "statistik":
                self._refresh_statistik_view()

    # Fungsi: Mengatur indikator loading dan teks status bar.
    def _set_loading(self, loading: bool, status_text: str = "") -> None:
        if loading:
            self._loading_bar.grid()
            self._loading_bar.start(12)
            self._btn_reload.set_enabled(False)
            if status_text:
                self._footer_status.configure(text=status_text)
        else:
            self._loading_bar.stop()
            self._loading_bar.grid_remove()
            self._btn_reload.set_enabled(True)
            if status_text:
                self._footer_status.configure(text=status_text)

    # ------------------------------------------------------------------
    # Bootstrap & Global Refresh
    # ------------------------------------------------------------------

    # Fungsi: Memuat dataset awal ke sistem secara asynchronous.
    def _bootstrap_system(self) -> None:
        self._set_loading(True, "Memuat dataset paket dan graf kampus...")
        self.root.update_idletasks()
        try:
            info = self.system.bootstrap(
                csv_paket_path=str(DEFAULT_CSV_PAKET),
                csv_graf_path=str(DEFAULT_CSV_GRAF),
                batch_antrean=30,
            )
        except (FileNotFoundError, ValueError, OSError) as err:
            self._set_loading(False, "Gagal memuat data")
            self.toast.show(f"Error Bootstrap: {err}", "error", duration_ms=0)
            return

        # Populate combobox options
        self._katalog_map = self.system.get_katalog_barang()
        katalog_labels = [f"{nama} ({kode})" for nama, kode in self._katalog_map]
        self._cb_barang.configure(values=katalog_labels)
        if katalog_labels:
            self._cb_barang.current(0)

        vertices = list(self.system.graph.vertices)
        self._cb_gedung.configure(values=vertices)
        if vertices:
            self._cb_gedung.set("GB FST" if "GB FST" in vertices else vertices[0])

        self._cb_filter_gedung.configure(values=["(Pilih Gedung)"] + vertices)
        self._cb_filter_gedung.current(0)

        self._cb_dfs_start.configure(values=vertices)
        self._cb_dfs_start.set(self.system.pos_utama)

        # Reset contextual views
        self._daftar_offset = 0
        self._daftar_mode = "all"
        self._last_tracked_resi = ""
        self._last_dequeued_resi = ""
        self._lacak_graph.set_data(self.system.graph, pos_utama=self.system.pos_utama)
        self._dfs_graph.set_data(self.system.graph, pos_utama=self.system.pos_utama)

        # Pre-fill one sample resi hint
        sampel = self.system.peek_antrean(limit=1)
        if sampel:
            self._entry_lacak.delete(0, "end")
            self._entry_lacak.insert(0, sampel[0])

        self._refresh_all_kpis()
        self._refresh_antrean_table()
        self._refresh_riwayat_table()
        self._load_daftar_page()
        self._refresh_statistik_view()

        # Run initial DFS preview silently
        self._run_dfs(show_toast=False)

        self._set_loading(False, f"Dataset dimuat: {info['loaded_count']} paket aktif | {info['graph_vertices']}V / {info['graph_edges']}E")
        self.toast.show(
            f"Sistem siap: {info['loaded_count']} paket dimuat ke HashTable "
            f"(kapasitas {info['capacity']}, {info['resize_count']}x resize, α={float(info['load_factor']):.4f}), "
            f"{info['enqueued_count']} resi masuk antrean FIFO.",
            "success",
            duration_ms=7000,
        )

    # Fungsi: Memperbarui seluruh kartu KPI dari kondisi sistem.
    def _refresh_all_kpis(self) -> None:
        stats = self.system.get_statistik_sistem()
        size = int(stats["size"])
        cap = int(stats["capacity"])
        q_size = int(stats["queue_size"])
        h_size = int(stats["history_size"])
        lf = float(stats["load_factor"])
        total_buat = int(stats["total_paket_dibuat"])
        coll = int(stats["collision_count"])
        resizes = int(stats["resize_count"])

        self._kpi_aktif.update_metric(f"{size:,}", f"Cap: {cap} | Coll: {coll}")
        self._kpi_queue.update_metric(f"{q_size:,}", "Resi menunggu")
        self._kpi_stack.update_metric(f"{h_size:,}", "Selesai / Dibatalkan")
        self._kpi_alpha.update_metric(f"{lf:.4f}", f"Resize: {resizes}x (x{FAKTOR_RESIZE})")
        self._kpi_graf.update_metric(
            f"{stats['graph_vertices']}V/{stats['graph_edges']}E",
            f"Pos: {self.system.pos_utama}",
        )

        invarian_ok = (size + h_size) == total_buat
        self._invariant_badge.configure(
            text=f"Invarian: {size} + {h_size} = {size + h_size} ({'OK' if invarian_ok else 'CEK'})",
            bg=SUCCESS_BG if invarian_ok else WARNING_BG,
            fg="#166534" if invarian_ok else "#92400E",
        )

    # ------------------------------------------------------------------
    # Helper: Scrollable Treeview Builder
    # ------------------------------------------------------------------

    # Fungsi: Membuat widget tabel Treeview beserta scrollbar.
    def _create_treeview(
        self,
        parent: tk.Widget,
        columns: list[tuple[str, str, int, str]],
        height: int = 10,
    ) -> ttk.Treeview:
        wrap = tk.Frame(parent, bg=BG_SURFACE)
        wrap.pack(fill="both", expand=True)
        wrap.grid_rowconfigure(0, weight=1)
        wrap.grid_columnconfigure(0, weight=1)

        col_ids = [c[0] for c in columns]
        tree = ttk.Treeview(
            wrap,
            columns=col_ids,
            show="headings",
            style="Modern.Treeview",
            height=height,
        )
        for col_id, heading, width, anchor in columns:
            tree.heading(col_id, text=heading, anchor="w" if anchor == "w" else "center")
            tree.column(col_id, width=width, minwidth=width if col_id == "berat" else 60, anchor=anchor, stretch=True)

        vsb = ttk.Scrollbar(wrap, orient="vertical", command=tree.yview, style="Modern.Vertical.TScrollbar")
        hsb = ttk.Scrollbar(wrap, orient="horizontal", command=tree.xview, style="Modern.Horizontal.TScrollbar")
        tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")

        configure_treeview_tags(tree)
        return tree

    # Fungsi: Membuat baris label dan nilai untuk panel detail.
    def _make_detail_row(self, parent: tk.Widget, label: str, mono: bool = False) -> tk.Label:
        row = tk.Frame(parent, bg=BG_SURFACE)
        row.pack(fill="x", pady=2)
        tk.Label(
            row,
            text=label,
            bg=BG_SURFACE,
            fg=TEXT_MUTED,
            font=FONT_SMALL,
            width=15,
            anchor="w",
        ).pack(side="left")
        val = tk.Label(
            row,
            text="—",
            bg=BG_SURFACE,
            fg=TEXT_PRIMARY,
            font=FONT_MONO_BODY if mono else FONT_BODY_BOLD,
            anchor="w",
            justify="left",
            wraplength=340,
        )
        val.pack(side="left", fill="x", expand=True)
        return val

    # Fungsi: Membuat baris detail berat beserta indikator warna.
    def _make_berat_row(self, parent: tk.Widget, label: str, label_width: int = 15) -> tk.Label:
        """Baris detail berisi badge berat berwarna + meter gradasi."""
        row = tk.Frame(parent, bg=BG_SURFACE)
        row.pack(fill="x", pady=3)
        tk.Label(
            row, text=label, bg=BG_SURFACE, fg=TEXT_MUTED, font=FONT_SMALL, width=label_width, anchor="w"
        ).pack(side="left")
        badge = tk.Label(row, text="—", bg=BG_SURFACE, fg=TEXT_PRIMARY, font=FONT_BODY_BOLD, padx=8, pady=2)
        badge.pack(side="left")
        meter = tk.Canvas(row, height=14, width=150, bg=BG_SURFACE, highlightthickness=0)
        meter.pack(side="left", fill="x", expand=True, padx=(10, 0))
        badge._meter = meter  # type: ignore[attr-defined]
        badge._meter_value = None  # type: ignore[attr-defined]
        meter.bind("<Configure>", lambda _e, b=badge: self._draw_berat_meter(b))
        return badge

    # Fungsi: Menggambar indikator visual tingkat berat paket.
    def _draw_berat_meter(self, badge: tk.Label) -> None:
        meter: tk.Canvas = badge._meter  # type: ignore[attr-defined]
        value = badge._meter_value  # type: ignore[attr-defined]
        meter.delete("all")
        w = max(meter.winfo_width(), 60)
        n = len(BERAT_KATEGORI)
        seg_w = w / n
        active_idx = berat_kategori(float(value))[0] if value is not None else -1
        for i, (_batas, _label, solid) in enumerate(BERAT_KATEGORI):
            x1 = i * seg_w + 1
            x2 = (i + 1) * seg_w - 1
            color = solid if (value is None or i <= active_idx) else lighten(solid, 0.75)
            meter.create_rectangle(x1, 3, x2, 11, fill=color, outline="")
        if value is not None:
            cx = active_idx * seg_w + seg_w / 2
            solid = BERAT_KATEGORI[active_idx][2]
            meter.create_oval(cx - 6, 1, cx + 6, 13, fill="#FFFFFF", outline=darken(solid, 0.2), width=2)

    # Fungsi: Memperbarui teks dan warna badge kategori berat.
    def _set_berat_badge(self, badge: tk.Label, berat: Optional[float]) -> None:
        badge._meter_value = berat  # type: ignore[attr-defined]
        if berat is None:
            badge.configure(text="—", bg=BG_SURFACE, fg=TEXT_PRIMARY)
        else:
            _idx, label, solid, _bg, _fg = berat_kategori(float(berat))
            badge.configure(text=f"{float(berat):g} kg  •  {label}", bg=solid, fg="#FFFFFF")
        self._draw_berat_meter(badge)

    # Fungsi: Membangun legenda kategori warna berat paket.
    def _build_berat_legend(
        self, parent: tk.Widget, pady: tuple[int, int] = (0, 0), per_row: int = 6
    ) -> tk.Frame:
        """Chip legenda kategori berat dengan gradasi warna."""
        wrap = tk.Frame(parent, bg=BG_SURFACE)
        wrap.pack(fill="x", pady=pady)
        tk.Label(wrap, text="Berat:", bg=BG_SURFACE, fg=TEXT_SECONDARY, font=FONT_BODY_BOLD).grid(
            row=0, column=0, sticky="nw", padx=(0, 6), pady=2
        )
        for i, (_batas, label, solid) in enumerate(BERAT_KATEGORI):
            chip = tk.Frame(wrap, bg=lighten(solid, 0.86), highlightbackground=lighten(solid, 0.5), highlightthickness=1)
            chip.grid(row=i // per_row, column=1 + i % per_row, sticky="w", padx=(0, 6), pady=2)
            tk.Frame(chip, bg=solid, width=10, height=10).pack(side="left", padx=(6, 4), pady=4)
            tk.Label(
                chip,
                text=f"{label} ({berat_range_text(i)})",
                bg=lighten(solid, 0.86),
                fg=darken(solid, 0.45),
                font=FONT_SMALL,
            ).pack(side="left", padx=(0, 6))
        return wrap

    # ------------------------------------------------------------------
    # Build All Tabs
    # ------------------------------------------------------------------

    # Fungsi: Membangun semua halaman tab aplikasi.
    def _build_all_tabs(self) -> None:
        self._build_tab_lacak()
        self._build_tab_tambah()
        self._build_tab_antrean()
        self._build_tab_riwayat()
        self._build_tab_daftar()
        self._build_tab_dfs()
        self._build_tab_statistik()

    # ---------- Tab 1: Lacak & Rute (Menu 1) ----------
    # Fungsi: Membangun tab pelacakan paket dan peta rute.
    def _build_tab_lacak(self) -> None:
        frame = tk.Frame(self._content_host, bg=BG_APP)
        frame.grid_rowconfigure(1, weight=1)
        frame.grid_columnconfigure(0, weight=5)
        frame.grid_columnconfigure(1, weight=7)
        self._tab_frames["lacak"] = frame

        # Top Search Card
        search_card = Card(frame, padding=14, accent=ACCENT_INDIGO)
        search_card.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 12))

        tk.Label(
            search_card.body,
            text="Lacak Paket & Rekomendasi Rute Terpendek (BFS)",
            bg=BG_SURFACE,
            fg=TEXT_PRIMARY,
            font=FONT_SECTION,
        ).pack(anchor="w")
        tk.Label(
            search_card.body,
            text="Masukkan nomor resi untuk melihat posisi bucket HashTable (Separate Chaining) dan jalur minimum transit dari Gerbang.",
            bg=BG_SURFACE,
            fg=TEXT_MUTED,
            font=FONT_SMALL,
        ).pack(anchor="w", pady=(2, 10))

        bar = tk.Frame(search_card.body, bg=BG_SURFACE)
        bar.pack(fill="x")
        bar.grid_columnconfigure(0, weight=1)

        self._entry_lacak = ttk.Entry(bar, style="Modern.TEntry", font=FONT_MONO_BODY)
        self._entry_lacak.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        self._entry_lacak.bind("<Return>", lambda _e: self._action_lacak())

        HoverButton(bar, text="Lacak & Hitung Rute", command=self._action_lacak, variant="primary").grid(
            row=0, column=1, padx=(0, 6)
        )
        HoverButton(bar, text="Reset", command=self._action_lacak_reset, variant="secondary").grid(
            row=0, column=2
        )

        # Left Column: Package Details + Bucket Chain
        left = tk.Frame(frame, bg=BG_APP)
        left.grid(row=1, column=0, sticky="nsew", padx=(0, 10))
        left.grid_rowconfigure(1, weight=1)
        left.grid_columnconfigure(0, weight=1)

        detail_card = Card(left, title="Detail Paket", padding=14, accent=ACCENT_INDIGO)
        detail_card.grid(row=0, column=0, sticky="ew", pady=(0, 10))

        self._lbl_lacak_resi = self._make_detail_row(detail_card.body, "Nomor Resi", mono=True)
        self._lbl_lacak_barang = self._make_detail_row(detail_card.body, "Nama Barang")
        self._lbl_lacak_berat = self._make_berat_row(detail_card.body, "Berat Paket")
        self._lbl_lacak_pengirim = self._make_detail_row(detail_card.body, "Pengirim")
        self._lbl_lacak_penerima = self._make_detail_row(detail_card.body, "Penerima")
        self._lbl_lacak_tujuan = self._make_detail_row(detail_card.body, "Gedung Tujuan")
        self._lbl_lacak_status = self._make_detail_row(detail_card.body, "Status")

        action_row = tk.Frame(detail_card.body, bg=BG_SURFACE)
        action_row.pack(fill="x", pady=(12, 0))
        self._btn_lacak_selesai = HoverButton(
            action_row,
            text="Tandai Selesai",
            command=lambda: self._quick_close_resi(self._last_tracked_resi, "Selesai"),
            variant="success",
            padx=12,
            pady=6,
        )
        self._btn_lacak_selesai.pack(side="left", padx=(0, 6))
        self._btn_lacak_selesai.set_enabled(False)

        self._btn_lacak_batal = HoverButton(
            action_row,
            text="Batalkan Paket",
            command=lambda: self._quick_close_resi(self._last_tracked_resi, "Dibatalkan"),
            variant="warning",
            padx=12,
            pady=6,
        )
        self._btn_lacak_batal.pack(side="left", padx=(0, 6))
        self._btn_lacak_batal.set_enabled(False)

        self._btn_lacak_hapus = HoverButton(
            action_row,
            text="Hapus Paket",
            command=lambda: self._quick_delete_resi(self._last_tracked_resi),
            variant="danger",
            padx=12,
            pady=6,
        )
        self._btn_lacak_hapus.pack(side="left")
        self._btn_lacak_hapus.set_enabled(False)

        # Bucket Chain Card
        bucket_card = Card(left, title="Bucket HashTable & Rantai Collision", padding=14, accent=ACCENT_FUCHSIA)
        bucket_card.grid(row=1, column=0, sticky="nsew")

        self._lbl_bucket_info = tk.Label(
            bucket_card.body,
            text="Belum ada pencarian.",
            bg=BG_SURFACE,
            fg=TEXT_SECONDARY,
            font=FONT_BODY_BOLD,
            anchor="w",
        )
        self._lbl_bucket_info.pack(fill="x", pady=(0, 6))

        self._txt_bucket_chain = tk.Text(
            bucket_card.body,
            height=5,
            wrap="word",
            bg=BG_SUBTLE,
            fg=TEXT_PRIMARY,
            font=FONT_MONO_SMALL,
            relief="flat",
            bd=0,
            padx=10,
            pady=8,
            state="disabled",
        )
        self._txt_bucket_chain.pack(fill="both", expand=True)

        # Right Column: BFS Route Summary + Interactive Campus Graph
        right = Card(frame, title="Visualisasi Rute Kampus (BFS)", padding=14, accent=ACCENT_VIOLET)
        right.grid(row=1, column=1, sticky="nsew")

        self._lbl_rute_summary = tk.Label(
            right.body,
            text="Lacak resi untuk menyorot rute terpendek berdasarkan jumlah transit (edge).",
            bg=PRIMARY_LIGHT,
            fg=PRIMARY,
            font=FONT_BODY_BOLD,
            anchor="w",
            padx=10,
            pady=7,
            justify="left",
        )
        self._lbl_rute_summary.pack(fill="x", pady=(0, 10))

        self._lacak_graph = CampusGraphCanvas(right.body, height=300)
        self._lacak_graph.pack(fill="both", expand=True)

    # Fungsi: Mencari paket berdasarkan resi dan menampilkan rutenya.
    def _action_lacak(self, resi_override: Optional[str] = None) -> None:
        resi = resi_override if resi_override is not None else self._entry_lacak.get().strip()
        if resi_override is not None:
            self._entry_lacak.delete(0, "end")
            self._entry_lacak.insert(0, resi)

        if not resi:
            self.toast.show("Masukkan nomor resi terlebih dahulu.", "warning")
            return

        try:
            hasil = self.system.lacak_dan_rute(resi)
        except ValueError as err:
            self.toast.show(f"Input tidak valid: {err}", "error")
            return

        idx = int(hasil["bucket_index"])
        chain = hasil["bucket_chain"]
        assert isinstance(chain, list)

        if not hasil["found"]:
            self._last_tracked_resi = ""
            self._btn_lacak_selesai.set_enabled(False)
            self._btn_lacak_batal.set_enabled(False)
            self._btn_lacak_hapus.set_enabled(False)
            for lbl in (
                self._lbl_lacak_resi,
                self._lbl_lacak_barang,
                self._lbl_lacak_pengirim,
                self._lbl_lacak_penerima,
                self._lbl_lacak_tujuan,
                self._lbl_lacak_status,
            ):
                lbl.configure(text="—")
            self._set_berat_badge(self._lbl_lacak_berat, None)
            self._lbl_bucket_info.configure(
                text=f"Tidak ditemukan — Bucket [{idx:04d}] (panjang rantai: {len(chain)})"
            )
            self._set_text_widget(
                self._txt_bucket_chain,
                " -> ".join(chain) + " -> None" if chain else "(bucket kosong)",
            )
            self._lbl_rute_summary.configure(
                text=f"Paket '{hasil['nomor_resi']}' tidak aktif atau sudah dihapus.",
                bg=DANGER_BG,
                fg="#991B1B",
            )
            self._lacak_graph.clear_highlight()
            self.toast.show(f"Paket '{hasil['nomor_resi']}' tidak ditemukan.", "warning")
            return

        paket = hasil["paket"]
        rute = hasil["rute"]
        assert paket is not None and isinstance(rute, dict)

        self._last_tracked_resi = paket.nomor_resi
        self._btn_lacak_selesai.set_enabled(True)
        self._btn_lacak_batal.set_enabled(True)
        self._btn_lacak_hapus.set_enabled(True)

        self._lbl_lacak_resi.configure(text=paket.nomor_resi)
        self._lbl_lacak_barang.configure(text=paket.nama_barang)
        self._set_berat_badge(self._lbl_lacak_berat, paket.berat)
        self._lbl_lacak_pengirim.configure(text=paket.pengirim)
        self._lbl_lacak_penerima.configure(text=paket.penerima)
        self._lbl_lacak_tujuan.configure(text=paket.gedung_tujuan)
        self._lbl_lacak_status.configure(text=paket.status)

        self._lbl_bucket_info.configure(
            text=f"Bucket [{idx:04d}]  •  Posisi {hasil['chain_position']} dari {hasil['chain_length']} node"
        )
        self._set_text_widget(self._txt_bucket_chain, " -> ".join(chain) + " -> None")

        if rute["found"] and isinstance(rute["path"], list):
            path = rute["path"]
            self._lbl_rute_summary.configure(
                text=f"Rute BFS: {' -> '.join(path)}\n"
                f"{rute['hops']} transit (edge)  •  Total jarak {rute['total_distance']} meter",
                bg=PRIMARY_LIGHT,
                fg=PRIMARY,
            )
            self._lacak_graph.set_data(
                self.system.graph,
                highlight_path=path,
                pos_utama=self.system.pos_utama,
            )
        else:
            self._lbl_rute_summary.configure(
                text="Rute menuju gedung tujuan tidak ditemukan.",
                bg=WARNING_BG,
                fg="#92400E",
            )
            self._lacak_graph.clear_highlight()

        self.toast.show(
            f"Paket '{paket.nomor_resi}' ditemukan di Bucket [{idx:04d}].",
            "success",
        )

    # Fungsi: Mengosongkan form dan hasil pada tab lacak.
    def _action_lacak_reset(self) -> None:
        self._entry_lacak.delete(0, "end")
        self._last_tracked_resi = ""
        self._btn_lacak_selesai.set_enabled(False)
        self._btn_lacak_batal.set_enabled(False)
        self._btn_lacak_hapus.set_enabled(False)
        for lbl in (
            self._lbl_lacak_resi,
            self._lbl_lacak_barang,
            self._lbl_lacak_pengirim,
            self._lbl_lacak_penerima,
            self._lbl_lacak_tujuan,
            self._lbl_lacak_status,
        ):
            lbl.configure(text="—")
        self._set_berat_badge(self._lbl_lacak_berat, None)
        self._lbl_bucket_info.configure(text="Belum ada pencarian.")
        self._set_text_widget(self._txt_bucket_chain, "")
        self._lbl_rute_summary.configure(
            text="Lacak resi untuk menyorot rute terpendek berdasarkan jumlah transit (edge).",
            bg=PRIMARY_LIGHT,
            fg=PRIMARY,
        )
        self._lacak_graph.clear_highlight()

    # ---------- Tab 2: Tambah Paket (Menu 2) ----------
    # Fungsi: Membangun tab formulir penambahan paket baru.
    def _build_tab_tambah(self) -> None:
        frame = tk.Frame(self._content_host, bg=BG_APP)
        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(0, weight=6)
        frame.grid_columnconfigure(1, weight=5)
        self._tab_frames["tambah"] = frame

        form_card = Card(
            frame,
            title="Form Tambah Paket Baru",
            subtitle="Otomatis masuk HashTable & Queue FIFO",
            padding=18,
            accent=ACCENT_EMERALD,
        )
        form_card.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        form = form_card.body
        grid = tk.Frame(form, bg=BG_SURFACE)
        grid.pack(fill="x")
        grid.grid_columnconfigure(0, weight=1)
        grid.grid_columnconfigure(1, weight=1)

        # Row 0: Barang
        tk.Label(grid, text="Jenis Barang (Katalog)", bg=BG_SURFACE, fg=TEXT_PRIMARY, font=FONT_LABEL).grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 4)
        )
        self._cb_barang = ttk.Combobox(grid, style="Modern.TCombobox", state="readonly", font=FONT_BODY)
        self._cb_barang.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(0, 12))

        # Row 2: Pengirim & Penerima
        tk.Label(grid, text="Nama Pengirim", bg=BG_SURFACE, fg=TEXT_PRIMARY, font=FONT_LABEL).grid(
            row=2, column=0, sticky="w", pady=(0, 4), padx=(0, 8)
        )
        tk.Label(grid, text="Nama Penerima", bg=BG_SURFACE, fg=TEXT_PRIMARY, font=FONT_LABEL).grid(
            row=2, column=1, sticky="w", pady=(0, 4), padx=(8, 0)
        )
        self._entry_pengirim = ttk.Entry(grid, style="Modern.TEntry", font=FONT_BODY)
        self._entry_pengirim.grid(row=3, column=0, sticky="ew", pady=(0, 12), padx=(0, 8))
        self._entry_penerima = ttk.Entry(grid, style="Modern.TEntry", font=FONT_BODY)
        self._entry_penerima.grid(row=3, column=1, sticky="ew", pady=(0, 12), padx=(8, 0))

        # Row 4: Gedung Tujuan & Berat
        tk.Label(grid, text="Gedung Tujuan (Vertex Valid)", bg=BG_SURFACE, fg=TEXT_PRIMARY, font=FONT_LABEL).grid(
            row=4, column=0, sticky="w", pady=(0, 4), padx=(0, 8)
        )
        tk.Label(grid, text="Berat Paket (kg)", bg=BG_SURFACE, fg=TEXT_PRIMARY, font=FONT_LABEL).grid(
            row=4, column=1, sticky="w", pady=(0, 4), padx=(8, 0)
        )
        self._cb_gedung = ttk.Combobox(grid, style="Modern.TCombobox", state="readonly", font=FONT_BODY)
        self._cb_gedung.grid(row=5, column=0, sticky="ew", pady=(0, 16), padx=(0, 8))
        self._entry_berat = ttk.Entry(grid, style="Modern.TEntry", font=FONT_BODY)
        self._entry_berat.grid(row=5, column=1, sticky="ew", pady=(0, 6), padx=(8, 0))
        self._entry_berat.insert(0, "1.5")
        self._entry_berat.bind("<KeyRelease>", lambda _e: self._update_berat_preview())

        preview_wrap = tk.Frame(grid, bg=BG_SURFACE)
        preview_wrap.grid(row=6, column=1, sticky="ew", pady=(0, 14), padx=(8, 0))
        self._lbl_berat_preview = self._make_berat_row(preview_wrap, "Kategori", label_width=9)

        legend_wrap = tk.Frame(form, bg=BG_SURFACE)
        legend_wrap.pack(fill="x", pady=(0, 10))
        tk.Label(
            legend_wrap, text="Skala Warna Berat Paket", bg=BG_SURFACE, fg=TEXT_PRIMARY, font=FONT_LABEL
        ).pack(anchor="w", pady=(0, 4))
        self._build_berat_legend(legend_wrap, per_row=3)
        self._update_berat_preview()

        btn_row = tk.Frame(form, bg=BG_SURFACE)
        btn_row.pack(fill="x", pady=(6, 0))
        HoverButton(btn_row, text="✔  Simpan Paket & Daftarkan Queue", command=self._action_tambah_paket, variant="success").pack(
            side="left", padx=(0, 8)
        )
        HoverButton(btn_row, text="Bersihkan Form", command=self._action_tambah_reset, variant="secondary").pack(
            side="left"
        )

        # Result Card
        res_card = Card(frame, title="Hasil Registrasi Terakhir", padding=18, accent=ACCENT_TEAL)
        res_card.grid(row=0, column=1, sticky="nsew")

        self._lbl_new_resi = self._make_detail_row(res_card.body, "Nomor Resi Baru", mono=True)
        self._lbl_new_berat = self._make_berat_row(res_card.body, "Berat Paket")
        self._lbl_new_bucket = self._make_detail_row(res_card.body, "Bucket Hash")
        self._lbl_new_tujuan = self._make_detail_row(res_card.body, "Tujuan Resmi")
        self._lbl_new_queue = self._make_detail_row(res_card.body, "Total Antrean")
        self._lbl_new_rute = self._make_detail_row(res_card.body, "Rute BFS")

        self._btn_jump_new = HoverButton(
            res_card.body,
            text="Lihat Rute di Tab Lacak",
            command=self._jump_new_to_lacak,
            variant="secondary",
            padx=12,
            pady=6,
        )
        self._btn_jump_new.pack(anchor="w", pady=(14, 0))
        self._btn_jump_new.set_enabled(False)
        self._last_created_resi = ""

    # Fungsi: Memvalidasi input lalu menambahkan paket baru ke sistem.
    def _action_tambah_paket(self) -> None:
        idx = self._cb_barang.current()
        if idx < 0 or idx >= len(self._katalog_map):
            self.toast.show("Pilih jenis barang dari katalog.", "warning")
            return
        nama_barang, kode_barang = self._katalog_map[idx]
        pengirim = self._entry_pengirim.get().strip()
        penerima = self._entry_penerima.get().strip()
        gedung = self._cb_gedung.get().strip()
        raw_berat = self._entry_berat.get().strip().replace(",", ".")

        try:
            berat = float(raw_berat)
            paket = self.system.tambah_paket(
                kode_barang=kode_barang,
                nama_barang=nama_barang,
                pengirim=pengirim,
                penerima=penerima,
                gedung_tujuan=gedung,
                berat=berat,
            )
        except ValueError as err:
            self.toast.show(f"Gagal menambahkan paket: {err}", "error")
            return

        hasil = self.system.lacak_dan_rute(paket.nomor_resi)
        rute = hasil["rute"]
        self._last_created_resi = paket.nomor_resi
        self._btn_jump_new.set_enabled(True)

        self._lbl_new_resi.configure(text=paket.nomor_resi)
        self._set_berat_badge(self._lbl_new_berat, paket.berat)
        self._lbl_new_bucket.configure(text=f"[{int(hasil['bucket_index']):04d}]")
        self._lbl_new_tujuan.configure(text=paket.gedung_tujuan)
        self._lbl_new_queue.configure(text=f"{self.system.delivery_queue.size} resi menunggu")
        if isinstance(rute, dict) and rute["found"] and isinstance(rute["path"], list):
            self._lbl_new_rute.configure(
                text=f"{' -> '.join(rute['path'])}\n({rute['hops']} transit, {rute['total_distance']} m)"
            )
        else:
            self._lbl_new_rute.configure(text="Rute tidak tersedia")

        self._refresh_all_kpis()
        self.toast.show(
            f"Paket baru '{paket.nomor_resi}' berhasil disimpan ke HashTable & antrean FIFO!",
            "success",
        )

    # Fungsi: Mengosongkan formulir tambah paket.
    def _action_tambah_reset(self) -> None:
        self._entry_pengirim.delete(0, "end")
        self._entry_penerima.delete(0, "end")
        self._entry_berat.delete(0, "end")
        self._entry_berat.insert(0, "1.5")
        self._update_berat_preview()

    # Fungsi: Memperbarui pratinjau kategori warna berat saat diketik.
    def _update_berat_preview(self) -> None:
        raw = self._entry_berat.get().strip().replace(",", ".")
        try:
            val = float(raw)
            if val <= 0:
                raise ValueError
        except ValueError:
            self._set_berat_badge(self._lbl_berat_preview, None)
            self._lbl_berat_preview.configure(text=" Masukkan angka > 0 ", bg=DANGER_BG, fg="#9F1239")
            return
        self._set_berat_badge(self._lbl_berat_preview, val)

    # Fungsi: Membuka tab lacak untuk resi paket yang baru dibuat.
    def _jump_new_to_lacak(self) -> None:
        if self._last_created_resi:
            self._switch_tab("lacak")
            self._action_lacak(self._last_created_resi)

    # ---------- Tab 3: Antrean FIFO (Menu 3 & 9.4) ----------
    # Fungsi: Membangun tab antrean pengiriman FIFO.
    def _build_tab_antrean(self) -> None:
        frame = tk.Frame(self._content_host, bg=BG_APP)
        frame.grid_rowconfigure(1, weight=1)
        frame.grid_columnconfigure(0, weight=1)
        self._tab_frames["antrean"] = frame

        top_card = Card(
            frame,
            title="Proses Antrean Pengiriman Berikutnya (FIFO)",
            subtitle="Mendukung lazy deletion otomatis untuk stale entry",
            padding=14,
            accent=ACCENT_ORANGE,
        )
        top_card.grid(row=0, column=0, sticky="ew", pady=(0, 12))

        top_row = tk.Frame(top_card.body, bg=BG_SURFACE)
        top_row.pack(fill="x")

        HoverButton(
            top_row,
            text="▶  Proses Antrean Berikutnya (Dequeue)",
            command=self._action_proses_antrean,
            variant="warning",
        ).pack(side="left", padx=(0, 8))

        HoverButton(
            top_row,
            text="Segarkan Tabel",
            command=self._refresh_antrean_table,
            variant="secondary",
        ).pack(side="left", padx=(0, 16))

        self._lbl_stale_info = tk.Label(
            top_row,
            text="",
            bg=BG_SURFACE,
            fg=WARNING,
            font=FONT_SMALL,
        )
        self._lbl_stale_info.pack(side="left")

        # Currently dequeued package preview strip
        self._dequeued_box = tk.Frame(
            top_card.body,
            bg=PRIMARY_LIGHT,
            highlightbackground=BORDER,
            highlightthickness=1,
            padx=12,
            pady=10,
        )
        self._dequeued_box.pack(fill="x", pady=(12, 0))
        self._lbl_dequeued = tk.Label(
            self._dequeued_box,
            text="Belum ada paket yang di-dequeue pada sesi ini.",
            bg=PRIMARY_LIGHT,
            fg=TEXT_SECONDARY,
            font=FONT_BODY,
            anchor="w",
            justify="left",
        )
        self._lbl_dequeued.pack(side="left", fill="x", expand=True)

        self._btn_dq_selesai = HoverButton(
            self._dequeued_box,
            text="Selesaikan",
            command=lambda: self._quick_close_resi(self._last_dequeued_resi, "Selesai"),
            variant="success",
            padx=10,
            pady=5,
        )
        self._btn_dq_selesai.pack(side="left", padx=(8, 4))
        self._btn_dq_selesai.set_enabled(False)

        self._btn_dq_batal = HoverButton(
            self._dequeued_box,
            text="Batalkan",
            command=lambda: self._quick_close_resi(self._last_dequeued_resi, "Dibatalkan"),
            variant="danger",
            padx=10,
            pady=5,
        )
        self._btn_dq_batal.pack(side="left")
        self._btn_dq_batal.set_enabled(False)

        # Queue table
        tbl_card = Card(frame, title="Daftar Antrean Aktif (50 Resi Terdepan)", padding=14, accent=ACCENT_AMBER)
        tbl_card.grid(row=1, column=0, sticky="nsew")
        self._build_berat_legend(tbl_card.body, pady=(0, 8))

        self._tree_queue = self._create_treeview(
            tbl_card.body,
            [
                ("pos", "No", 55, "center"),
                ("resi", "Nomor Resi", 160, "w"),
                ("barang", "Nama Barang", 170, "w"),
                ("tujuan", "Gedung Tujuan", 130, "w"),
                ("berat", "Berat • Kategori", 190, "w"),
                ("status", "Status", 140, "center"),
            ],
            height=12,
        )
        self._tree_queue.bind("<Double-1>", self._on_queue_double_click)

    # Fungsi: Memproses paket paling depan dari antrean.
    def _action_proses_antrean(self) -> None:
        hasil = self.system.proses_antrean_berikutnya()
        skipped = self.system.last_skipped_stale
        if skipped:
            self._lbl_stale_info.configure(
                text=f"Lazy deletion: {len(skipped)} stale entry dilewati ({', '.join(skipped[:3])})"
            )
        else:
            self._lbl_stale_info.configure(text="")

        if hasil is None:
            self._last_dequeued_resi = ""
            self._btn_dq_selesai.set_enabled(False)
            self._btn_dq_batal.set_enabled(False)
            self._lbl_dequeued.configure(
                text="Antrean pengiriman kosong (tidak ada paket aktif tersisa).",
                fg=TEXT_MUTED,
            )
            self.toast.show("Antrean pengiriman kosong.", "warning")
            self._refresh_all_kpis()
            self._refresh_antrean_table()
            return

        paket = hasil["paket"]
        rute = hasil["rute"]
        self._last_dequeued_resi = paket.nomor_resi
        self._btn_dq_selesai.set_enabled(True)
        self._btn_dq_batal.set_enabled(True)

        rute_str = ""
        if isinstance(rute, dict) and rute["found"] and isinstance(rute["path"], list):
            rute_str = f"Rute BFS: {' -> '.join(rute['path'])} ({rute['hops']} transit, {rute['total_distance']} m)"

        self._lbl_dequeued.configure(
            text=f"Sedang Diproses: {paket.nomor_resi}  •  {paket.nama_barang} → {paket.gedung_tujuan}  •  "
            f"Status: {paket.status}  •  Bucket [{int(hasil['bucket_index']):04d}]\n{rute_str}",
            fg=TEXT_PRIMARY,
        )
        self._refresh_all_kpis()
        self._refresh_antrean_table()
        self.toast.show(
            f"Memproses resi '{paket.nomor_resi}' (status → {paket.status}).",
            "success",
        )

    # Fungsi: Memuat ulang isi tabel antrean aktif.
    def _refresh_antrean_table(self) -> None:
        for row in self._tree_queue.get_children():
            self._tree_queue.delete(row)

        items = self.system.daftar_antrean_aktif(limit=50)
        for i, item in enumerate(items):
            pos = int(item["posisi"])
            resi = str(item["nomor_resi"])
            if item["aktif"] and item["paket"] is not None:
                p = item["paket"]
                status = str(p.status)
                b_idx, b_label, _s, _bg, _fg = berat_kategori(float(p.berat))
                prefix = "▶ " if status == "Dalam Pengiriman" else ""
                self._tree_queue.insert(
                    "",
                    "end",
                    values=(pos, resi, p.nama_barang, p.gedung_tujuan, f"{float(p.berat):g} kg • {b_label}", prefix + status),
                    tags=(f"berat_{b_idx}",),
                )
            else:
                self._tree_queue.insert(
                    "",
                    "end",
                    values=(pos, resi, "(stale entry)", "—", "—", "Sudah dihapus"),
                    tags=("status_stale",),
                )

    # Fungsi: Membuka tab lacak saat baris antrean diklik ganda.
    def _on_queue_double_click(self, _event: tk.Event) -> None:
        sel = self._tree_queue.selection()
        if not sel:
            return
        values = self._tree_queue.item(sel[0], "values")
        if values and len(values) >= 2:
            self._switch_tab("lacak")
            self._action_lacak(str(values[1]))

    # ---------- Tab 4: Tutup & Riwayat (Menu 4 & 5) ----------
    # Fungsi: Membangun tab riwayat pengiriman LIFO dan penutupan paket.
    def _build_tab_riwayat(self) -> None:
        frame = tk.Frame(self._content_host, bg=BG_APP)
        frame.grid_rowconfigure(1, weight=1)
        frame.grid_columnconfigure(0, weight=1)
        self._tab_frames["riwayat"] = frame

        close_card = Card(
            frame,
            title="Selesaikan / Batalkan / Hapus Paket",
            subtitle="Selesai/Batal: Update Status → Push Stack Log → Delete HashTable  |  Hapus: Delete HashTable langsung",
            padding=14,
            accent=ACCENT_ROSE,
        )
        close_card.grid(row=0, column=0, sticky="ew", pady=(0, 12))

        row = tk.Frame(close_card.body, bg=BG_SURFACE)
        row.pack(fill="x")
        row.grid_columnconfigure(0, weight=1)

        self._entry_tutup_resi = ttk.Entry(row, style="Modern.TEntry", font=FONT_MONO_BODY)
        self._entry_tutup_resi.grid(row=0, column=0, sticky="ew", padx=(0, 8))

        HoverButton(
            row,
            text="Tandai Selesai",
            command=lambda: self._action_tutup_paket("Selesai"),
            variant="success",
        ).grid(row=0, column=1, padx=(0, 6))
        HoverButton(
            row,
            text="Batalkan Paket",
            command=lambda: self._action_tutup_paket("Dibatalkan"),
            variant="warning",
        ).grid(row=0, column=2, padx=(0, 6))
        HoverButton(
            row,
            text="Hapus Paket",
            command=self._action_hapus_resi_input,
            variant="danger",
        ).grid(row=0, column=3)

        hist_card = Card(
            frame,
            title="Riwayat Log Terbaru (LIFO — Puncak Stack)",
            padding=14,
            accent=ACCENT_PINK,
        )
        hist_card.grid(row=1, column=0, sticky="nsew")

        ctrl = tk.Frame(hist_card.body, bg=BG_SURFACE)
        ctrl.pack(fill="x", pady=(0, 8))
        tk.Label(ctrl, text="Tampilkan:", bg=BG_SURFACE, fg=TEXT_SECONDARY, font=FONT_SMALL).pack(
            side="left", padx=(0, 6)
        )
        self._cb_hist_limit = ttk.Combobox(
            ctrl,
            values=["10", "25", "50", "100"],
            width=6,
            state="readonly",
            style="Modern.TCombobox",
        )
        self._cb_hist_limit.set("25")
        self._cb_hist_limit.pack(side="left", padx=(0, 8))
        self._cb_hist_limit.bind("<<ComboboxSelected>>", lambda _e: self._refresh_riwayat_table())

        HoverButton(
            ctrl,
            text="Segarkan Riwayat",
            command=self._refresh_riwayat_table,
            variant="secondary",
            padx=10,
            pady=4,
        ).pack(side="left")

        self._tree_riwayat = self._create_treeview(
            hist_card.body,
            [
                ("no", "No", 45, "center"),
                ("status", "Status Akhir", 105, "center"),
                ("resi", "Nomor Resi", 150, "w"),
                ("barang", "Barang", 130, "w"),
                ("tujuan", "Tujuan", 110, "w"),
                ("jarak", "Transit / Jarak", 115, "center"),
                ("waktu", "Waktu Aksi", 145, "center"),
                ("rute", "Rute Singkat", 280, "w"),
            ],
            height=11,
        )

    # Fungsi: Menutup paket dengan status selesai atau dibatalkan.
    def _action_tutup_paket(self, status_akhir: str) -> None:
        resi = self._entry_tutup_resi.get().strip()
        if not resi:
            self.toast.show("Masukkan nomor resi yang akan ditutup.", "warning")
            return
        self._quick_close_resi(resi, status_akhir)
        self._entry_tutup_resi.delete(0, "end")

    # Fungsi: Menghapus paket berdasarkan resi pada input.
    def _action_hapus_resi_input(self) -> None:
        resi = self._entry_tutup_resi.get().strip()
        if not resi:
            self.toast.show("Masukkan nomor resi yang akan dihapus.", "warning")
            return
        if self._quick_delete_resi(resi):
            self._entry_tutup_resi.delete(0, "end")

    # Fungsi: Menghapus paket secara langsung dan menyegarkan tampilan.
    def _quick_delete_resi(self, resi: str) -> bool:
        resi_clean = resi.strip().upper()
        if not resi_clean:
            return False
        ok = messagebox.askyesno(
            "Konfirmasi Penghapusan Paket",
            f"Hapus paket '{resi_clean}' secara permanen dari HashTable?\n"
            "Paket akan dihapus dari inventaris aktif (tanpa dicatat ke Stack Riwayat) "
            "dan otomatis dilewati di antrean.",
        )
        if not ok:
            return False
        try:
            paket = self.system.hapus_paket(resi_clean)
        except ValueError as err:
            self.toast.show(f"Gagal menghapus paket: {err}", "error")
            return False

        if resi_clean == self._last_tracked_resi:
            self._last_tracked_resi = ""
            self._btn_lacak_selesai.set_enabled(False)
            self._btn_lacak_batal.set_enabled(False)
            self._btn_lacak_hapus.set_enabled(False)
            self._lbl_lacak_status.configure(text="Dihapus")
        if resi_clean == self._last_dequeued_resi:
            self._btn_dq_selesai.set_enabled(False)
            self._btn_dq_batal.set_enabled(False)

        self._refresh_all_kpis()
        self._refresh_antrean_table()
        self._refresh_daftar_current_view()
        self.toast.show(
            f"Paket '{paket.nomor_resi}' ({paket.nama_barang}) berhasil dihapus dari HashTable.",
            "warning",
        )
        return True

    # Fungsi: Menutup paket secara langsung dan mencatat ke riwayat.
    def _quick_close_resi(self, resi: str, status_akhir: str) -> None:
        if not resi:
            return
        if status_akhir == "Dibatalkan":
            ok = messagebox.askyesno(
                "Konfirmasi Pembatalan",
                f"Batalkan paket '{resi}' dan hapus dari inventaris aktif?\n"
                "Catatan akan disimpan di Stack Riwayat Log.",
            )
            if not ok:
                return
        try:
            if status_akhir == "Selesai":
                entry = self.system.selesaikan_paket(resi)
            else:
                entry = self.system.batalkan_paket(resi)
        except ValueError as err:
            self.toast.show(f"Gagal memproses paket: {err}", "error")
            return

        if resi == self._last_tracked_resi:
            self._btn_lacak_selesai.set_enabled(False)
            self._btn_lacak_batal.set_enabled(False)
            self._btn_lacak_hapus.set_enabled(False)
            self._lbl_lacak_status.configure(text=entry.status_akhir)
        if resi == self._last_dequeued_resi:
            self._btn_dq_selesai.set_enabled(False)
            self._btn_dq_batal.set_enabled(False)

        self._refresh_all_kpis()
        self._refresh_riwayat_table()
        self._refresh_antrean_table()
        self._refresh_daftar_current_view()
        self.toast.show(
            f"Paket '{entry.nomor_resi}' ditandai [{entry.status_akhir}], diarsipkan ke Stack, dan dihapus dari HashTable.",
            "success" if status_akhir == "Selesai" else "warning",
        )

    # Fungsi: Memuat ulang tabel riwayat terbaru dari stack.
    def _refresh_riwayat_table(self) -> None:
        for row in self._tree_riwayat.get_children():
            self._tree_riwayat.delete(row)

        try:
            limit = max(1, int(self._cb_hist_limit.get()))
        except ValueError:
            limit = 25

        entries = self.system.lihat_riwayat_terbaru(limit=limit)
        for i, entry in enumerate(entries, start=1):
            tag = "status_selesai" if entry.status_akhir == "Selesai" else "status_dibatalkan"
            ikon = "✔ " if entry.status_akhir == "Selesai" else "✖ "
            self._tree_riwayat.insert(
                "",
                "end",
                values=(
                    i,
                    ikon + entry.status_akhir,
                    entry.nomor_resi,
                    entry.nama_barang,
                    entry.gedung_tujuan,
                    f"{entry.hops} / {entry.total_jarak} m",
                    entry.waktu_aksi,
                    entry.rute_singkat,
                ),
                tags=(tag,),
            )

    # ---------- Tab 5: Daftar & Cari Paket Aktif (Menu 9) ----------
    # Fungsi: Membangun tab daftar, pencarian, dan filter paket aktif.
    def _build_tab_daftar(self) -> None:
        frame = tk.Frame(self._content_host, bg=BG_APP)
        frame.grid_rowconfigure(1, weight=1)
        frame.grid_columnconfigure(0, weight=1)
        self._tab_frames["daftar"] = frame

        filter_card = Card(
            frame,
            title="Daftar & Pencarian Paket Aktif (Tanpa Resi)",
            subtitle="Klik dua kali baris untuk melacak rute, atau pilih baris untuk aksi cepat / hapus paket",
            padding=14,
            accent=ACCENT_CYAN,
        )
        filter_card.grid(row=0, column=0, sticky="ew", pady=(0, 12))

        bar = tk.Frame(filter_card.body, bg=BG_SURFACE)
        bar.pack(fill="x")
        bar.grid_columnconfigure(0, weight=1)

        self._entry_cari = ttk.Entry(bar, style="Modern.TEntry", font=FONT_BODY)
        self._entry_cari.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        self._entry_cari.bind("<Return>", lambda _e: self._action_cari_paket())

        self._cb_cari_field = ttk.Combobox(
            bar,
            values=["semua", "barang", "penerima", "pengirim", "gedung", "status", "resi"],
            width=11,
            state="readonly",
            style="Modern.TCombobox",
        )
        self._cb_cari_field.set("semua")
        self._cb_cari_field.grid(row=0, column=1, padx=(0, 6))

        HoverButton(bar, text="Cari", command=self._action_cari_paket, variant="primary", padx=14, pady=6).grid(
            row=0, column=2, padx=(0, 8)
        )

        self._cb_filter_gedung = ttk.Combobox(
            bar,
            values=["(Pilih Gedung)"],
            width=16,
            state="readonly",
            style="Modern.TCombobox",
        )
        self._cb_filter_gedung.grid(row=0, column=3, padx=(0, 6))
        self._cb_filter_gedung.bind("<<ComboboxSelected>>", lambda _e: self._action_filter_gedung())

        HoverButton(bar, text="Reset", command=self._action_reset_daftar, variant="secondary", padx=12, pady=6).grid(
            row=0, column=4
        )

        tbl_card = Card(frame, padding=14, accent=ACCENT_SKY)
        tbl_card.grid(row=1, column=0, sticky="nsew")
        self._build_berat_legend(tbl_card.body, pady=(0, 8))

        self._tree_daftar = self._create_treeview(
            tbl_card.body,
            [
                ("no", "No", 52, "center"),
                ("resi", "Nomor Resi", 150, "w"),
                ("barang", "Nama Barang", 130, "w"),
                ("pengirim", "Pengirim", 115, "w"),
                ("penerima", "Penerima", 115, "w"),
                ("tujuan", "Tujuan", 100, "w"),
                ("berat", "Berat • Kategori", 190, "w"),
                ("status", "Status", 125, "center"),
            ],
            height=13,
        )
        self._tree_daftar.bind("<Double-1>", self._on_daftar_double_click)
        self._tree_daftar.bind("<<TreeviewSelect>>", self._on_daftar_select)
        self._tree_daftar.bind("<Delete>", lambda _e: self._action_hapus_daftar())

        action_bar = tk.Frame(tbl_card.body, bg=BG_SURFACE)
        action_bar.pack(fill="x", pady=(10, 0))

        self._lbl_daftar_selected = tk.Label(
            action_bar,
            text="Pilih satu baris paket untuk aksi cepat.",
            bg=BG_SURFACE,
            fg=TEXT_MUTED,
            font=FONT_SMALL,
        )
        self._lbl_daftar_selected.pack(side="left")

        self._btn_daftar_hapus = HoverButton(
            action_bar,
            text="Hapus Paket",
            command=self._action_hapus_daftar,
            variant="danger",
            padx=12,
            pady=4,
        )
        self._btn_daftar_hapus.pack(side="right", padx=(6, 0))
        self._btn_daftar_hapus.set_enabled(False)

        self._btn_daftar_selesai = HoverButton(
            action_bar,
            text="Tandai Selesai",
            command=self._action_selesai_daftar,
            variant="success",
            padx=12,
            pady=4,
        )
        self._btn_daftar_selesai.pack(side="right", padx=(6, 0))
        self._btn_daftar_selesai.set_enabled(False)

        self._btn_daftar_lacak = HoverButton(
            action_bar,
            text="Lacak Rute",
            command=self._action_lacak_daftar,
            variant="secondary",
            padx=12,
            pady=4,
        )
        self._btn_daftar_lacak.pack(side="right")
        self._btn_daftar_lacak.set_enabled(False)

        pag = tk.Frame(tbl_card.body, bg=BG_SURFACE)
        pag.pack(fill="x", pady=(10, 0))

        self._lbl_daftar_info = tk.Label(
            pag,
            text="Memuat...",
            bg=BG_SURFACE,
            fg=TEXT_SECONDARY,
            font=FONT_SMALL,
        )
        self._lbl_daftar_info.pack(side="left")

        self._btn_next_page = HoverButton(
            pag, text="Berikutnya ▶", command=lambda: self._paginate(1), variant="secondary", padx=10, pady=4
        )
        self._btn_next_page.pack(side="right", padx=(6, 0))

        self._btn_prev_page = HoverButton(
            pag, text="◀ Sebelumnya", command=lambda: self._paginate(-1), variant="secondary", padx=10, pady=4
        )
        self._btn_prev_page.pack(side="right")

    # Fungsi: Mengisi baris tabel daftar paket aktif.
    def _populate_daftar_rows(self, items: list[object], start_no: int = 1) -> None:
        for row in self._tree_daftar.get_children():
            self._tree_daftar.delete(row)
        for i, p in enumerate(items, start=start_no):
            b_idx, b_label, _s, _bg, _fg = berat_kategori(float(p.berat))
            status = str(getattr(p, "status", ""))
            prefix = "▶ " if status == "Dalam Pengiriman" else ""
            self._tree_daftar.insert(
                "",
                "end",
                values=(
                    i,
                    p.nomor_resi,
                    p.nama_barang,
                    p.pengirim,
                    p.penerima,
                    p.gedung_tujuan,
                    f"{float(p.berat):g} kg • {b_label}",
                    prefix + status,
                ),
                tags=(f"berat_{b_idx}",),
            )
        self._update_daftar_selection_buttons()

    # Fungsi: Mengambil resi dan nama barang dari baris terpilih.
    def _get_selected_daftar_resi(self) -> Optional[tuple[str, str]]:
        sel = self._tree_daftar.selection()
        if not sel:
            return None
        values = self._tree_daftar.item(sel[0], "values")
        if values and len(values) >= 3:
            return str(values[1]), str(values[2])
        return None

    # Fungsi: Menangani perubahan seleksi baris pada tabel daftar.
    def _on_daftar_select(self, _event: tk.Event) -> None:
        self._update_daftar_selection_buttons()

    # Fungsi: Mengatur aktif/nonaktif tombol aksi sesuai seleksi.
    def _update_daftar_selection_buttons(self) -> None:
        selected = self._get_selected_daftar_resi()
        has_sel = selected is not None
        self._btn_daftar_lacak.set_enabled(has_sel)
        self._btn_daftar_selesai.set_enabled(has_sel)
        self._btn_daftar_hapus.set_enabled(has_sel)
        if selected is not None:
            resi, barang = selected
            self._lbl_daftar_selected.configure(
                text=f"Terpilih: {resi} ({barang})",
                fg=TEXT_PRIMARY,
            )
        else:
            self._lbl_daftar_selected.configure(
                text="Pilih satu baris paket untuk aksi cepat.",
                fg=TEXT_MUTED,
            )

    # Fungsi: Melacak paket yang sedang dipilih di tabel daftar.
    def _action_lacak_daftar(self) -> None:
        selected = self._get_selected_daftar_resi()
        if selected is None:
            return
        self._switch_tab("lacak")
        self._action_lacak(selected[0])

    # Fungsi: Menyelesaikan paket yang dipilih di tabel daftar.
    def _action_selesai_daftar(self) -> None:
        selected = self._get_selected_daftar_resi()
        if selected is None:
            return
        self._quick_close_resi(selected[0], "Selesai")

    # Fungsi: Menghapus paket yang dipilih di tabel daftar.
    def _action_hapus_daftar(self) -> None:
        selected = self._get_selected_daftar_resi()
        if selected is None:
            self.toast.show("Pilih paket yang akan dihapus terlebih dahulu.", "warning")
            return
        self._quick_delete_resi(selected[0])

    # Fungsi: Menyegarkan tampilan daftar paket sesuai mode saat ini.
    def _refresh_daftar_current_view(self) -> None:
        if self._daftar_mode == "all":
            self._load_daftar_page()
        elif self._daftar_mode == "search":
            self._action_cari_paket()
        elif self._daftar_mode == "gedung":
            self._action_filter_gedung()

    # Fungsi: Memuat satu halaman data paket aktif (paginasi).
    def _load_daftar_page(self) -> None:
        if self._daftar_mode != "all":
            return
        data = self.system.daftar_paket_aktif(offset=self._daftar_offset, limit=self._daftar_limit)
        items = data["items"]
        total = int(data["total"])
        self._daftar_offset = int(data["offset"])
        assert isinstance(items, list)

        if total > 0 and self._daftar_offset >= total:
            self._daftar_offset = max(0, ((total - 1) // self._daftar_limit) * self._daftar_limit)
            data = self.system.daftar_paket_aktif(offset=self._daftar_offset, limit=self._daftar_limit)
            items = data["items"]
            total = int(data["total"])
            self._daftar_offset = int(data["offset"])
            assert isinstance(items, list)

        self._populate_daftar_rows(items, start_no=self._daftar_offset + 1)
        akhir = min(self._daftar_offset + len(items), total)
        if total == 0:
            self._lbl_daftar_info.configure(text="Belum ada paket aktif.")
        else:
            self._lbl_daftar_info.configure(
                text=f"Menampilkan {self._daftar_offset + 1}–{akhir} dari {total} paket aktif"
            )
        self._btn_prev_page.set_enabled(self._daftar_offset > 0)
        self._btn_next_page.set_enabled(self._daftar_offset + self._daftar_limit < total)

    # Fungsi: Berpindah ke halaman sebelumnya atau berikutnya.
    def _paginate(self, direction: int) -> None:
        if self._daftar_mode != "all":
            return
        self._daftar_offset = max(0, self._daftar_offset + direction * self._daftar_limit)
        self._load_daftar_page()

    # Fungsi: Mencari paket aktif berdasarkan kata kunci dan kolom.
    def _action_cari_paket(self) -> None:
        kata = self._entry_cari.get().strip()
        field = self._cb_cari_field.get()
        if not kata:
            self._action_reset_daftar()
            return
        try:
            hasil = self.system.cari_paket_aktif(kata, field=field)
        except ValueError as err:
            self.toast.show(str(err), "error")
            return
        self._daftar_mode = "search"
        self._populate_daftar_rows(hasil[:200], start_no=1)
        extra = " (menampilkan 200 pertama)" if len(hasil) > 200 else ""
        self._lbl_daftar_info.configure(
            text=f"Hasil pencarian '{kata}' [{field}]: {len(hasil)} paket cocok{extra}"
        )
        self._btn_prev_page.set_enabled(False)
        self._btn_next_page.set_enabled(False)

    # Fungsi: Memfilter paket aktif berdasarkan gedung tujuan.
    def _action_filter_gedung(self) -> None:
        gedung = self._cb_filter_gedung.get()
        if not gedung or gedung == "(Pilih Gedung)":
            return
        try:
            hasil = self.system.cari_paket_aktif(gedung, field="gedung")
        except ValueError as err:
            self.toast.show(str(err), "error")
            return
        self._daftar_mode = "gedung"
        self._populate_daftar_rows(hasil[:200], start_no=1)
        extra = " (menampilkan 200 pertama)" if len(hasil) > 200 else ""
        self._lbl_daftar_info.configure(
            text=f"Filter gedung '{gedung}': {len(hasil)} paket aktif{extra}"
        )
        self._btn_prev_page.set_enabled(False)
        self._btn_next_page.set_enabled(False)

    # Fungsi: Mengembalikan tabel daftar ke mode tampilan default.
    def _action_reset_daftar(self) -> None:
        self._entry_cari.delete(0, "end")
        self._cb_filter_gedung.current(0)
        self._daftar_mode = "all"
        self._daftar_offset = 0
        self._load_daftar_page()

    # Fungsi: Membuka tab lacak saat baris daftar diklik ganda.
    def _on_daftar_double_click(self, _event: tk.Event) -> None:
        sel = self._tree_daftar.selection()
        if not sel:
            return
        values = self._tree_daftar.item(sel[0], "values")
        if values and len(values) >= 2:
            self._switch_tab("lacak")
            self._action_lacak(str(values[1]))

    # ---------- Tab 6: Graf & DFS (Menu 6) ----------
    # Fungsi: Membangun tab inspeksi keterjangkauan graf (DFS).
    def _build_tab_dfs(self) -> None:
        frame = tk.Frame(self._content_host, bg=BG_APP)
        frame.grid_rowconfigure(1, weight=1)
        frame.grid_columnconfigure(0, weight=1)
        self._tab_frames["dfs"] = frame

        ctrl_card = Card(
            frame,
            title="Inspeksi Keterhubungan Kampus (DFS Reachability)",
            subtitle="Traversal iteratif menggunakan Stack LIFO mandiri",
            padding=14,
            accent=ACCENT_VIOLET,
        )
        ctrl_card.grid(row=0, column=0, sticky="ew", pady=(0, 12))

        row = tk.Frame(ctrl_card.body, bg=BG_SURFACE)
        row.pack(fill="x")

        tk.Label(row, text="Titik Awal:", bg=BG_SURFACE, fg=TEXT_SECONDARY, font=FONT_LABEL).pack(
            side="left", padx=(0, 8)
        )
        self._cb_dfs_start = ttk.Combobox(
            row, width=18, state="readonly", style="Modern.TCombobox"
        )
        self._cb_dfs_start.pack(side="left", padx=(0, 10))

        HoverButton(row, text="Jalankan DFS Reachability", command=self._run_dfs, variant="primary").pack(
            side="left", padx=(0, 14)
        )

        self._lbl_dfs_badge = tk.Label(
            row,
            text="—",
            bg=BG_SUBTLE,
            fg=TEXT_SECONDARY,
            font=FONT_BODY_BOLD,
            padx=10,
            pady=5,
        )
        self._lbl_dfs_badge.pack(side="left")

        body_split = tk.Frame(frame, bg=BG_APP)
        body_split.grid(row=1, column=0, sticky="nsew")
        body_split.grid_rowconfigure(0, weight=1)
        body_split.grid_columnconfigure(0, weight=4)
        body_split.grid_columnconfigure(1, weight=8)

        order_card = Card(body_split, title="Urutan Kunjungan DFS", padding=14, accent=ACCENT_FUCHSIA)
        order_card.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        self._txt_dfs_order = tk.Text(
            order_card.body,
            wrap="word",
            bg=BG_SUBTLE,
            fg=TEXT_PRIMARY,
            font=FONT_MONO_SMALL,
            relief="flat",
            bd=0,
            padx=10,
            pady=10,
            state="disabled",
        )
        self._txt_dfs_order.pack(fill="both", expand=True)

        map_card = Card(body_split, title="Peta Penelusuran Graf Kampus", padding=14, accent=ACCENT_INDIGO)
        map_card.grid(row=0, column=1, sticky="nsew")

        self._dfs_graph = CampusGraphCanvas(map_card.body, height=340)
        self._dfs_graph.pack(fill="both", expand=True)

    # Fungsi: Menjalankan DFS dari simpul awal dan menampilkan hasilnya.
    def _run_dfs(self, show_toast: bool = True) -> None:
        start = self._cb_dfs_start.get().strip() or self.system.pos_utama
        hasil = self.system.inspeksi_dfs(start)
        order = hasil["visit_order"]
        assert isinstance(order, list)
        all_ok = bool(hasil["all_reachable"])

        self._lbl_dfs_badge.configure(
            text=f"Terjangkau: {hasil['reachable_count']} / {self.system.graph.num_vertices}  •  "
            f"Terhubung Semua: {'Ya' if all_ok else 'Tidak'}",
            bg=SUCCESS_BG if all_ok else WARNING_BG,
            fg="#166534" if all_ok else "#92400E",
        )

        self._set_text_widget(self._txt_dfs_order, "")
        self._txt_dfs_order.configure(state="normal")
        n = max(len(order), 1)
        for i, node in enumerate(order, start=1):
            color = gradient_color(WEIGHT_GRADIENT, (i - 1) / max(n - 1, 1))
            tag_badge = f"dfs_b{i}"
            tag_name = f"dfs_n{i}"
            self._txt_dfs_order.tag_configure(
                tag_badge, background=color, foreground="#FFFFFF", font=(FONT_FAMILY, 10, "bold")
            )
            self._txt_dfs_order.tag_configure(
                tag_name, foreground=darken(color, 0.35), font=(FONT_FAMILY, 10, "bold"), spacing1=3, spacing3=3
            )
            self._txt_dfs_order.insert("end", f" {i:>2} ", (tag_badge,))
            self._txt_dfs_order.insert("end", f"  {node}\n", (tag_name,))
        self._txt_dfs_order.configure(state="disabled")
        self._dfs_graph.set_data(
            self.system.graph,
            visit_order=order,
            pos_utama=start,
        )
        if show_toast:
            self.toast.show(
                f"DFS dari '{start}' selesai: {hasil['reachable_count']} gedung terjangkau.",
                "success",
            )

    # ---------- Tab 7: Statistik & Demo Otomatis (Menu 7 & 8) ----------
    # Fungsi: Membangun tab statistik hash table dan demo sistem.
    def _build_tab_statistik(self) -> None:
        frame = tk.Frame(self._content_host, bg=BG_APP)
        frame.grid_rowconfigure(1, weight=1)
        frame.grid_columnconfigure(0, weight=6)
        frame.grid_columnconfigure(1, weight=6)
        self._tab_frames["statistik"] = frame

        # Top Left: Load Factor + HashTable Stats
        left_top = Card(frame, title="Performa HashTable (Separate Chaining)", padding=14, accent=ACCENT_INDIGO)
        left_top.grid(row=0, column=0, sticky="nsew", padx=(0, 8), pady=(0, 10))

        self._gauge_lf = LoadFactorGauge(left_top.body, height=54)
        self._gauge_lf.pack(fill="x", pady=(0, 8))

        self._lbl_stat_detail = tk.Label(
            left_top.body,
            text="—",
            bg=BG_SUBTLE,
            fg=TEXT_PRIMARY,
            font=FONT_MONO_SMALL,
            anchor="w",
            justify="left",
            padx=10,
            pady=8,
        )
        self._lbl_stat_detail.pack(fill="x")

        # Top Right: Chain Distribution Chart
        right_top = Card(frame, title="Distribusi Panjang Rantai Bucket", padding=14, accent=ACCENT_FUCHSIA)
        right_top.grid(row=0, column=1, sticky="nsew", padx=(8, 0), pady=(0, 10))

        self._chart_chain = ChainDistributionChart(right_top.body, height=180)
        self._chart_chain.pack(fill="both", expand=True)

        # Bottom Left: Resize History Table
        left_bot = Card(frame, title="Riwayat Dynamic Resizing (2x Doubling)", padding=14, accent=ACCENT_TEAL)
        left_bot.grid(row=1, column=0, sticky="nsew", padx=(0, 8))

        self._tree_resize = self._create_treeview(
            left_bot.body,
            [
                ("tahap", "Tahap", 60, "center"),
                ("trigger", "Trigger n", 80, "center"),
                ("cap", "Kapasitas", 120, "center"),
                ("alpha", "Transisi α", 140, "center"),
                ("coll", "Collision", 80, "center"),
            ],
            height=7,
        )

        # Bottom Right: Auto Demo Mode (Menu 8)
        right_bot = Card(
            frame,
            title="Mode Demo Otomatis (3 Skenario Laporan)",
            padding=14,
            accent=ACCENT_ORANGE,
        )
        right_bot.grid(row=1, column=1, sticky="nsew", padx=(8, 0))

        demo_bar = tk.Frame(right_bot.body, bg=BG_SURFACE)
        demo_bar.pack(fill="x", pady=(0, 8))
        HoverButton(
            demo_bar,
            text="Jalankan Demo 3 Skenario",
            command=self._action_run_demo,
            variant="warning",
        ).pack(side="left", padx=(0, 8))
        HoverButton(
            demo_bar,
            text="Segarkan Statistik",
            command=self._refresh_statistik_view,
            variant="secondary",
        ).pack(side="left")

        self._txt_demo = tk.Text(
            right_bot.body,
            wrap="word",
            bg=BG_SUBTLE,
            fg=TEXT_PRIMARY,
            font=FONT_MONO_SMALL,
            relief="flat",
            bd=0,
            padx=10,
            pady=8,
            state="disabled",
            height=9,
        )
        self._txt_demo.pack(fill="both", expand=True)

    # Fungsi: Memperbarui statistik, gauge, grafik, dan ringkasan bucket.
    def _refresh_statistik_view(self) -> None:
        stats = self.system.get_statistik_sistem()
        lf = float(stats["load_factor"])
        self._gauge_lf.set_value(lf, threshold=AMBANG_LOAD_FACTOR)

        detail_text = (
            f"Kapasitas Awal / Akhir : {KAPASITAS_AWAL} / {stats['capacity']} slot\n"
            f"Paket Aktif (size)     : {stats['size']} paket\n"
            f"Total Paket Dibuat     : {stats['total_paket_dibuat']} paket\n"
            f"Bucket Terisi / Kosong : {stats.get('occupied_buckets', '-')} / {stats.get('empty_buckets', '-')}\n"
            f"Total Collision        : {stats['collision_count']} kali\n"
            f"Max Chain Length       : {stats['max_chain_length']} node\n"
            f"Resize Terjadi         : {stats['resize_count']} kali (faktor x{FAKTOR_RESIZE})"
        )
        self._lbl_stat_detail.configure(text=detail_text)

        # Compute chain length distribution cleanly via public HashTable API
        dist: dict[int, int] = {}
        ht = self.system.hash_table
        for idx in range(ht.capacity):
            ln = len(ht.get_bucket_chain(idx))
            dist[ln] = dist.get(ln, 0) + 1
        self._chart_chain.set_distribution(dist)

        # Populate resize history table
        for row in self._tree_resize.get_children():
            self._tree_resize.delete(row)
        history = stats.get("resize_history", [])
        if isinstance(history, list):
            for i, entry in enumerate(history):
                tahap, trigger_n, cap_lama, cap_baru, lf_lama, lf_baru, coll = entry
                self._tree_resize.insert(
                    "",
                    "end",
                    values=(
                        f"#{tahap}",
                        trigger_n,
                        f"{cap_lama} → {cap_baru}",
                        f"{lf_lama:.4f} → {lf_baru:.4f}",
                        coll,
                    ),
                    tags=("odd" if i % 2 == 0 else "even",),
                )

    # Fungsi: Menjalankan skenario demo otomatis di GUI.
    def _action_run_demo(self) -> None:
        ok = messagebox.askyesno(
            "Konfirmasi Mode Demo",
            "Mode Demo akan memproses 3 paket sampel (2 Selesai, 1 Dibatalkan),\n"
            "mengarsipkannya ke Stack, dan menghapusnya dari HashTable.\n\n"
            "Lanjutkan?",
        )
        if not ok:
            return

        skenario_list = self.system.pilih_skenario_demo()
        if not skenario_list:
            self.toast.show("Tidak ada paket aktif yang cukup untuk demo otomatis.", "warning")
            return

        lines: list[str] = []
        for skenario in skenario_list:
            label = str(skenario["label"])
            resi = str(skenario["nomor_resi"])
            aksi = str(skenario["aksi"])
            lines.append(f"=== {label} ===")

            sebelum = self.system.lacak_dan_rute(resi)
            if not sebelum["found"]:
                lines.append(f"Resi {resi} tidak ditemukan.\n")
                continue

            idx = int(sebelum["bucket_index"])
            chain_awal = sebelum["bucket_chain"]
            rute = sebelum["rute"]
            paket = sebelum["paket"]
            assert isinstance(chain_awal, list) and isinstance(rute, dict) and paket is not None

            lines.append(f"Resi   : {resi} ({paket.nama_barang} -> {paket.gedung_tujuan})")
            lines.append(f"Bucket : [{idx:04d}] ({len(chain_awal)} node sebelum hapus)")
            lines.append(f"Awal   : {' -> '.join(chain_awal)} -> None")
            if rute["found"] and isinstance(rute["path"], list):
                lines.append(
                    f"BFS    : {' -> '.join(rute['path'])} ({rute['hops']} transit, {rute['total_distance']} m)"
                )

            if aksi == "Selesai":
                entry = self.system.selesaikan_paket(resi)
            else:
                entry = self.system.batalkan_paket(resi)

            chain_akhir = self.system.hash_table.get_bucket_chain(idx)
            akhir_str = " -> ".join(chain_akhir) + " -> None" if chain_akhir else "(kosong)"
            lines.append(f"Aksi   : [{entry.status_akhir}] -> Push Stack & Delete HashTable")
            lines.append(f"Akhir  : {akhir_str} ({len(chain_akhir)} node tersisa)\n")

        self._set_text_widget(self._txt_demo, "\n".join(lines))
        self._refresh_all_kpis()
        self._refresh_statistik_view()
        self._refresh_riwayat_table()
        self._refresh_antrean_table()
        self.toast.show(
            "Mode Demo Otomatis selesai! Cek hasil 3 skenario di panel demo & tab Riwayat.",
            "success",
        )

    # ------------------------------------------------------------------
    # Utility
    # ------------------------------------------------------------------

    # Fungsi: Mengganti isi widget Text dalam mode baca-saja.
    def _set_text_widget(self, widget: tk.Text, content: str) -> None:
        widget.configure(state="normal")
        widget.delete("1.0", "end")
        widget.insert("1.0", content)
        widget.configure(state="disabled")
