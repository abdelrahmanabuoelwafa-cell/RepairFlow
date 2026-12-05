"""Reusable Tkinter theme, forms, and Figma-inspired management views."""

import csv
import ctypes
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
import re
import sys
import tkinter as tk
from tkinter import filedialog
from tkinter import font as tkfont
from tkinter import messagebox, ttk
from uuid import uuid4

import database
import queries

APP_NAME = "RepairFlow"
CURRENCY_CODE = "EGP"
DATE_DISPLAY_FORMAT = "%d/%m/%Y"

PALETTE = {
    "bg": "#F8FAFC",
    "surface": "#FFFFFF",
    "surface_alt": "#F1F5F9",
    "surface_hover": "#EFF6FF",
    "border": "#E2E8F0",
    "border_strong": "#CBD5E1",
    "sidebar_bg": "#0B1120",
    "sidebar_hover": "#1E293B",
    "sidebar_active": "#1D4ED8",
    "sidebar_text": "#CBD5E1",
    "sidebar_muted": "#64748B",
    "sidebar_sep": "#1E293B",
    "header_bg": "#0F172A",
    "header_fg": "#F8FAFC",
    "header_sub": "#94A3B8",
    "text": "#0F172A",
    "text_secondary": "#475569",
    "muted": "#64748B",
    "primary": "#2563EB",
    "primary_hover": "#1D4ED8",
    "primary_soft": "#DBEAFE",
    "danger": "#EF4444",
    "danger_hover": "#DC2626",
    "danger_soft": "#FEF2F2",
    "danger_border": "#FECACA",
    "danger_text": "#B91C1C",
    "success": "#10B981",
    "success_soft": "#ECFDF5",
    "success_text": "#047857",
    "warning": "#F59E0B",
    "warning_soft": "#FFFBEB",
    "warning_text": "#B45309",
    "purple": "#7C3AED",
    "purple_soft": "#F5F3FF",
    "secondary": "#F1F5F9",
    "secondary_hover": "#E2E8F0",
    "table_head_bg": "#EEF3F9",
    "table_head_fg": "#334155",
    "table_head_hover": "#E2E9F4",
    "row_alt": "#F8FAFC",
    "select_bg": "#E0EDFF",
    "select_fg": "#1D4ED8",
    "hero_top": "#0A1224",
    "hero_bottom": "#1E3A8A",
    "hero_glow": "#2563EB",
    "hero_panel": "#0B1730",
    "hero_panel_border": "#31508F",
    "hero_title": "#FFFFFF",
    "hero_sub": "#BFDBFE",
    "hero_muted": "#7FA8E8",
    "hero_accent": "#38BDF8",
    "hero_accent_hover": "#7DD3FC",
}

FONT_FAMILY = "Segoe UI" if sys.platform == "win32" else "TkDefaultFont"


def _hex_to_rgb(color):
    """Convert a #RRGGBB color string into an (r, g, b) tuple."""
    return tuple(int(color[index : index + 2], 16) for index in (1, 3, 5))


def mix_colors(start, end, ratio):
    """Blend two hex colors, where ratio 0 returns start and 1 returns end."""
    ratio = min(max(ratio, 0.0), 1.0)
    start_rgb = _hex_to_rgb(start)
    end_rgb = _hex_to_rgb(end)
    blended = tuple(
        int(round(start_rgb[i] + (end_rgb[i] - start_rgb[i]) * ratio))
        for i in range(3)
    )
    return "#%02X%02X%02X" % blended


def paint_vertical_gradient(canvas, start, end, tag="bg"):
    """Paint a smooth vertical gradient behind the canvas contents."""
    width = canvas.winfo_width() or 1200
    height = canvas.winfo_height() or 100
    canvas.delete(tag)
    for y in range(height):
        ratio = y / (height - 1) if height > 1 else 0.0
        canvas.create_rectangle(
            0,
            y,
            width,
            y + 1,
            outline="",
            fill=mix_colors(start, end, ratio),
            tags=tag,
        )
    canvas.tag_lower(tag)


def paint_horizontal_gradient(canvas, start, end, tag="bg"):
    """Paint a smooth horizontal gradient inside a short accent strip."""
    width = canvas.winfo_width() or 200
    height = canvas.winfo_height() or 3
    canvas.delete(tag)
    for x in range(width):
        ratio = x / (width - 1) if width > 1 else 0.0
        canvas.create_rectangle(
            x,
            0,
            x + 1,
            height,
            outline="",
            fill=mix_colors(start, end, ratio),
            tags=tag,
        )
    canvas.tag_lower(tag)


def enable_dpi_awareness():
    """Enable crisp High-DPI rendering on Windows before creating Tk windows."""
    if sys.platform != "win32":
        return
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass


def apply_theme(root):
    """Configure a cohesive, Figma-inspired High-DPI ttk theme."""
    if getattr(root, "_theme_applied", False):
        return
    root._theme_applied = True

    style = ttk.Style(root)
    if "clam" in style.theme_names():
        style.theme_use("clam")

    root.configure(bg=PALETTE["bg"])
    root.option_add("*TCombobox*Listbox.background", PALETTE["surface"])
    root.option_add("*TCombobox*Listbox.foreground", PALETTE["text"])
    root.option_add("*TCombobox*Listbox.selectBackground", PALETTE["select_bg"])
    root.option_add("*TCombobox*Listbox.selectForeground", PALETTE["select_fg"])
    root.option_add("*TCombobox*Listbox.font", (FONT_FAMILY, 10))
    root.option_add("*Menu.background", PALETTE["surface"])
    root.option_add("*Menu.foreground", PALETTE["text"])
    root.option_add("*Menu.activeBackground", PALETTE["primary"])
    root.option_add("*Menu.activeForeground", "#FFFFFF")

    base_font = (FONT_FAMILY, 10)
    bold_font = (FONT_FAMILY, 10, "bold")

    style.configure(".", font=base_font, background=PALETTE["bg"], foreground=PALETTE["text"])
    style.configure("TFrame", background=PALETTE["bg"])
    style.configure("Card.TFrame", background=PALETTE["surface"], relief="flat")
    style.configure("Header.TFrame", background=PALETTE["header_bg"])

    style.configure("TLabel", background=PALETTE["bg"], foreground=PALETTE["text"], font=base_font)
    style.configure("Card.TLabel", background=PALETTE["surface"], foreground=PALETTE["text"], font=base_font)
    style.configure("FormLabel.TLabel", background=PALETTE["surface"], foreground=PALETTE["text"], font=bold_font)
    style.configure("Muted.TLabel", background=PALETTE["bg"], foreground=PALETTE["muted"], font=(FONT_FAMILY, 9))
    style.configure("PageTitle.TLabel", background=PALETTE["bg"], foreground=PALETTE["text"], font=(FONT_FAMILY, 18, "bold"))
    style.configure("PageSub.TLabel", background=PALETTE["bg"], foreground=PALETTE["muted"], font=(FONT_FAMILY, 10))
    style.configure("HeaderTitle.TLabel", background=PALETTE["header_bg"], foreground=PALETTE["header_fg"], font=(FONT_FAMILY, 14, "bold"))
    style.configure("HeaderSub.TLabel", background=PALETTE["header_bg"], foreground=PALETTE["header_sub"], font=(FONT_FAMILY, 9))

    style.configure(
        "TButton",
        font=(FONT_FAMILY, 9, "bold"),
        padding=(14, 8),
        background=PALETTE["surface"],
        foreground=PALETTE["text_secondary"],
        bordercolor=PALETTE["border_strong"],
        borderwidth=1,
        relief="flat",
        focusthickness=0,
    )
    style.map(
        "TButton",
        background=[
            ("disabled", PALETTE["surface_alt"]),
            ("active", PALETTE["secondary_hover"]),
            ("pressed", PALETTE["secondary_hover"]),
        ],
        foreground=[("disabled", "#94A3B8"), ("active", PALETTE["text"])],
    )

    style.configure(
        "Primary.TButton",
        font=(FONT_FAMILY, 9, "bold"),
        padding=(16, 8),
        background=PALETTE["primary"],
        foreground="#FFFFFF",
        borderwidth=0,
    )
    style.map(
        "Primary.TButton",
        background=[
            ("disabled", PALETTE["border_strong"]),
            ("active", PALETTE["primary_hover"]),
            ("pressed", PALETTE["primary_hover"]),
        ],
        foreground=[("disabled", "#FFFFFF"), ("active", "#FFFFFF")],
    )

    style.configure(
        "Danger.TButton",
        font=(FONT_FAMILY, 9, "bold"),
        padding=(14, 8),
        background=PALETTE["danger_soft"],
        foreground=PALETTE["danger_text"],
        bordercolor=PALETTE["danger_border"],
        borderwidth=1,
    )
    style.map(
        "Danger.TButton",
        background=[
            ("disabled", PALETTE["surface_alt"]),
            ("active", PALETTE["danger"]),
            ("pressed", PALETTE["danger_hover"]),
        ],
        foreground=[
            ("disabled", "#94A3B8"),
            ("active", "#FFFFFF"),
            ("pressed", "#FFFFFF"),
        ],
    )

    style.configure(
        "Secondary.TButton",
        font=(FONT_FAMILY, 9, "bold"),
        padding=(14, 8),
        background=PALETTE["surface_alt"],
        foreground=PALETTE["text_secondary"],
        bordercolor=PALETTE["border_strong"],
        borderwidth=1,
        relief="flat",
        focusthickness=0,
    )
    style.map(
        "Secondary.TButton",
        background=[
            ("disabled", PALETTE["surface_alt"]),
            ("active", PALETTE["secondary_hover"]),
            ("pressed", PALETTE["secondary_hover"]),
        ],
        foreground=[("disabled", "#94A3B8"), ("active", PALETTE["text"])],
    )

    style.configure(
        "Small.TButton",
        font=(FONT_FAMILY, 8, "bold"),
        padding=(9, 4),
        background=PALETTE["surface_alt"],
        foreground=PALETTE["text_secondary"],
        bordercolor=PALETTE["border_strong"],
        borderwidth=1,
        relief="flat",
        focusthickness=0,
    )
    style.map(
        "Small.TButton",
        background=[("active", PALETTE["secondary_hover"])],
        foreground=[("active", PALETTE["text"])],
    )

    style.configure(
        "Hero.TButton",
        font=(FONT_FAMILY, 9, "bold"),
        padding=(12, 7),
        background="#FFFFFF",
        foreground=PALETTE["text"],
        bordercolor="#DCE6F5",
        borderwidth=1,
        relief="flat",
        focusthickness=0,
    )
    style.map(
        "Hero.TButton",
        background=[("active", "#E8F0FF"), ("pressed", "#DCE8FF")],
        foreground=[("active", PALETTE["primary_hover"])],
    )

    style.configure(
        "Glow.TButton",
        font=(FONT_FAMILY, 9, "bold"),
        padding=(14, 7),
        background=PALETTE["hero_accent"],
        foreground="#08203F",
        borderwidth=0,
        relief="flat",
        focusthickness=0,
    )
    style.map(
        "Glow.TButton",
        background=[
            ("active", PALETTE["hero_accent_hover"]),
            ("pressed", PALETTE["hero_accent_hover"]),
        ],
        foreground=[("active", "#08203F")],
    )

    style.configure(
        "TEntry",
        fieldbackground=PALETTE["surface"],
        foreground=PALETTE["text"],
        bordercolor=PALETTE["border_strong"],
        lightcolor=PALETTE["border"],
        darkcolor=PALETTE["border"],
        padding=(10, 7),
    )
    style.map(
        "TEntry",
        bordercolor=[("focus", PALETTE["primary"])],
        lightcolor=[("focus", PALETTE["primary"])],
        darkcolor=[("focus", PALETTE["primary"])],
    )
    style.configure(
        "Placeholder.TEntry",
        fieldbackground=PALETTE["surface"],
        foreground=PALETTE["muted"],
        bordercolor=PALETTE["border_strong"],
        lightcolor=PALETTE["border"],
        darkcolor=PALETTE["border"],
        padding=(10, 7),
    )
    style.configure(
        "TCombobox",
        fieldbackground=PALETTE["surface"],
        background=PALETTE["surface"],
        foreground=PALETTE["text"],
        bordercolor=PALETTE["border_strong"],
        arrowcolor=PALETTE["muted"],
        arrowsize=14,
        padding=(10, 6),
    )
    style.map(
        "TCombobox",
        fieldbackground=[("readonly", PALETTE["surface"]), ("disabled", PALETTE["surface_alt"])],
        foreground=[("readonly", PALETTE["text"]), ("disabled", PALETTE["muted"])],
        selectbackground=[("readonly", PALETTE["surface"])],
        selectforeground=[("readonly", PALETTE["text"])],
        bordercolor=[("focus", PALETTE["primary"])],
        arrowcolor=[("active", PALETTE["primary"])],
    )

    style.configure(
        "Treeview",
        background=PALETTE["surface"],
        fieldbackground=PALETTE["surface"],
        foreground=PALETTE["text"],
        rowheight=42,
        borderwidth=0,
        relief="flat",
        font=base_font,
    )
    style.configure(
        "Treeview.Heading",
        background=PALETTE["table_head_bg"],
        foreground=PALETTE["text"],
        font=(FONT_FAMILY, 10, "bold"),
        padding=(14, 11),
        borderwidth=1,
        relief="flat",
    )
    style.configure(
        "Dashboard.Treeview",
        rowheight=26,
        font=(FONT_FAMILY, 9),
    )
    style.configure(
        "Dashboard.Treeview.Heading",
        font=(FONT_FAMILY, 8, "bold"),
        padding=(8, 7),
    )
    style.map(
        "Treeview.Heading",
        background=[("active", PALETTE["table_head_hover"])],
    )
    style.map(
        "Treeview",
        background=[("selected", PALETTE["select_bg"])],
        foreground=[("selected", PALETTE["select_fg"])],
    )

    style.configure(
        "Vertical.TScrollbar",
        background=PALETTE["border_strong"],
        troughcolor=PALETTE["surface"],
        bordercolor=PALETTE["surface"],
        borderwidth=0,
        arrowsize=12,
    )
    style.configure(
        "Horizontal.TScrollbar",
        background=PALETTE["border_strong"],
        troughcolor=PALETTE["surface"],
        bordercolor=PALETTE["surface"],
        borderwidth=0,
        arrowsize=12,
    )


def center_window(window, parent=None):
    """Center a window on its parent or on the screen."""
    window.update_idletasks()
    width = window.winfo_width()
    height = window.winfo_height()
    if parent is not None and parent.winfo_ismapped():
        x = parent.winfo_rootx() + max((parent.winfo_width() - width) // 2, 0)
        y = parent.winfo_rooty() + max((parent.winfo_height() - height) // 2, 0)
    else:
        x = max((window.winfo_screenwidth() - width) // 2, 0)
        y = max((window.winfo_screenheight() - height) // 2, 0)
    window.geometry(f"+{x}+{y}")


def format_currency(value):
    """Format a numeric value using the application currency code."""
    try:
        return f"{CURRENCY_CODE} {Decimal(str(value)):,.2f}"
    except (InvalidOperation, ValueError):
        return str(value)


def _format_cell(value, cell_format=None, is_status=False):
    """Format a raw database value for display without changing sort order."""
    if value is None:
        return ""
    if is_status:
        return f"●  {value}"
    if cell_format == "currency":
        return format_currency(value)
    if cell_format == "date":
        if isinstance(value, date):
            return value.strftime(DATE_DISPLAY_FORMAT)
        return str(value)
    if cell_format == "int":
        try:
            return f"{int(value):,}"
        except (TypeError, ValueError):
            return str(value)
    return str(value)


def _auto_fit_columns(
    tree, display_columns, records, column_formats=None, status_column=None
):
    """Center and auto-fit Treeview column widths across the available table width."""
    body_font = tkfont.Font(family=FONT_FAMILY, size=10)
    head_font = tkfont.Font(family=FONT_FAMILY, size=10, weight="bold")
    sample = records[:100]
    column_formats = column_formats or {}

    widths = []
    for name, label in display_columns:
        max_px = head_font.measure(f"{label}  ▲") + 28
        for record in sample:
            text = _format_cell(
                record[name],
                column_formats.get(name),
                is_status=(name == status_column),
            )
            px = body_font.measure(text) + 20
            if px > max_px:
                max_px = px
        widths.append(max(120, min(max_px, 340)))

    tree.update_idletasks()
    avail_width = max(tree.winfo_width() - 20, 760)
    total_width = sum(widths)
    if total_width < avail_width and widths:
        extra = (avail_width - total_width) // len(widths)
        widths = [w + extra for w in widths]

    for (name, _label), width in zip(display_columns, widths):
        tree.column(name, width=width, minwidth=100, stretch=True)


def _count_dependents(config, record_id):
    """Return a list of (label, count) for rows that will cascade on delete."""
    dependents = []
    for dependent in config.get("dependents", []):
        try:
            row = database.fetch_one(dependent["query"], (record_id,))
        except database.DatabaseError:
            continue
        count = int(row["cnt"]) if row and row.get("cnt") is not None else 0
        if count:
            dependents.append((dependent["label"], count))
    return dependents


def build_entity_view(parent, config, dialog_parent=None, on_connection=None):
    """Build a modern CRUD view inside any container frame or window."""
    root_win = dialog_parent or parent.winfo_toplevel()
    apply_theme(root_win.winfo_toplevel())

    view = tk.Frame(parent, bg=PALETTE["bg"])

    title_text = config["title"]
    singular = config["singular"]
    plural = config.get("plural", title_text.lower())
    display_columns = config["display_columns"]
    column_names = [name for name, _label in display_columns]
    id_column = config["id_column"]
    status_column = config.get("status_column")
    status_styles = config.get("status_styles", {})
    status_groups = config.get("status_groups", {})
    column_formats = config.get("column_formats", {})
    column_anchors = config.get("column_anchors", {})
    accent = config.get("accent", PALETTE["primary"])
    icon_text = config.get("icon")
    accent_tint = mix_colors(accent, "#FFFFFF", 0.88)

    def notify_connection(connected):
        if on_connection is not None:
            on_connection(connected)

    # ------------------------------------------------------------------ header
    top_bar = tk.Frame(view, bg=PALETTE["bg"])
    top_bar.pack(fill="x", padx=28, pady=(22, 14))

    title_col = tk.Frame(top_bar, bg=PALETTE["bg"])
    title_col.pack(side="left", fill="x", expand=True)

    title_row = tk.Frame(title_col, bg=PALETTE["bg"])
    title_row.pack(anchor="w")
    if icon_text:
        tk.Label(
            title_row,
            text=icon_text,
            font=(FONT_FAMILY, 9, "bold"),
            bg=accent_tint,
            fg=accent,
            width=3,
            pady=4,
        ).pack(side="left", padx=(0, 10))
    tk.Label(
        title_row,
        text=title_text,
        font=(FONT_FAMILY, 20, "bold"),
        bg=PALETTE["bg"],
        fg=PALETTE["text"],
    ).pack(side="left")
    count_chip = tk.Label(
        title_row,
        text="0",
        font=(FONT_FAMILY, 8, "bold"),
        bg=accent_tint,
        fg=accent,
        padx=8,
        pady=2,
    )
    count_chip.pack(side="left", padx=(10, 0), pady=(7, 0))

    status_text = tk.StringVar(value="Loading records from SQL Server…")
    status_label = tk.Label(
        title_col,
        textvariable=status_text,
        font=(FONT_FAMILY, 10),
        bg=PALETTE["bg"],
        fg=PALETTE["muted"],
        anchor="w",
    )
    status_label.pack(anchor="w", pady=(2, 0))

    right_controls = tk.Frame(top_bar, bg=PALETTE["bg"])
    right_controls.pack(side="right", anchor="center")

    # ------------------------------------------------------------------ search
    search_box = tk.Frame(
        right_controls,
        bg=PALETTE["surface"],
        highlightbackground=PALETTE["border_strong"],
        highlightthickness=1,
        padx=10,
        pady=5,
    )
    search_box.pack(side="left", padx=(0, 10))
    tk.Label(
        search_box,
        text="⌕",
        font=(FONT_FAMILY, 11),
        bg=PALETTE["surface"],
        fg=PALETTE["muted"],
    ).pack(side="left", padx=(0, 6))

    search_var = tk.StringVar()
    search_entry = tk.Entry(
        search_box,
        textvariable=search_var,
        width=22,
        bd=0,
        bg=PALETTE["surface"],
        fg=PALETTE["text"],
        insertbackground=PALETTE["primary"],
        font=(FONT_FAMILY, 10),
    )
    search_entry.pack(side="left")

    clear_btn = tk.Label(
        search_box,
        text="✕",
        font=(FONT_FAMILY, 9, "bold"),
        bg=PALETTE["surface"],
        fg=PALETTE["muted"],
        cursor="hand2",
    )
    placeholder = {"active": False}

    def show_placeholder():
        if not search_var.get():
            placeholder["active"] = True
            search_entry.insert(0, "Search…")
            search_entry.configure(fg=PALETTE["muted"])

    def hide_placeholder(_event=None):
        if placeholder["active"]:
            placeholder["active"] = False
            search_entry.delete(0, "end")
            search_entry.configure(fg=PALETTE["text"])

    def clear_search(_event=None):
        hide_placeholder()
        search_var.set("")
        search_entry.focus_set()

    search_entry.bind("<FocusIn>", hide_placeholder)
    search_entry.bind("<FocusOut>", lambda _event: show_placeholder())
    clear_btn.bind("<Button-1>", clear_search)

    # ------------------------------------------------------------------ banner
    banner = tk.Frame(
        view,
        bg=PALETTE["danger_soft"],
        highlightbackground=PALETTE["danger_border"],
        highlightthickness=1,
        padx=14,
        pady=10,
    )
    tk.Label(
        banner,
        text="!",
        font=(FONT_FAMILY, 11, "bold"),
        bg=PALETTE["danger_soft"],
        fg=PALETTE["danger_text"],
        width=2,
    ).pack(side="left")
    banner_msg = tk.Label(
        banner,
        text="",
        font=(FONT_FAMILY, 9),
        bg=PALETTE["danger_soft"],
        fg=PALETTE["danger_text"],
        anchor="w",
        justify="left",
        wraplength=720,
    )
    banner_msg.pack(side="left", fill="x", expand=True, padx=(6, 12))
    banner_close = tk.Label(
        banner,
        text="✕",
        font=(FONT_FAMILY, 9, "bold"),
        bg=PALETTE["danger_soft"],
        fg=PALETTE["danger_text"],
        cursor="hand2",
    )
    banner_close.pack(side="right")

    # ------------------------------------------------------------------ toolbar
    toolbar = tk.Frame(view, bg=PALETTE["bg"])
    toolbar.pack(fill="x", padx=28, pady=(0, 12))

    filter_bar = None
    if status_column and (status_styles or status_groups):
        filter_bar = tk.Frame(view, bg=PALETTE["bg"])
        filter_bar.pack(fill="x", padx=28, pady=(0, 8))

    footer = tk.Frame(view, bg=PALETTE["bg"])
    footer.pack(side="bottom", fill="x", padx=28, pady=(0, 14))

    # ------------------------------------------------------------------ table
    table_card = tk.Frame(
        view,
        bg=PALETTE["surface"],
        highlightbackground=PALETTE["border"],
        highlightthickness=1,
    )
    table_card.pack(fill="both", expand=True, padx=28, pady=(0, 10))

    tree = ttk.Treeview(
        table_card,
        columns=column_names,
        show="headings",
        selectmode="browse",
    )
    tree.tag_configure("odd", background=PALETTE["surface"])
    tree.tag_configure("even", background=PALETTE["row_alt"])
    for status_value, style in status_styles.items():
        tag_name = "status::" + status_value.replace(" ", "_")
        if isinstance(style, dict):
            tree.tag_configure(
                tag_name,
                background=style.get("bg", PALETTE["surface"]),
                foreground=style.get("fg", PALETTE["text"]),
            )
        else:
            tree.tag_configure(tag_name, background=style)

    v_scroll = ttk.Scrollbar(table_card, orient="vertical", command=tree.yview)
    h_scroll = ttk.Scrollbar(table_card, orient="horizontal", command=tree.xview)

    def on_xscroll(first, last):
        """Mirror the tree xview and only show the bar when columns overflow."""
        h_scroll.set(first, last)
        try:
            fits = float(first) <= 0.002 and float(last) >= 0.995
        except (TypeError, ValueError):
            fits = False
        if fits:
            h_scroll.grid_remove()
        else:
            h_scroll.grid(row=1, column=0, sticky="ew")

    tree.configure(yscrollcommand=v_scroll.set, xscrollcommand=on_xscroll)

    tree.grid(row=0, column=0, sticky="nsew")
    v_scroll.grid(row=0, column=1, sticky="ns")
    h_scroll.grid(row=1, column=0, sticky="ew")
    table_card.rowconfigure(0, weight=1)
    table_card.columnconfigure(0, weight=1)

    empty_state = tk.Frame(table_card, bg=PALETTE["surface"])
    tk.Label(
        empty_state,
        text="◌",
        font=(FONT_FAMILY, 30),
        bg=PALETTE["surface"],
        fg=PALETTE["border_strong"],
    ).pack()
    empty_title = tk.Label(
        empty_state,
        text="",
        font=(FONT_FAMILY, 11, "bold"),
        bg=PALETTE["surface"],
        fg=PALETTE["text_secondary"],
    )
    empty_title.pack(pady=(4, 2))
    empty_hint = tk.Label(
        empty_state,
        text="",
        font=(FONT_FAMILY, 9),
        bg=PALETTE["surface"],
        fg=PALETTE["muted"],
        justify="center",
    )
    empty_hint.pack()

    sort_state = {"column": None, "reverse": False}
    all_records = []
    visible_records = []
    status_filter = {"value": None, "label": None}
    status_chips = {}
    action_buttons = []

    def update_action_state(*_args):
        state = "normal" if tree.selection() else "disabled"
        for button in action_buttons:
            try:
                button.configure(state=state)
            except tk.TclError:
                pass

    def set_status(text, tone="muted"):
        status_text.set(text)
        status_label.configure(fg=PALETTE.get(tone, PALETTE["muted"]))

    def show_banner(message):
        banner_msg.configure(text=message)
        if not banner.winfo_ismapped():
            banner.pack(fill="x", padx=28, pady=(0, 12), before=toolbar)

    def hide_banner():
        banner.pack_forget()

    def render_rows(records):
        tree.delete(*tree.get_children())
        for index, record in enumerate(records):
            values = []
            for name in column_names:
                values.append(
                    _format_cell(
                        record[name],
                        column_formats.get(name),
                        is_status=(name == status_column),
                    )
                )
            tag = "even" if index % 2 else "odd"
            if status_column:
                status_value = str(record.get(status_column) or "")
                if status_value in status_styles:
                    tag = "status::" + status_value.replace(" ", "_")
            tree.insert(
                "",
                "end",
                iid=str(record[id_column]),
                values=values,
                tags=(tag,),
            )
        update_action_state()

    def update_empty_state(shown, term, error=False, status=None):
        if shown:
            empty_state.place_forget()
            return
        if error:
            empty_title.configure(text="Could not load records")
            empty_hint.configure(
                text="Check the SQL Server connection, then click Retry above."
            )
        elif term:
            empty_title.configure(text="No matching records")
            empty_hint.configure(text="Try a different search term or clear the search.")
        elif status:
            empty_title.configure(text=f"No {status.lower()} {plural}")
            empty_hint.configure(text="Choose “All” to see every record.")
        else:
            empty_title.configure(text=f"No {plural} yet")
            empty_hint.configure(
                text=f"Click “+ New {singular.title()}” to add the first record."
            )
        empty_state.place(relx=0.5, rely=0.45, anchor="center")

    def matches_status(record):
        active = status_filter["value"]
        value = str(record[status_column] or "")
        if isinstance(active, (tuple, list, set, frozenset)):
            return value in active
        return value == active

    def apply_filter(*_args):
        raw = search_var.get()
        if placeholder["active"] and raw not in ("", "Search…"):
            # A programmatic value or paste arrived while the hint was shown.
            placeholder["active"] = False
            search_entry.configure(fg=PALETTE["text"])
        term = "" if placeholder["active"] else raw.strip().lower()
        active_status = status_filter["value"]
        active_label = status_filter.get("label") or (
            str(active_status) if active_status else ""
        )
        filtered = list(all_records)
        if active_status and status_column:
            filtered = [record for record in filtered if matches_status(record)]
        if term:
            filtered = [
                record
                for record in filtered
                if any(term in str(record[name] or "").lower() for name in column_names)
            ]

        visible_records[:] = filtered
        render_rows(filtered)
        count_chip.configure(
            text=(
                f"{len(filtered):,} / {len(all_records):,}"
                if active_status
                else f"{len(all_records):,}"
            )
        )
        total_suffix = ""
        sum_column = config.get("sum_column")
        if sum_column and filtered:
            total_value = sum(
                (Decimal(str(record[sum_column] or 0)) for record in filtered),
                Decimal("0"),
            )
            total_suffix = f" · Total {format_currency(total_value)}"
        if active_status and term:
            message = (
                f"Showing {len(filtered):,} of {len(all_records):,} {plural} · "
                f"{active_label} · search"
            )
        elif active_status:
            message = (
                f"Showing {len(filtered):,} of {len(all_records):,} {plural} · "
                f"{active_label}"
            )
        elif term:
            message = f"Showing {len(filtered):,} of {len(all_records):,} {plural}"
        else:
            message = f"{len(all_records):,} {plural} loaded"
        set_status(message + total_suffix)
        if term:
            clear_btn.pack(side="right", padx=(8, 0))
        else:
            clear_btn.pack_forget()
        update_empty_state(bool(filtered), term, status=active_label)

    def set_status_filter(value, label=None):
        if isinstance(value, (list, set)):
            value = tuple(value)
        status_filter["value"] = value
        if label is None:
            label = next(
                (
                    group_label
                    for group_label, group_values in status_groups.items()
                    if isinstance(value, (tuple, list, set, frozenset))
                    and tuple(group_values) == tuple(value)
                ),
                None,
            )
        if label is None:
            label = value
        status_filter["label"] = label
        for chip_value, chip in status_chips.items():
            active = chip_value == value
            chip.configure(
                bg=PALETTE["primary"] if active else PALETTE["surface"],
                fg="#FFFFFF" if active else PALETTE["text_secondary"],
                highlightbackground=PALETTE["primary"] if active else PALETTE["border"],
            )
        apply_filter()

    def update_status_counts():
        if not status_chips:
            return
        total = len(all_records)
        counts = {value: 0 for value in status_styles}
        for record in all_records:
            value = str(record[status_column] or "")
            if value in counts:
                counts[value] += 1
        for value, chip in status_chips.items():
            if value is None:
                count = total
            elif isinstance(value, (tuple, list, set, frozenset)):
                members = set(value)
                count = sum(
                    1
                    for record in all_records
                    if str(record[status_column] or "") in members
                )
            else:
                count = counts.get(value, 0)
            chip.configure(text=f"{chip.base_label} ({count})")

    if filter_bar is not None:
        tk.Label(
            filter_bar,
            text="Status",
            font=(FONT_FAMILY, 8, "bold"),
            bg=PALETTE["bg"],
            fg=PALETTE["muted"],
        ).pack(side="left", padx=(0, 8))

        def add_status_chip(label, value):
            chip = tk.Label(
                filter_bar,
                text=label,
                font=(FONT_FAMILY, 8, "bold"),
                bg=PALETTE["surface"],
                fg=PALETTE["text_secondary"],
                padx=10,
                pady=3,
                cursor="hand2",
                highlightthickness=1,
                highlightbackground=PALETTE["border"],
            )
            chip.pack(side="left", padx=(0, 6))
            chip.bind(
                "<Button-1>",
                lambda _event, v=value, l=label: set_status_filter(v, label=l),
            )
            chip.base_label = label
            status_chips[value] = chip

        add_status_chip("All", None)
        for group_label, group_values in status_groups.items():
            add_status_chip(group_label, tuple(group_values))
        for status_value in status_styles:
            add_status_chip(status_value, status_value)
        set_status_filter(None)

    def sort_key(record):
        val = record[sort_state["column"]]
        if val is None:
            return (1, "")
        if isinstance(val, (int, float, Decimal)):
            return (0, float(val))
        return (0, str(val).lower())

    def sort_by(col_name):
        if sort_state["column"] == col_name:
            sort_state["reverse"] = not sort_state["reverse"]
        else:
            sort_state["column"] = col_name
            sort_state["reverse"] = False

        for name, label in display_columns:
            indicator = ""
            if name == col_name:
                indicator = "  ▼" if sort_state["reverse"] else "  ▲"
            tree.heading(name, text=f"{label}{indicator}")

        all_records.sort(key=sort_key, reverse=sort_state["reverse"])
        apply_filter()

    for name, label in display_columns:
        tree.heading(
            name,
            text=label,
            anchor=column_anchors.get(name, "center"),
            command=lambda c=name: sort_by(c),
        )
        tree.column(
            name,
            width=165,
            minwidth=100,
            anchor=column_anchors.get(name, "center"),
            stretch=True,
        )

    search_var.trace_add("write", apply_filter)

    def selected_id():
        selection = tree.selection()
        if not selection:
            messagebox.showwarning(
                "Selection required",
                "Select a record first.",
                parent=root_win,
            )
            return None
        return selection[0]

    updated_var = tk.StringVar(value="Not loaded yet")

    def refresh():
        set_status("Loading records from SQL Server…")
        try:
            records = database.fetch_all(config["query"])
        except database.DatabaseError as error:
            all_records[:] = []
            visible_records[:] = []
            render_rows([])
            count_chip.configure(text="0")
            clear_btn.pack_forget()
            update_status_counts()
            set_status("Could not load records.", "danger")
            show_banner(str(error))
            notify_connection(False)
            update_empty_state(False, False, error=True)
            return

        hide_banner()
        all_records[:] = records
        notify_connection(True)
        updated_var.set("Updated " + datetime.now().strftime("%H:%M:%S"))
        _auto_fit_columns(
            tree, display_columns, all_records, column_formats, status_column
        )
        update_status_counts()
        if sort_state["column"] is not None:
            all_records.sort(key=sort_key, reverse=sort_state["reverse"])
        apply_filter()

    def add_record():
        open_record_form(root_win, config, refresh)

    def edit_record():
        record_id = selected_id()
        if record_id is not None:
            open_record_form(root_win, config, refresh, record_id)

    def delete_record():
        record_id = selected_id()
        if record_id is None:
            return
        dependents = _count_dependents(config, record_id)
        message = f"Delete this {singular} permanently?"
        if dependents:
            lines = "\n".join(
                f"  •  {count:,} {label}" for label, count in dependents
            )
            message += (
                "\n\nThis will also delete the following related records:\n"
                + lines
            )
        message += "\n\nThis action cannot be undone."
        if not messagebox.askyesno(
            "Confirm deletion",
            message,
            parent=root_win,
            icon="warning",
            default="no",
        ):
            return
        try:
            database.execute(
                queries.delete_record_query(config["table"], config["id_column"]),
                (record_id,),
            )
        except database.DatabaseError as error:
            messagebox.showerror(
                "Could not delete record",
                f"The record may have related data, or the database rejected "
                f"the deletion.\n\n{error}",
                parent=root_win,
            )
            return
        set_status(f"{singular.title()} deleted successfully.", "success")
        refresh()

    def export_csv():
        if not visible_records:
            messagebox.showwarning(
                "Nothing to export",
                "No records match the current search or status filter.",
                parent=root_win,
            )
            return
        path = filedialog.asksaveasfilename(
            parent=root_win,
            title=f"Export {plural.title()}",
            defaultextension=".csv",
            initialfile=f"{plural.replace(' ', '_')}.csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
        )
        if not path:
            return
        try:
            with open(path, "w", newline="", encoding="utf-8-sig") as handle:
                writer = csv.writer(handle)
                writer.writerow([label for _name, label in display_columns])
                for record in visible_records:
                    writer.writerow(
                        [
                            "" if record[name] is None else str(record[name])
                            for name, _label in display_columns
                        ]
                    )
        except OSError as error:
            messagebox.showerror("Export failed", str(error), parent=root_win)
            return
        set_status(
            f"Exported {len(visible_records):,} {plural} to {Path(path).name}.",
            "success",
        )

    # ------------------------------------------------------------------ actions
    ttk.Button(
        right_controls,
        text=f"+  New {singular.title()}",
        style="Primary.TButton",
        command=add_record,
    ).pack(side="left")

    edit_button = ttk.Button(toolbar, text="✎  Edit Selected", command=edit_record)
    edit_button.pack(side="left", padx=(0, 8))
    action_buttons.append(edit_button)

    delete_button = ttk.Button(
        toolbar, text="✕  Delete", style="Danger.TButton", command=delete_record
    )
    delete_button.pack(side="left", padx=(0, 8))
    action_buttons.append(delete_button)

    ttk.Button(toolbar, text="↻  Refresh", command=refresh).pack(side="left")
    ttk.Button(toolbar, text="⇩  Export CSV", command=export_csv).pack(
        side="left", padx=(8, 0)
    )

    manage_button = None
    if config.get("relationship"):
        manage_button = ttk.Button(
            toolbar,
            text="Manage Modules",
            style="Primary.TButton",
            command=lambda: open_relationship_window(
                root_win, config["relationship"], selected_id()
            ),
        )
        manage_button.pack(side="right")

    if config.get("shipment"):
        shipment_button = ttk.Button(
            toolbar,
            text="+  Order Shipment",
            style="Secondary.TButton",
            command=lambda: open_shipment_dialog(
                root_win, selected_id(), on_saved=refresh
            ),
        )
        shipment_button.pack(side="right", padx=(0, 8))

    update_action_state()

    tk.Label(
        footer,
        text="Double-click a row to edit  •  Click a header to sort  •  Ctrl+F search  •  F5 refresh",
        font=(FONT_FAMILY, 9),
        bg=PALETTE["bg"],
        fg=PALETTE["muted"],
    ).pack(side="left")
    tk.Label(
        footer,
        textvariable=updated_var,
        font=(FONT_FAMILY, 9),
        bg=PALETTE["bg"],
        fg=PALETTE["muted"],
    ).pack(side="right")

    banner_retry = ttk.Button(
        banner,
        text="Retry",
        style="Small.TButton",
        command=refresh,
    )
    banner_retry.pack(side="right", padx=(0, 8))
    banner_close.bind("<Button-1>", lambda _event: hide_banner())

    # ------------------------------------------------------------- interactions
    tree.bind("<<TreeviewSelect>>", update_action_state)
    tree.bind("<Double-1>", lambda _event: edit_record())
    tree.bind("<Return>", lambda _event: edit_record())
    tree.bind("<Delete>", lambda _event: delete_record())
    tree.bind("<Control-n>", lambda _event: add_record())
    tree.bind("<Control-e>", lambda _event: edit_record())

    context_menu = tk.Menu(
        view,
        tearoff=0,
        bg=PALETTE["surface"],
        fg=PALETTE["text"],
        activebackground=PALETTE["primary"],
        activeforeground="#FFFFFF",
        bd=0,
        font=(FONT_FAMILY, 9),
    )
    context_menu.add_command(label="Edit", command=edit_record)
    context_menu.add_command(label="Delete", command=delete_record)
    context_menu.add_separator()
    context_menu.add_command(label="Refresh", command=refresh)

    def show_context_menu(event):
        row = tree.identify_row(event.y)
        if not row:
            return
        tree.selection_set(row)
        try:
            context_menu.tk_popup(event.x_root, event.y_root)
        finally:
            context_menu.grab_release()

    tree.bind("<Button-3>", show_context_menu)

    def refit_later():
        if view.winfo_exists():
            _auto_fit_columns(
                tree, display_columns, all_records, column_formats, status_column
            )

    view.refresh = refresh
    view.search_entry = search_entry
    view.search_var = search_var
    view.clear_btn = clear_btn
    view.tree = tree
    view.add_record = add_record
    view.edit_record = edit_record
    view.delete_record = delete_record
    view.edit_button = edit_button
    view.delete_button = delete_button
    view.manage_button = manage_button
    view.export_csv = export_csv
    view.status_filter = status_filter
    view.status_chips = status_chips
    view.set_status_filter = set_status_filter
    view.filter_bar = filter_bar
    view.visible_records = visible_records
    view.entity_config = config

    show_placeholder()
    refresh()
    view.after(120, refit_later)
    return view


def open_entity_window(parent, config):
    """Open a standalone CRUD window configured for one database entity."""
    apply_theme(parent.winfo_toplevel())

    window = tk.Toplevel(parent)
    window.title(config["title"])
    window.geometry("1160x700")
    window.minsize(860, 500)
    window.configure(bg=PALETTE["bg"])

    view = build_entity_view(window, config, dialog_parent=window)
    view.pack(fill="both", expand=True)

    window.bind("<Control-f>", lambda _event: view.search_entry.focus_set())
    window.bind("<F5>", lambda _event: view.refresh())
    center_window(window, parent)
    return window


def _set_today(entry):
    if getattr(entry, "_hint_active", False):
        entry._hint_active = False
    entry.configure(style="TEntry")
    entry.delete(0, "end")
    entry.insert(0, date.today().isoformat())


def _default_hint(field):
    """Return a concise example placeholder for a form field."""
    if field.get("placeholder"):
        return field["placeholder"]
    field_type = field.get("type")
    if field_type == "date":
        return "YYYY-MM-DD (e.g. 2026-11-28)"
    if field_type == "email":
        return "e.g. name@example.com"
    if field_type == "integer":
        return "e.g. 5"
    if field_type == "decimal":
        return "e.g. 250.00"
    hints_by_name = {
        "NAME": "e.g. Ahmed Mohamed",
        "PHONE": "e.g. 01012345678",
        "ADDRESS": "e.g. Cairo, Nasr City",
        "LOCATION": "e.g. Cairo, Nasr City",
        "CATEGORY": "e.g. Smartphone",
        "BRAND": "e.g. Samsung",
        "MODEL_NUM": "e.g. Galaxy S24",
        "MANUFACTURER": "e.g. Foxconn",
        "MODULE_NUMBER": "e.g. MOD-1042",
    }
    return hints_by_name.get(field["name"].upper(), f"Enter {field['label'].lower()}")


def _attach_placeholder(entry, hint):
    """Show a muted hint inside an Entry when empty and clear it on focus."""
    entry._hint_text = hint
    entry._hint_active = False

    def show_hint(_event=None):
        if not entry.get():
            entry._hint_active = True
            entry.configure(style="Placeholder.TEntry")
            entry.insert(0, hint)

    def hide_hint(_event=None):
        if entry._hint_active:
            entry._hint_active = False
            entry.delete(0, "end")
            entry.configure(style="TEntry")

    entry._show_hint = show_hint
    entry._hide_hint = hide_hint
    entry.bind("<FocusIn>", hide_hint)
    entry.bind("<FocusOut>", show_hint)
    show_hint()


def _fetch_repair_payment_summary(repair_id, exclude_payment_id=None):
    """Return (repair_cost, paid_total, remaining) for a repair record."""
    row = database.fetch_one(
        queries.REPAIR_PAYMENT_SUMMARY_QUERY,
        (exclude_payment_id, exclude_payment_id, repair_id),
    )
    if row is None:
        return None
    repair_cost = Decimal(str(row["REPAIR_COST"]))
    paid_total = Decimal(str(row["PAID_TOTAL"]))
    remaining = max(repair_cost - paid_total, Decimal("0.00"))
    return repair_cost, paid_total, remaining


def show_toast(parent, message, duration_ms=2600):
    """Show a non-blocking toast notification at the bottom-right of the parent window."""
    host = parent.winfo_toplevel()
    existing = getattr(host, "_active_toast", None)
    if existing is not None:
        try:
            existing.destroy()
        except tk.TclError:
            pass

    toast = tk.Frame(
        host,
        bg=PALETTE["header_bg"],
        highlightbackground=PALETTE["primary"],
        highlightthickness=1,
        padx=14,
        pady=9,
    )
    tk.Label(
        toast,
        text="✓",
        font=(FONT_FAMILY, 10, "bold"),
        bg=PALETTE["header_bg"],
        fg="#34D399",
    ).pack(side="left", padx=(0, 8))
    tk.Label(
        toast,
        text=message,
        font=(FONT_FAMILY, 9, "bold"),
        bg=PALETTE["header_bg"],
        fg=PALETTE["header_fg"],
    ).pack(side="left")

    toast.place(relx=1.0, rely=1.0, x=-24, y=-24, anchor="se")
    toast.lift()
    host._active_toast = toast

    def dismiss():
        try:
            if toast.winfo_exists():
                toast.destroy()
        except tk.TclError:
            pass
        if getattr(host, "_active_toast", None) is toast:
            host._active_toast = None

    host.after(duration_ms, dismiss)


def open_record_form(parent, config, on_saved, record_id=None):
    """Open an add or edit form and save validated values to SQL Server."""
    editing = record_id is not None
    form = tk.Toplevel(parent)
    form.title(f"{'Edit' if editing else 'Add'} {config['singular'].title()}")
    form.configure(bg=PALETTE["bg"])
    form.resizable(False, False)
    form.transient(parent)
    form.grab_set()

    header = ttk.Frame(form, style="Header.TFrame", padding=(22, 16))
    header.pack(fill="x")
    ttk.Label(
        header,
        text=f"{'Edit' if editing else 'New'} {config['singular'].title()}",
        style="HeaderTitle.TLabel",
    ).pack(anchor="w")
    ttk.Label(
        header,
        text="Fill in the details below and click Save.",
        style="HeaderSub.TLabel",
        padding=(0, 2, 0, 0),
    ).pack(anchor="w")

    card_border = tk.Frame(
        form,
        bg=PALETTE["surface"],
        highlightbackground=PALETTE["border"],
        highlightthickness=1,
    )
    card_border.pack(fill="both", expand=True, padx=18, pady=18)

    card = ttk.Frame(card_border, style="Card.TFrame", padding=22)
    card.pack(fill="both", expand=True)

    fields = config["fields"]
    widgets = {}
    option_maps = {}
    error_var = tk.StringVar(value="")

    for row_number, field in enumerate(fields):
        label_suffix = " *" if field.get("required", True) else ""
        ttk.Label(
            card,
            text=f"{field['label']}{label_suffix}",
            style="FormLabel.TLabel",
        ).grid(row=row_number, column=0, sticky="w", padx=(0, 18), pady=8)

        field_type = field.get("type")
        if field_type == "choice":
            if field.get("choices"):
                labels = list(field["choices"])
                option_maps[field["name"]] = {label: label for label in labels}
            else:
                try:
                    options = database.fetch_all(field["options_query"])
                except database.DatabaseError as error:
                    form.destroy()
                    messagebox.showerror("Database error", str(error), parent=parent)
                    return
                labels = [str(option["label"]) for option in options]
                option_maps[field["name"]] = {
                    str(option["label"]): option["value"] for option in options
                }
            widget = ttk.Combobox(card, values=labels, state="readonly", width=40)
            if not labels:
                widget.configure(state="disabled")
            grid_widget = widget
        elif field_type == "date":
            holder = tk.Frame(card, bg=PALETTE["surface"])
            widget = ttk.Entry(holder, width=31)
            widget.pack(side="left", fill="x", expand=True)
            ttk.Button(
                holder,
                text="Today",
                style="Small.TButton",
                command=lambda entry=widget: _set_today(entry),
            ).pack(side="left", padx=(8, 0))
            if field.get("required", True) and not editing:
                widget.insert(0, date.today().isoformat())
            _attach_placeholder(widget, _default_hint(field))
            grid_widget = holder
        else:
            widget = ttk.Entry(card, width=43)
            _attach_placeholder(widget, _default_hint(field))
            grid_widget = widget

        grid_widget.grid(row=row_number, column=1, sticky="ew", pady=8)
        widgets[field["name"]] = widget

    if editing:
        selected_fields = ", ".join(field["name"] for field in fields)
        try:
            record = database.fetch_one(
                f"SELECT {selected_fields} FROM {config['table']} "
                f"WHERE {config['id_column']} = ?",
                (record_id,),
            )
        except database.DatabaseError as error:
            form.destroy()
            messagebox.showerror("Database error", str(error), parent=parent)
            return
        if record is None:
            form.destroy()
            messagebox.showerror(
                "Record not found", "Refresh the list and try again.", parent=parent
            )
            return
        for field in fields:
            value = record[field["name"]]
            widget = widgets[field["name"]]
            if field.get("type") == "choice":
                display = next(
                    (
                        label
                        for label, option_value in option_maps[field["name"]].items()
                        if str(option_value) == str(value)
                    ),
                    "",
                )
                widget.set(display)
            else:
                if getattr(widget, "_hint_active", False):
                    widget._hint_active = False
                    widget.configure(style="TEntry")
                widget.delete(0, "end")
                if value is not None and str(value) != "":
                    widget.insert(0, str(value))
                elif hasattr(widget, "_show_hint"):
                    widget._show_hint()

    error_label = tk.Label(
        card,
        textvariable=error_var,
        font=(FONT_FAMILY, 9),
        bg=PALETTE["surface"],
        fg=PALETTE["danger_text"],
        anchor="w",
        justify="left",
        wraplength=520,
    )

    summary_row = len(fields)
    repair_module_state = None
    if config.get("table") == "REPAIRS" and not editing:
        try:
            module_rows = database.fetch_all(queries.REPAIR_MODULE_OPTIONS_QUERY)
        except database.DatabaseError as error:
            form.destroy()
            messagebox.showerror("Database error", str(error), parent=parent)
            return
        ttk.Label(
            card,
            text="Module Needed (optional)",
            style="FormLabel.TLabel",
        ).grid(row=summary_row, column=0, sticky="w", padx=(0, 18), pady=8)
        mod_labels = ["None (No module)"] + [str(m["label"]) for m in module_rows]
        mod_combo = ttk.Combobox(card, values=mod_labels, state="readonly", width=40)
        mod_combo.set(mod_labels[0])
        mod_combo.grid(row=summary_row, column=1, sticky="ew", pady=8)
        repair_module_state = {
            "combo": mod_combo,
            "map": {
                str(m["label"]): (m["value"], int(m["quantity"]))
                for m in module_rows
            },
        }
        summary_row += 1

    if config.get("table") == "PAYMENT" and "REPAIR_ID" in widgets and "AMOUNT" in widgets:
        summary_var = tk.StringVar(
            value="Select a repair to view total cost, paid amount, and remaining balance."
        )
        summary_box = tk.Label(
            card,
            textvariable=summary_var,
            font=(FONT_FAMILY, 9, "bold"),
            bg=PALETTE["surface_hover"],
            fg=PALETTE["primary_hover"],
            anchor="w",
            justify="left",
            padx=12,
            pady=8,
            wraplength=520,
        )
        summary_box.grid(row=summary_row, column=0, columnspan=2, sticky="ew", pady=(10, 0))
        summary_row += 1

        payment_state = {"cost": None, "paid": None, "remaining": None}

        def update_summary_text(*_args):
            cost = payment_state["cost"]
            paid = payment_state["paid"]
            rem = payment_state["remaining"]
            if cost is None:
                return
            amount_widget = widgets["AMOUNT"]
            raw_amt = (
                ""
                if getattr(amount_widget, "_hint_active", False)
                else amount_widget.get().strip()
            )
            after_text = ""
            if raw_amt:
                try:
                    entered = Decimal(raw_amt)
                    if entered.is_finite() and entered >= 0:
                        after = max(rem - entered, Decimal("0.00"))
                        after_text = (
                            "  |  Fully Paid ✓"
                            if after == 0
                            else f"  |  After this: {format_currency(after)}"
                        )
                except InvalidOperation:
                    pass
            summary_var.set(
                f"Repair Cost: {format_currency(cost)}  |  "
                f"Paid: {format_currency(paid)}  |  "
                f"Remaining: {format_currency(rem)}{after_text}"
            )

        def on_repair_selected(_event=None, auto_fill=True):
            repair_label = widgets["REPAIR_ID"].get().strip()
            repair_id = option_maps.get("REPAIR_ID", {}).get(repair_label)
            if not repair_id:
                return
            try:
                summary = _fetch_repair_payment_summary(
                    repair_id, exclude_payment_id=record_id if editing else None
                )
            except database.DatabaseError:
                return
            if summary is None:
                return
            cost, paid, rem = summary
            payment_state["cost"] = cost
            payment_state["paid"] = paid
            payment_state["remaining"] = rem
            if auto_fill:
                amt_widget = widgets["AMOUNT"]
                if getattr(amt_widget, "_hint_active", False):
                    amt_widget._hint_active = False
                amt_widget.configure(style="TEntry")
                amt_widget.delete(0, "end")
                amt_widget.insert(0, f"{rem:.2f}")
            update_summary_text()

        widgets["REPAIR_ID"].bind("<<ComboboxSelected>>", on_repair_selected)
        widgets["AMOUNT"].bind("<KeyRelease>", update_summary_text)
        if editing:
            on_repair_selected(auto_fill=False)

    error_label.grid(
        row=summary_row, column=0, columnspan=2, sticky="ew", pady=(8, 0)
    )

    def save():
        error_var.set("")
        values = {}
        last_widget = None
        try:
            for field in fields:
                widget = widgets[field["name"]]
                last_widget = widget
                raw_value = "" if getattr(widget, "_hint_active", False) else widget.get().strip()
                if field.get("required", True) and not raw_value:
                    raise ValueError(f"{field['label']} is required.")
                field_type = field.get("type")
                max_length = field.get("max_length")
                if (
                    raw_value
                    and max_length
                    and field_type not in ("integer", "decimal", "date", "choice")
                    and len(raw_value) > max_length
                ):
                    raise ValueError(
                        f"{field['label']} must be at most {max_length} characters."
                    )
                if not raw_value:
                    values[field["name"]] = None
                elif field_type == "choice":
                    try:
                        values[field["name"]] = option_maps[field["name"]][raw_value]
                    except KeyError as error:
                        raise ValueError(
                            f"Choose a valid value for {field['label']}."
                        ) from error
                elif field_type == "integer":
                    try:
                        number = int(raw_value)
                    except ValueError as error:
                        raise ValueError(
                            f"{field['label']} must be a whole number."
                        ) from error
                    if number < 0:
                        raise ValueError(f"{field['label']} cannot be negative.")
                    values[field["name"]] = number
                elif field_type == "decimal":
                    try:
                        amount = Decimal(raw_value)
                    except InvalidOperation as error:
                        raise ValueError(
                            f"{field['label']} must be a valid amount."
                        ) from error
                    if not amount.is_finite():
                        raise ValueError(f"{field['label']} must be a valid amount.")
                    if amount < 0:
                        raise ValueError(f"{field['label']} cannot be negative.")
                    values[field["name"]] = amount
                elif field_type == "date":
                    try:
                        values[field["name"]] = date.fromisoformat(raw_value)
                    except ValueError as error:
                        raise ValueError(
                            f"{field['label']} must use YYYY-MM-DD format."
                        ) from error
                elif field_type == "email":
                    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", raw_value):
                        raise ValueError(
                            f"Enter a valid email address for {field['label']}."
                        )
                    values[field["name"]] = raw_value
                else:
                    values[field["name"]] = raw_value

            lowered = {key.lower(): val for key, val in values.items()}
            if "date_in" in lowered and "date_out" in lowered:
                if (
                    lowered["date_in"] is not None
                    and lowered["date_out"] is not None
                    and lowered["date_out"] < lowered["date_in"]
                ):
                    raise ValueError("Date out cannot precede date in.")

            if (
                config.get("table") == "PAYMENT"
                and values.get("STATUS") == "Paid"
                and payment_state.get("remaining") is not None
                and values.get("AMOUNT") is not None
                and values["AMOUNT"] > payment_state["remaining"]
            ):
                if not messagebox.askyesno(
                    "Overpayment warning",
                    f"Entered amount ({values['AMOUNT']:.2f}) exceeds the remaining "
                    f"balance ({payment_state['remaining']:.2f}). Save anyway?",
                    parent=form,
                ):
                    return

            if editing:
                assignments = ", ".join(f"{name} = ?" for name in values)
                parameters = tuple(values.values()) + (record_id,)
                query = (
                    f"UPDATE {config['table']} SET {assignments} "
                    f"WHERE {config['id_column']} = ?"
                )
                database.execute(query, parameters)
            else:
                new_id = str(uuid4())
                values = {config["id_column"]: new_id, **values}
                names = ", ".join(values)
                parameter_marks = ", ".join("?" for _ in values)
                parameters = tuple(values.values())
                query = (
                    f"INSERT INTO {config['table']} ({names}) "
                    f"VALUES ({parameter_marks})"
                )
                selected_module = None
                if repair_module_state is not None:
                    chosen = repair_module_state["combo"].get().strip()
                    selected_module = repair_module_state["map"].get(chosen)
                if selected_module is not None:
                    mod_id, mod_qty = selected_module
                    if mod_qty < 1:
                        last_widget = repair_module_state["combo"]
                        raise ValueError(
                            "Invalid: Selected module is out of stock (Qty: 0). "
                            "Order a shipment from Module Suppliers first."
                        )
                    database.execute_transaction(
                        [
                            (queries.DECREMENT_MODULE_QUANTITY_QUERY, (1, mod_id, 1)),
                            (query, parameters),
                            (
                                queries.insert_relationship_query(
                                    "REPAIR_MODULE", "REPAIR_ID"
                                ),
                                (new_id, mod_id),
                            ),
                        ],
                        require_affected=(0,),
                    )
                else:
                    database.execute(query, parameters)
        except ValueError as error:
            error_var.set(str(error))
            if last_widget is not None:
                try:
                    last_widget.focus_set()
                except tk.TclError:
                    pass
            form.bell()
            return
        except database.DatabaseError as error:
            error_var.set(str(error))
            form.bell()
            return

        message = f"{config['singular'].capitalize()} {'updated' if editing else 'added'} successfully."
        form.destroy()
        on_saved()
        show_toast(parent, message)

    actions = ttk.Frame(card, style="Card.TFrame")
    actions.grid(row=summary_row + 1, column=0, columnspan=2, pady=(16, 0), sticky="ew")
    actions.columnconfigure(0, weight=1)
    actions.columnconfigure(1, weight=1)

    ttk.Button(actions, text="Save Changes", style="Primary.TButton", command=save).grid(
        row=0, column=0, padx=(0, 6), sticky="ew"
    )
    ttk.Button(actions, text="Cancel", style="Secondary.TButton", command=form.destroy).grid(
        row=0, column=1, padx=(6, 0), sticky="ew"
    )

    ttk.Label(
        card,
        text="Ctrl+Enter to save  •  Esc to cancel",
        style="Card.TLabel",
        foreground=PALETTE["muted"],
        font=(FONT_FAMILY, 8),
    ).grid(row=summary_row + 2, column=0, columnspan=2, sticky="w", pady=(10, 0))

    card.columnconfigure(1, weight=1)

    def save_shortcut(_event=None):
        save()
        return "break"

    form.bind("<Control-Return>", save_shortcut)
    form.bind("<Escape>", lambda _event: form.destroy())
    for field in fields:
        widget = widgets[field["name"]]
        if isinstance(widget, ttk.Entry):
            widget.bind("<Return>", save_shortcut)

    def focus_first():
        for field in fields:
            widget = widgets[field["name"]]
            try:
                if str(widget.cget("state")) == "disabled":
                    continue
            except tk.TclError:
                continue
            widget.focus_set()
            break

    form._widgets = widgets
    form._save = save
    form._fields = fields
    form._option_maps = option_maps
    form._error_var = error_var

    center_window(form, parent)
    form.after(80, focus_first)


def open_relationship_window(parent, config, entity_id):
    """Manage a many-to-many relationship with immediate database updates."""
    if entity_id is None:
        return

    window = tk.Toplevel(parent)
    window.title(config["title"])
    window.geometry("960x620")
    window.minsize(760, 480)
    window.configure(bg=PALETTE["bg"])
    window.transient(parent)
    window.grab_set()

    header = ttk.Frame(window, style="Header.TFrame", padding=(22, 16))
    header.pack(fill="x")
    ttk.Label(header, text=config["title"], style="HeaderTitle.TLabel").pack(anchor="w")
    ttk.Label(
        header,
        text="Move modules between Available and Associated lists.",
        style="HeaderSub.TLabel",
        padding=(0, 2, 0, 0),
    ).pack(anchor="w")

    body = tk.Frame(window, bg=PALETTE["bg"], padx=20, pady=18)
    body.pack(fill="both", expand=True)
    body.columnconfigure(0, weight=1, uniform="lists")
    body.columnconfigure(2, weight=1, uniform="lists")
    body.rowconfigure(1, weight=1)

    list_style = {
        "exportselection": False,
        "bg": PALETTE["surface"],
        "fg": PALETTE["text"],
        "selectbackground": PALETTE["select_bg"],
        "selectforeground": PALETTE["select_fg"],
        "highlightthickness": 0,
        "borderwidth": 0,
        "relief": "flat",
        "font": (FONT_FAMILY, 10),
        "activestyle": "none",
        "height": 16,
    }

    def make_list(parent_frame, title):
        card = tk.Frame(
            parent_frame,
            bg=PALETTE["surface"],
            highlightbackground=PALETTE["border"],
            highlightthickness=1,
        )
        head = tk.Frame(card, bg=PALETTE["surface"], padx=12, pady=10)
        head.pack(fill="x")
        tk.Label(
            head,
            text=title,
            font=(FONT_FAMILY, 10, "bold"),
            bg=PALETTE["surface"],
            fg=PALETTE["text"],
        ).pack(side="left")
        count_label = tk.Label(
            head,
            text="0",
            font=(FONT_FAMILY, 8, "bold"),
            bg=PALETTE["primary_soft"],
            fg=PALETTE["primary_hover"],
            padx=7,
            pady=1,
        )
        count_label.pack(side="right")

        list_frame = tk.Frame(card, bg=PALETTE["surface"])
        list_frame.pack(fill="both", expand=True, padx=1, pady=(0, 1))
        listbox = tk.Listbox(list_frame, **list_style)
        scroll = ttk.Scrollbar(list_frame, orient="vertical", command=listbox.yview)
        listbox.configure(yscrollcommand=scroll.set)
        listbox.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        return card, listbox, count_label

    left_card, available, available_count = make_list(body, "Available Modules")
    right_card, associated, associated_count = make_list(body, "Associated Modules")
    left_card.grid(row=1, column=0, sticky="nsew", padx=(0, 10))
    right_card.grid(row=1, column=2, sticky="nsew", padx=(10, 0))

    available_items = []
    associated_items = []

    def refresh():
        available_query = queries.available_modules_query(
            config["junction"], config["entity_column"]
        )
        associated_query = queries.associated_modules_query(
            config["junction"], config["entity_column"]
        )
        try:
            available_rows, associated_rows = database.fetch_many(
                [
                    (available_query, (entity_id,)),
                    (associated_query, (entity_id,)),
                ]
            )
        except database.DatabaseError as error:
            messagebox.showerror("Database error", str(error), parent=window)
            return

        available_items[:] = available_rows
        associated_items[:] = associated_rows
        available.delete(0, tk.END)
        associated.delete(0, tk.END)
        for item in available_items:
            available.insert(tk.END, item["label"])
        for item in associated_items:
            associated.insert(tk.END, item["label"])
        available_count.configure(text=str(len(available_items)))
        associated_count.configure(text=str(len(associated_items)))

    def add(_event=None):
        selection = available.curselection()
        if not selection:
            messagebox.showwarning(
                "Selection required", "Select an available module.", parent=window
            )
            return "break"
        item = available_items[selection[0]]
        module_id = item["value"]
        is_repair = config["junction"] == "REPAIR_MODULE"
        if is_repair and int(item.get("quantity") or 0) < 1:
            messagebox.showerror(
                "Invalid — Out of Stock",
                "This module has 0 units in stock.\n"
                "Order a shipment from a Module Supplier before assigning it to a repair.",
                parent=window,
            )
            return "break"
        try:
            if is_repair:
                database.execute_transaction(
                    [
                        (queries.DECREMENT_MODULE_QUANTITY_QUERY, (1, module_id, 1)),
                        (
                            queries.insert_relationship_query(
                                config["junction"], config["entity_column"]
                            ),
                            (entity_id, module_id),
                        ),
                    ],
                    require_affected=(0,),
                )
            else:
                database.execute(
                    queries.insert_relationship_query(
                        config["junction"], config["entity_column"]
                    ),
                    (entity_id, module_id),
                )
            refresh()
        except database.DatabaseError as error:
            messagebox.showerror("Could not add module", str(error), parent=window)
        return "break"

    def remove(_event=None):
        selection = associated.curselection()
        if not selection:
            messagebox.showwarning(
                "Selection required", "Select an associated module.", parent=window
            )
            return "break"
        if not messagebox.askyesno(
            "Confirm removal",
            "Remove this module association?",
            parent=window,
            default="no",
        ):
            return "break"
        item = associated_items[selection[0]]
        module_id = item["value"]
        try:
            if config["junction"] == "REPAIR_MODULE":
                database.execute_transaction(
                    [
                        (
                            queries.delete_relationship_query(
                                config["junction"], config["entity_column"]
                            ),
                            (entity_id, module_id),
                        ),
                        (queries.INCREMENT_MODULE_QUANTITY_QUERY, (1, module_id)),
                    ]
                )
            else:
                database.execute(
                    queries.delete_relationship_query(
                        config["junction"], config["entity_column"]
                    ),
                    (entity_id, module_id),
                )
            refresh()
        except database.DatabaseError as error:
            messagebox.showerror("Could not remove module", str(error), parent=window)
        return "break"

    mid_controls = tk.Frame(body, bg=PALETTE["bg"])
    mid_controls.grid(row=1, column=1, padx=8)
    ttk.Button(mid_controls, text="Add  >", style="Primary.TButton", command=add).pack(
        fill="x", pady=(0, 8)
    )
    ttk.Button(
        mid_controls, text="<  Remove", style="Danger.TButton", command=remove
    ).pack(fill="x")
    if config["junction"] == "SUPPLIER_MODULE":
        def open_selected_shipment():
            pre_id = None
            if associated.curselection():
                pre_id = associated_items[associated.curselection()[0]]["value"]
            elif available.curselection():
                pre_id = available_items[available.curselection()[0]]["value"]
            open_shipment_dialog(
                window, entity_id, on_saved=refresh, preselect_module_id=pre_id
            )

        ttk.Button(
            mid_controls,
            text="+ Order Shipment",
            style="Secondary.TButton",
            command=open_selected_shipment,
        ).pack(fill="x", pady=(12, 0))

    footer = tk.Frame(body, bg=PALETTE["bg"])
    footer.grid(row=2, column=0, columnspan=3, sticky="ew", pady=(16, 0))
    tk.Label(
        footer,
        text="Double-click a module to move it between lists.",
        font=(FONT_FAMILY, 9),
        bg=PALETTE["bg"],
        fg=PALETTE["muted"],
    ).pack(side="left")
    ttk.Button(
        footer, text="Close", style="Secondary.TButton", command=window.destroy
    ).pack(side="right")

    available.bind("<Double-1>", add)
    associated.bind("<Double-1>", remove)
    available.bind("<Return>", add)
    associated.bind("<Delete>", remove)
    window.bind("<Escape>", lambda _event: window.destroy())

    window._refresh = refresh
    window._add = add
    window._remove = remove
    window._available = available
    window._associated = associated
    window._available_items = available_items
    window._associated_items = associated_items

    center_window(window, parent)
    refresh()


def open_shipment_dialog(parent, supplier_id, on_saved=None, preselect_module_id=None):
    """Order a module shipment from a supplier and increment MODULE.QUANTITY."""
    if supplier_id is None:
        return

    try:
        modules_list = database.fetch_all(queries.SHIPMENT_MODULE_OPTIONS_QUERY)
    except database.DatabaseError as error:
        messagebox.showerror("Database error", str(error), parent=parent)
        return

    if not modules_list:
        messagebox.showwarning(
            "No modules available",
            "No modules are registered in the database yet. Add a module first.",
            parent=parent,
        )
        return

    dialog = tk.Toplevel(parent)
    dialog.title("Order Module Shipment")
    dialog.configure(bg=PALETTE["bg"])
    dialog.resizable(False, False)
    dialog.transient(parent)
    dialog.grab_set()

    header = ttk.Frame(dialog, style="Header.TFrame", padding=(22, 16))
    header.pack(fill="x")
    ttk.Label(header, text="Order Module Shipment", style="HeaderTitle.TLabel").pack(
        anchor="w"
    )
    ttk.Label(
        header,
        text="Select a module type and enter the shipment quantity to add to stock.",
        style="HeaderSub.TLabel",
        padding=(0, 2, 0, 0),
    ).pack(anchor="w")

    card_border = tk.Frame(
        dialog,
        bg=PALETTE["surface"],
        highlightbackground=PALETTE["border"],
        highlightthickness=1,
    )
    card_border.pack(fill="both", expand=True, padx=18, pady=18)

    card = ttk.Frame(card_border, style="Card.TFrame", padding=22)
    card.pack(fill="both", expand=True)

    labels = [str(m["label"]) for m in modules_list]
    module_map = {str(m["label"]): m["value"] for m in modules_list}

    ttk.Label(card, text="Module Type *", style="FormLabel.TLabel").grid(
        row=0, column=0, sticky="w", padx=(0, 18), pady=8
    )
    module_combo = ttk.Combobox(card, values=labels, state="readonly", width=44)
    module_combo.grid(row=0, column=1, sticky="ew", pady=8)

    if preselect_module_id:
        match = next(
            (m["label"] for m in modules_list if str(m["value"]) == str(preselect_module_id)),
            None,
        )
        if match:
            module_combo.set(match)
    if not module_combo.get() and labels:
        module_combo.set(labels[0])

    ttk.Label(card, text="Shipment Quantity *", style="FormLabel.TLabel").grid(
        row=1, column=0, sticky="w", padx=(0, 18), pady=8
    )
    qty_entry = ttk.Entry(card, width=47)
    _attach_placeholder(qty_entry, "e.g. 10")
    qty_entry.grid(row=1, column=1, sticky="ew", pady=8)

    error_var = tk.StringVar(value="")
    tk.Label(
        card,
        textvariable=error_var,
        font=(FONT_FAMILY, 9),
        bg=PALETTE["surface"],
        fg=PALETTE["danger_text"],
        anchor="w",
    ).grid(row=2, column=0, columnspan=2, sticky="ew", pady=(6, 0))

    def submit(_event=None):
        error_var.set("")
        selected_label = module_combo.get().strip()
        module_id = module_map.get(selected_label)
        if not module_id:
            error_var.set("Select a module type.")
            return
        raw_qty = "" if getattr(qty_entry, "_hint_active", False) else qty_entry.get().strip()
        try:
            qty = int(raw_qty)
            if qty <= 0:
                raise ValueError
        except ValueError:
            error_var.set("Shipment quantity must be a whole number greater than 0.")
            qty_entry.focus_set()
            dialog.bell()
            return

        try:
            linked = database.fetch_one(
                queries.SUPPLIER_MODULE_EXISTS_QUERY, (supplier_id, module_id)
            )
            statements = []
            if linked is None:
                statements.append(
                    (
                        queries.insert_relationship_query("SUPPLIER_MODULE", "SUPPLIER_ID"),
                        (supplier_id, module_id),
                    )
                )
            statements.append((queries.INCREMENT_MODULE_QUANTITY_QUERY, (qty, module_id)))
            database.execute_transaction(statements)
        except database.DatabaseError as error:
            error_var.set(str(error))
            dialog.bell()
            return

        dialog.destroy()
        if on_saved is not None:
            on_saved()
        show_toast(parent, f"Shipment received (+{qty} units added to stock).")

    actions = ttk.Frame(card, style="Card.TFrame")
    actions.grid(row=3, column=0, columnspan=2, pady=(16, 0), sticky="ew")
    actions.columnconfigure(0, weight=1)
    actions.columnconfigure(1, weight=1)
    ttk.Button(
        actions, text="Confirm Shipment", style="Primary.TButton", command=submit
    ).grid(row=0, column=0, padx=(0, 6), sticky="ew")
    ttk.Button(
        actions, text="Cancel", style="Secondary.TButton", command=dialog.destroy
    ).grid(row=0, column=1, padx=(6, 0), sticky="ew")

    card.columnconfigure(1, weight=1)
    dialog.bind("<Return>", submit)
    dialog.bind("<Escape>", lambda _event: dialog.destroy())
    center_window(dialog, parent)
