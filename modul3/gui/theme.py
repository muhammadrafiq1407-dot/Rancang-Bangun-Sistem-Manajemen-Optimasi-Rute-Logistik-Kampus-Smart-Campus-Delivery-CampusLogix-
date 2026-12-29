from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import Callable, Optional, Sequence

# =============================================================================
# Design Tokens — Vibrant Light Mode (gradasi Indigo → Violet → Pink)
# =============================================================================

BG_APP = "#F3F4FB"          # Lavender-gray lembut
BG_SURFACE = "#FFFFFF"      # Permukaan kartu
BG_SUBTLE = "#F5F3FF"       # Violet 50
BG_HEADER = "#4F46E5"       # Indigo 600 (fallback header)
BORDER = "#E4E2F5"
BORDER_STRONG = "#C7C3EA"

TEXT_PRIMARY = "#1E1B4B"    # Indigo 950
TEXT_SECONDARY = "#4C4A6B"
TEXT_MUTED = "#6B6A8A"
TEXT_INVERSE = "#FFFFFF"

PRIMARY = "#6D28D9"         # Violet 700
PRIMARY_HOVER = "#5B21B6"   # Violet 800
PRIMARY_LIGHT = "#F3EEFF"
PRIMARY_BORDER = "#D8CCFB"

SUCCESS = "#059669"         # Emerald 600
SUCCESS_HOVER = "#047857"
SUCCESS_BG = "#D1FAE5"
SUCCESS_BORDER = "#6EE7B7"

WARNING = "#EA580C"         # Orange 600
WARNING_HOVER = "#C2410C"
WARNING_BG = "#FFEDD5"
WARNING_BORDER = "#FDBA74"

DANGER = "#E11D48"          # Rose 600
DANGER_HOVER = "#BE123C"
DANGER_BG = "#FFE4E6"
DANGER_BORDER = "#FDA4AF"

INFO_BG = "#E0F2FE"
INFO_TEXT = "#0369A1"
INFO_BORDER = "#7DD3FC"

# Warna aksen per bagian (tab, KPI, kartu)
ACCENT_INDIGO = "#4F46E5"
ACCENT_VIOLET = "#7C3AED"
ACCENT_FUCHSIA = "#C026D3"
ACCENT_PINK = "#DB2777"
ACCENT_ROSE = "#E11D48"
ACCENT_ORANGE = "#EA580C"
ACCENT_AMBER = "#D97706"
ACCENT_EMERALD = "#059669"
ACCENT_TEAL = "#0D9488"
ACCENT_CYAN = "#0891B2"
ACCENT_SKY = "#0284C7"

# Gradasi utama header
HEADER_GRADIENT: tuple[str, ...] = ("#4338CA", "#7C3AED", "#C026D3", "#DB2777")

# Skala warna "berat" — dipakai untuk bobot jarak edge graf (meter) dan berat paket (kg)
# Hijau zamrud → Cyan → Indigo → Fuchsia → Rose → Oranye
WEIGHT_GRADIENT: tuple[str, ...] = (
    "#10B981",
    "#06B6D4",
    "#6366F1",
    "#A855F7",
    "#EC4899",
    "#F97316",
)

FONT_FAMILY = "Segoe UI"
FONT_MONO = "Consolas"

FONT_TITLE = (FONT_FAMILY, 18, "bold")
FONT_SUBTITLE = (FONT_FAMILY, 10)
FONT_SECTION = (FONT_FAMILY, 13, "bold")
FONT_CARD_TITLE = (FONT_FAMILY, 11, "bold")
FONT_KPI_LABEL = (FONT_FAMILY, 8, "bold")
FONT_KPI_VALUE = (FONT_FAMILY, 16, "bold")
FONT_KPI_SUB = (FONT_FAMILY, 8)
FONT_BODY = (FONT_FAMILY, 10)
FONT_BODY_BOLD = (FONT_FAMILY, 10, "bold")
FONT_LABEL = (FONT_FAMILY, 10, "bold")
FONT_SMALL = (FONT_FAMILY, 9)
FONT_BTN = (FONT_FAMILY, 10, "bold")
FONT_MONO_BODY = (FONT_MONO, 10)
FONT_MONO_SMALL = (FONT_MONO, 10)


# =============================================================================
# Utilitas warna
# =============================================================================

# Fungsi: Mengubah warna heksadesimal menjadi tuple RGB.
def _hex_to_rgb(color: str) -> tuple[int, int, int]:
    color = color.lstrip("#")
    return int(color[0:2], 16), int(color[2:4], 16), int(color[4:6], 16)


# Fungsi: Mengubah nilai RGB menjadi string heksadesimal.
def _rgb_to_hex(rgb: Sequence[float]) -> str:
    return "#%02X%02X%02X" % tuple(max(0, min(255, int(round(v)))) for v in rgb)


# Fungsi: Mencampur dua warna berdasarkan rasio t.
def blend(c1: str, c2: str, t: float) -> str:
    """Campur dua warna hex; t=0 → c1, t=1 → c2."""
    t = max(0.0, min(1.0, t))
    a, b = _hex_to_rgb(c1), _hex_to_rgb(c2)
    return _rgb_to_hex([a[i] + (b[i] - a[i]) * t for i in range(3)])


# Fungsi: Mencerahkan warna sebesar nilai tertentu.
def lighten(color: str, amount: float) -> str:
    return blend(color, "#FFFFFF", amount)


# Fungsi: Menggelapkan warna sebesar nilai tertentu.
def darken(color: str, amount: float) -> str:
    return blend(color, "#000000", amount)


# Fungsi: Mengambil warna interpolasi dari daftar gradasi.
def gradient_color(stops: Sequence[str], t: float) -> str:
    """Ambil warna pada posisi t (0..1) dari gradasi multi-stop."""
    if not stops:
        return "#000000"
    if len(stops) == 1:
        return stops[0]
    t = max(0.0, min(1.0, t))
    seg = t * (len(stops) - 1)
    i = min(int(seg), len(stops) - 2)
    return blend(stops[i], stops[i + 1], seg - i)


# Fungsi: Memilih warna berdasarkan bobot jarak pada rentang.
def weight_color(value: float, vmin: float, vmax: float) -> str:
    """Warna gradasi indah untuk sebuah nilai bobot/berat dalam rentang [vmin, vmax]."""
    if vmax <= vmin:
        return WEIGHT_GRADIENT[0]
    return gradient_color(WEIGHT_GRADIENT, (value - vmin) / (vmax - vmin))


# Kategori berat paket (kg): (batas_atas, label, warna_solid)
BERAT_KATEGORI: tuple[tuple[float, str, str], ...] = (
    (1.0, "Sangat Ringan", "#10B981"),
    (3.0, "Ringan", "#06B6D4"),
    (5.0, "Sedang", "#6366F1"),
    (10.0, "Berat", "#A855F7"),
    (20.0, "Sangat Berat", "#EC4899"),
    (float("inf"), "Ekstra Berat", "#F97316"),
)


# Fungsi: Menentukan kategori dan warna berdasarkan berat paket.
def berat_kategori(berat: float) -> tuple[int, str, str, str, str]:
    """Kembalikan (index, label, warna_solid, bg_lembut, fg_gelap) untuk berat paket."""
    for i, (batas, label, solid) in enumerate(BERAT_KATEGORI):
        if berat <= batas:
            return i, label, solid, lighten(solid, 0.84), darken(solid, 0.45)
    batas, label, solid = BERAT_KATEGORI[-1]
    return len(BERAT_KATEGORI) - 1, label, solid, lighten(solid, 0.84), darken(solid, 0.45)


# Fungsi: Mengembalikan teks rentang berat untuk indeks kategori.
def berat_range_text(index: int) -> str:
    lower = 0.0 if index == 0 else BERAT_KATEGORI[index - 1][0]
    upper = BERAT_KATEGORI[index][0]
    if upper == float("inf"):
        return f"> {lower:g} kg"
    return f"{lower:g}–{upper:g} kg"


# =============================================================================
# TTK Theme
# =============================================================================

# Fungsi: Menerapkan tema warna dan style ttk pada aplikasi.
def apply_theme(root: tk.Tk) -> ttk.Style:
    """Terapkan tema ttk berwarna di seluruh aplikasi."""
    root.configure(bg=BG_APP)
    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass

    style.configure(".", background=BG_APP, foreground=TEXT_PRIMARY, font=FONT_BODY)
    style.configure("TFrame", background=BG_APP)
    style.configure("Card.TFrame", background=BG_SURFACE)
    style.configure("TLabel", background=BG_APP, foreground=TEXT_PRIMARY, font=FONT_BODY)
    style.configure("Card.TLabel", background=BG_SURFACE, foreground=TEXT_PRIMARY, font=FONT_BODY)
    style.configure("Muted.TLabel", background=BG_SURFACE, foreground=TEXT_MUTED, font=FONT_SMALL)

    style.configure(
        "Modern.TEntry",
        fieldbackground="#FBFAFF",
        foreground=TEXT_PRIMARY,
        bordercolor=BORDER_STRONG,
        lightcolor=BORDER_STRONG,
        darkcolor=BORDER_STRONG,
        insertcolor=PRIMARY,
        padding=(10, 7),
    )
    style.map(
        "Modern.TEntry",
        bordercolor=[("focus", ACCENT_VIOLET)],
        lightcolor=[("focus", ACCENT_VIOLET)],
        fieldbackground=[("focus", "#FFFFFF")],
    )

    style.configure(
        "Modern.TCombobox",
        fieldbackground="#FBFAFF",
        background=BG_SURFACE,
        foreground=TEXT_PRIMARY,
        bordercolor=BORDER_STRONG,
        lightcolor=BORDER_STRONG,
        darkcolor=BORDER_STRONG,
        arrowcolor=ACCENT_VIOLET,
        padding=(8, 6),
    )
    style.map(
        "Modern.TCombobox",
        fieldbackground=[("readonly", "#FBFAFF")],
        foreground=[("readonly", TEXT_PRIMARY)],
        bordercolor=[("focus", ACCENT_VIOLET)],
        lightcolor=[("focus", ACCENT_VIOLET)],
        selectbackground=[("readonly", "#FBFAFF")],
        selectforeground=[("readonly", TEXT_PRIMARY)],
    )
    root.option_add("*TCombobox*Listbox.font", FONT_BODY)
    root.option_add("*TCombobox*Listbox.selectBackground", ACCENT_VIOLET)
    root.option_add("*TCombobox*Listbox.selectForeground", "#FFFFFF")

    # Treeview — header berwarna agar tabel jelas
    style.configure(
        "Modern.Treeview",
        background=BG_SURFACE,
        fieldbackground=BG_SURFACE,
        foreground=TEXT_PRIMARY,
        rowheight=30,
        bordercolor=BORDER,
        lightcolor=BORDER,
        darkcolor=BORDER,
        font=FONT_BODY,
    )
    style.configure(
        "Modern.Treeview.Heading",
        background="#4338CA",
        foreground="#FFFFFF",
        bordercolor="#4338CA",
        lightcolor="#4338CA",
        darkcolor="#4338CA",
        relief="flat",
        font=FONT_BODY_BOLD,
        padding=(8, 7),
    )
    style.map(
        "Modern.Treeview.Heading",
        background=[("active", "#6D28D9")],
        foreground=[("active", "#FFFFFF")],
    )
    style.map(
        "Modern.Treeview",
        background=[("selected", "#7C3AED")],
        foreground=[("selected", "#FFFFFF")],
    )

    for orient in ("Vertical", "Horizontal"):
        style.configure(
            f"Modern.{orient}.TScrollbar",
            background="#C4B5FD",
            troughcolor=BG_SUBTLE,
            bordercolor=BG_SUBTLE,
            arrowcolor=ACCENT_VIOLET,
            gripcount=0,
            width=11,
        )
        style.map(f"Modern.{orient}.TScrollbar", background=[("active", "#A78BFA")])

    style.configure(
        "Accent.Horizontal.TProgressbar",
        background=ACCENT_FUCHSIA,
        troughcolor="#EDE9FE",
        bordercolor="#EDE9FE",
        lightcolor=ACCENT_FUCHSIA,
        darkcolor=ACCENT_VIOLET,
        thickness=4,
    )

    return style


# Fungsi: Mengatur warna tag baris pada tabel Treeview.
def configure_treeview_tags(tree: ttk.Treeview) -> None:
    """Tag baris semantik untuk tabel (status & kategori berat)."""
    tree.tag_configure("odd", background=BG_SURFACE)
    tree.tag_configure("even", background="#F8F7FE")
    tree.tag_configure("status_selesai", background=SUCCESS_BG, foreground="#065F46")
    tree.tag_configure("status_dibatalkan", background=DANGER_BG, foreground="#9F1239")
    tree.tag_configure("status_proses", background=WARNING_BG, foreground="#9A3412")
    tree.tag_configure("status_kirim", background="#EDE9FE", foreground="#5B21B6")
    tree.tag_configure("status_stale", background="#F1F0F7", foreground=TEXT_MUTED)
    for i, (_batas, _label, solid) in enumerate(BERAT_KATEGORI):
        tree.tag_configure(
            f"berat_{i}", background=lighten(solid, 0.86), foreground=darken(solid, 0.5)
        )


# =============================================================================
# Widgets
# =============================================================================

# Fungsi: Tombol kustom dengan efek warna saat hover.
class HoverButton(tk.Button):
    """Tombol flat modern dengan efek hover & varian warna."""

    VARIANTS = {
        "primary": (ACCENT_VIOLET, PRIMARY_HOVER, TEXT_INVERSE, ACCENT_VIOLET),
        "secondary": (BG_SURFACE, "#EDE9FE", "#4C1D95", BORDER_STRONG),
        "success": (SUCCESS, SUCCESS_HOVER, TEXT_INVERSE, SUCCESS),
        "warning": (WARNING, WARNING_HOVER, TEXT_INVERSE, WARNING),
        "danger": (DANGER, DANGER_HOVER, TEXT_INVERSE, DANGER),
        "info": (ACCENT_CYAN, "#0E7490", TEXT_INVERSE, ACCENT_CYAN),
        "pink": (ACCENT_PINK, "#BE185D", TEXT_INVERSE, ACCENT_PINK),
        "ghost": (BG_SUBTLE, "#EDE9FE", TEXT_SECONDARY, BG_SUBTLE),
        "glass": ("#FFFFFF", "#F5F3FF", "#4C1D95", "#FFFFFF"),
    }

    # Fungsi: Menginisialisasi widget dan komponen awalnya.
    def __init__(
        self,
        parent: tk.Widget,
        text: str,
        command: Optional[Callable[[], None]] = None,
        variant: str = "primary",
        padx: int = 14,
        pady: int = 7,
        font: tuple = FONT_BTN,
        **kwargs,
    ) -> None:
        bg, hover_bg, fg, border_color = self.VARIANTS.get(variant, self.VARIANTS["primary"])
        self._base_bg = bg
        self._hover_bg = hover_bg
        self._base_fg = fg
        self._disabled_bg = "#ECEAF5"
        self._disabled_fg = "#A09EBB"
        self._is_enabled = True

        super().__init__(
            parent,
            text=text,
            command=command,
            bg=bg,
            fg=fg,
            activebackground=hover_bg,
            activeforeground=fg,
            relief="flat",
            bd=0,
            highlightthickness=1,
            highlightbackground=border_color,
            highlightcolor=ACCENT_VIOLET,
            padx=padx,
            pady=pady,
            font=font,
            cursor="hand2",
            disabledforeground=self._disabled_fg,
            **kwargs,
        )
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)

    # Fungsi: Mengubah warna tombol saat kursor masuk.
    def _on_enter(self, _event: tk.Event) -> None:
        if self._is_enabled and str(self["state"]) != "disabled":
            self.configure(bg=self._hover_bg)

    # Fungsi: Mengembalikan warna tombol saat kursor keluar.
    def _on_leave(self, _event: tk.Event) -> None:
        if self._is_enabled and str(self["state"]) != "disabled":
            self.configure(bg=self._base_bg)

    # Fungsi: Mengaktifkan atau menonaktifkan tombol.
    def set_enabled(self, enabled: bool) -> None:
        self._is_enabled = enabled
        if enabled:
            self.configure(state="normal", bg=self._base_bg, fg=self._base_fg, cursor="hand2")
        else:
            self.configure(state="disabled", bg=self._disabled_bg, fg=self._disabled_fg, cursor="arrow")


# Fungsi: Canvas horizontal dengan latar belakang gradasi warna.
class GradientStrip(tk.Canvas):
    """Kanvas tipis berisi gradasi horizontal (untuk aksen kartu/legenda)."""

    # Fungsi: Menginisialisasi widget dan komponen awalnya.
    def __init__(
        self,
        parent: tk.Widget,
        stops: Sequence[str],
        height: int = 4,
        bg: str = BG_SURFACE,
        **kwargs,
    ) -> None:
        super().__init__(parent, height=height, bg=bg, highlightthickness=0, bd=0, **kwargs)
        self._stops = tuple(stops)
        self.bind("<Configure>", lambda _e: self.redraw())

    # Fungsi: Memperbarui daftar warna gradasi lalu menggambar ulang.
    def set_stops(self, stops: Sequence[str]) -> None:
        self._stops = tuple(stops)
        self.redraw()

    # Fungsi: Menggambar ulang isi canvas sesuai ukuran terbaru.
    def redraw(self) -> None:
        self.delete("all")
        w = max(self.winfo_width(), 2)
        h = max(self.winfo_height(), 1)
        step = 2
        for x in range(0, w, step):
            color = gradient_color(self._stops, x / max(w - 1, 1))
            self.create_rectangle(x, 0, x + step, h, fill=color, outline="")


# Fungsi: Kontainer kartu dengan border dan opsional header.
class Card(tk.Frame):
    """Kartu putih dengan garis aksen gradasi dan judul bertanda warna."""

    # Fungsi: Menginisialisasi widget dan komponen awalnya.
    def __init__(
        self,
        parent: tk.Widget,
        title: Optional[str] = None,
        subtitle: Optional[str] = None,
        padding: int = 16,
        accent: Optional[str] = None,
        **kwargs,
    ) -> None:
        super().__init__(
            parent,
            bg=BG_SURFACE,
            highlightbackground=BORDER,
            highlightthickness=1,
            bd=0,
            **kwargs,
        )
        if accent:
            GradientStrip(self, (accent, lighten(accent, 0.55)), height=3).pack(fill="x")

        self.body = tk.Frame(self, bg=BG_SURFACE)
        self.body.pack(fill="both", expand=True, padx=padding, pady=padding)

        if title:
            header = tk.Frame(self.body, bg=BG_SURFACE)
            header.pack(fill="x", pady=(0, 8))
            dot_color = accent or ACCENT_VIOLET
            tk.Frame(header, bg=dot_color, width=4, height=18).pack(side="left", padx=(0, 8))
            tk.Label(
                header,
                text=title,
                bg=BG_SURFACE,
                fg=TEXT_PRIMARY,
                font=FONT_CARD_TITLE,
                anchor="w",
            ).pack(side="left")
            if subtitle:
                tk.Label(
                    header,
                    text=subtitle,
                    bg=lighten(dot_color, 0.9),
                    fg=darken(dot_color, 0.25),
                    font=FONT_SMALL,
                    padx=8,
                    pady=2,
                    anchor="e",
                ).pack(side="right")


# Fungsi: Kartu ringkasan metrik KPI beserta subteks.
class KpiCard(tk.Frame):
    """Kartu metrik berwarna dengan ikon bulat & strip gradasi."""

    # Fungsi: Menginisialisasi widget dan komponen awalnya.
    def __init__(
        self,
        parent: tk.Widget,
        label: str,
        value: str = "—",
        subtext: str = "",
        accent: str = PRIMARY,
        icon: str = "●",
    ) -> None:
        tint = lighten(accent, 0.93)
        super().__init__(parent, bg=tint, highlightbackground=lighten(accent, 0.7), highlightthickness=1, bd=0)
        GradientStrip(self, (accent, lighten(accent, 0.45)), height=4, bg=tint).pack(fill="x")

        inner = tk.Frame(self, bg=tint, padx=12, pady=6)
        inner.pack(fill="both", expand=True)

        icon_lbl = tk.Label(
            inner,
            text=icon,
            bg=accent,
            fg="#FFFFFF",
            font=(FONT_FAMILY, 12, "bold"),
            width=2,
            pady=1,
        )
        icon_lbl.pack(side="left", padx=(0, 12), anchor="center")

        text_col = tk.Frame(inner, bg=tint)
        text_col.pack(side="left", fill="both", expand=True)

        self._label = tk.Label(
            text_col, text=label.upper(), bg=tint, fg=darken(accent, 0.2), font=FONT_KPI_LABEL, anchor="w"
        )
        self._label.pack(fill="x")
        self._value = tk.Label(
            text_col, text=value, bg=tint, fg=darken(accent, 0.35), font=FONT_KPI_VALUE, anchor="w"
        )
        self._value.pack(fill="x")
        self._sub = tk.Label(text_col, text=subtext, bg=tint, fg=TEXT_SECONDARY, font=FONT_KPI_SUB, anchor="w")
        self._sub.pack(fill="x")

    # Fungsi: Memperbarui nilai dan subteks metrik pada kartu.
    def update_metric(self, value: str, subtext: Optional[str] = None) -> None:
        self._value.configure(text=value)
        if subtext is not None:
            self._sub.configure(text=subtext)


# Fungsi: Banner notifikasi sementara di bagian atas/bawah layar.
class ToastBanner(tk.Frame):
    """Banner notifikasi inline dengan auto-dismiss."""

    STYLES = {
        "info": (INFO_BG, INFO_TEXT, INFO_BORDER, "i", ACCENT_SKY),
        "success": (SUCCESS_BG, "#065F46", SUCCESS_BORDER, "✓", SUCCESS),
        "warning": (WARNING_BG, "#9A3412", WARNING_BORDER, "!", WARNING),
        "error": (DANGER_BG, "#9F1239", DANGER_BORDER, "✕", DANGER),
    }

    # Fungsi: Menginisialisasi widget dan komponen awalnya.
    def __init__(self, parent: tk.Widget) -> None:
        super().__init__(parent, bg=BG_APP)
        self._after_id: Optional[str] = None

        self._box = tk.Frame(self, bg=INFO_BG, highlightbackground=INFO_BORDER, highlightthickness=1)
        self._stripe = tk.Frame(self._box, bg=ACCENT_SKY, width=5)
        self._stripe.pack(side="left", fill="y")

        self._icon = tk.Label(
            self._box, text="i", bg=ACCENT_SKY, fg="#FFFFFF", font=FONT_BODY_BOLD, width=2
        )
        self._icon.pack(side="left", padx=(10, 6), pady=4)

        self._message = tk.Label(
            self._box,
            text="",
            bg=INFO_BG,
            fg=INFO_TEXT,
            font=FONT_BODY_BOLD,
            anchor="w",
            justify="left",
            wraplength=1000,
        )
        self._message.pack(side="left", fill="x", expand=True, padx=(4, 8), pady=4)

        self._close_btn = tk.Label(
            self._box, text="✕", bg=INFO_BG, fg=INFO_TEXT, font=FONT_SMALL, cursor="hand2", padx=8
        )
        self._close_btn.pack(side="right")
        self._close_btn.bind("<Button-1>", lambda _e: self.hide())

    # Fungsi: Menampilkan pesan notifikasi sesuai level dan durasi.
    def show(self, message: str, level: str = "info", duration_ms: int = 6000) -> None:
        if self._after_id is not None:
            self.after_cancel(self._after_id)
            self._after_id = None

        bg, fg, border, icon, solid = self.STYLES.get(level, self.STYLES["info"])
        self._box.configure(bg=bg, highlightbackground=border)
        self._stripe.configure(bg=solid)
        self._icon.configure(text=icon, bg=solid, fg="#FFFFFF")
        self._message.configure(text=message, bg=bg, fg=fg)
        self._close_btn.configure(bg=bg, fg=fg)

        if not self._box.winfo_ismapped():
            self._box.pack(fill="x")

        if duration_ms > 0:
            self._after_id = self.after(duration_ms, self.hide)

    # Fungsi: Menyembunyikan banner notifikasi.
    def hide(self) -> None:
        if self._after_id is not None:
            self.after_cancel(self._after_id)
            self._after_id = None
        if self._box.winfo_ismapped():
            self._box.pack_forget()
