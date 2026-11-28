"""Entry point and Figma-inspired SaaS workspace for Repair Management."""

from datetime import date, datetime
import tkinter as tk
from tkinter import ttk

import customers
import database
import devices
import modules
import payments
import repair_shops
import repairs
import suppliers
from ui_common import (
    APP_NAME,
    CURRENCY_CODE,
    DATE_DISPLAY_FORMAT,
    FONT_FAMILY,
    PALETTE,
    apply_theme,
    build_entity_view,
    center_window,
    enable_dpi_awareness,
    format_currency,
    open_record_form,
)

APP_VERSION = "1.1"

STATUS_ORDER = [
    "Received",
    "In Progress",
    "Waiting for Parts",
    "Completed",
    "Cancelled",
]
STATUS_COLORS = {
    "Received": PALETTE["muted"],
    "In Progress": PALETTE["primary"],
    "Waiting for Parts": PALETTE["warning"],
    "Completed": PALETTE["success"],
    "Cancelled": "#94A3B8",
}
STATUS_SHORT = {
    "In Progress": "In progress",
    "Waiting for Parts": "Waiting parts",
}

DASHBOARD_STATS_QUERY = """
    SELECT
        (SELECT COUNT(*) FROM CUSTOMER) AS CUSTOMERS,
        (SELECT COUNT(*) FROM DEVICE) AS DEVICES,
        (SELECT COUNT(*) FROM REPAIRS
         WHERE STATUS NOT IN ('Completed', 'Cancelled')) AS ACTIVE_REPAIRS,
        (SELECT COALESCE(SUM(AMOUNT), 0) FROM PAYMENT
         WHERE STATUS = 'Paid') AS REVENUE
"""

PIPELINE_QUERY = """
    SELECT STATUS, COUNT(*) AS CNT
    FROM REPAIRS
    GROUP BY STATUS
"""

RECENT_REPAIRS_QUERY = """
    SELECT TOP 5
           r.REPAIR_ID,
           c.NAME AS CUSTOMER_NAME,
           CONCAT(d.BRAND, ' ', d.MODEL_NUM) AS DEVICE_NAME,
           s.NAME AS SHOP_NAME,
           r.STATUS,
           r.DATE_IN
    FROM REPAIRS AS r
    JOIN DEVICE AS d ON d.DEVICE_ID = r.DEVICE_ID
    JOIN CUSTOMER AS c ON c.CUSTOMER_ID = d.CUSTOMER_ID
    JOIN REPAIR_SHOP AS s ON s.REPAIR_SHOP_ID = r.REPAIR_SHOP_ID
    ORDER BY r.DATE_IN DESC, r.REPAIR_ID DESC
"""

CUSTOMER_BALANCES_QUERY = """
    SELECT TOP 6
           c.CUSTOMER_ID,
           c.NAME,
           c.PHONE,
           COALESCE(SUM(r.REPAIR_COST), 0) AS TOTAL_COST,
           COALESCE(SUM(p.PAID_TOTAL), 0) AS TOTAL_PAID,
           CASE
               WHEN COALESCE(SUM(r.REPAIR_COST), 0) - COALESCE(SUM(p.PAID_TOTAL), 0) < 0 THEN 0
               ELSE COALESCE(SUM(r.REPAIR_COST), 0) - COALESCE(SUM(p.PAID_TOTAL), 0)
           END AS REMAINING
    FROM CUSTOMER AS c
    JOIN DEVICE AS d ON d.CUSTOMER_ID = c.CUSTOMER_ID
    JOIN REPAIRS AS r ON r.DEVICE_ID = d.DEVICE_ID
    LEFT JOIN (
        SELECT REPAIR_ID, SUM(AMOUNT) AS PAID_TOTAL
        FROM PAYMENT
        WHERE STATUS = 'Paid'
        GROUP BY REPAIR_ID
    ) AS p ON p.REPAIR_ID = r.REPAIR_ID
    GROUP BY c.CUSTOMER_ID, c.NAME, c.PHONE
    HAVING COALESCE(SUM(r.REPAIR_COST), 0) - COALESCE(SUM(p.PAID_TOTAL), 0) > 0
    ORDER BY REMAINING DESC, c.NAME
"""


def _fetch_dashboard_stats():
    """Fetch live summary metrics in a single connection."""
    stats = {
        "customers": "—",
        "devices": "—",
        "repairs": "—",
        "revenue": "—",
        "connected": False,
        "pipeline": [],
        "recent": [],
        "balances": [],
        "total_repairs": 0,
    }
    try:
        stat_rows, pipeline_rows, recent_rows, balance_rows = database.fetch_many(
            [
                (DASHBOARD_STATS_QUERY, ()),
                (PIPELINE_QUERY, ()),
                (RECENT_REPAIRS_QUERY, ()),
                (CUSTOMER_BALANCES_QUERY, ()),
            ]
        )
    except database.DatabaseError:
        return stats

    if not stat_rows:
        return stats

    row = stat_rows[0]
    stats["customers"] = f"{int(row['CUSTOMERS']):,}"
    stats["devices"] = f"{int(row['DEVICES']):,}"
    stats["repairs"] = f"{int(row['ACTIVE_REPAIRS']):,}"
    stats["revenue"] = format_currency(row["REVENUE"])

    counts = {str(item["STATUS"]): int(item["CNT"]) for item in pipeline_rows}
    extras = sorted(name for name in counts if name not in STATUS_ORDER)
    stats["pipeline"] = [
        (name, counts.get(name, 0)) for name in STATUS_ORDER + extras
    ]
    stats["total_repairs"] = sum(counts.values())
    stats["recent"] = recent_rows
    stats["balances"] = balance_rows
    stats["connected"] = True
    return stats


def _create_kpi_card(
    parent, title, value, subtitle, accent_color, tint_color, icon_text, on_click=None
):
    """Build a crisp KPI metric card with a tinted icon badge."""
    card = tk.Frame(
        parent,
        bg=PALETTE["surface"],
        highlightbackground=PALETTE["border"],
        highlightthickness=1,
        padx=16,
        pady=12,
    )
    top = tk.Frame(card, bg=PALETTE["surface"])
    top.pack(fill="x")

    title_label = tk.Label(
        top,
        text=title.upper(),
        font=(FONT_FAMILY, 8, "bold"),
        bg=PALETTE["surface"],
        fg=PALETTE["muted"],
    )
    title_label.pack(side="left", anchor="center")

    badge = tk.Label(
        top,
        text=icon_text,
        font=(FONT_FAMILY, 10, "bold"),
        bg=tint_color,
        fg=accent_color,
        width=3,
        pady=3,
    )
    badge.pack(side="right")

    val_label = tk.Label(
        card,
        text=value,
        font=(FONT_FAMILY, 21, "bold"),
        bg=PALETTE["surface"],
        fg=PALETTE["text"],
        anchor="w",
    )
    val_label.pack(fill="x", pady=(8, 2))

    subtitle_label = tk.Label(
        card,
        text=subtitle,
        font=(FONT_FAMILY, 9),
        bg=PALETTE["surface"],
        fg=PALETTE["muted"],
        anchor="w",
    )
    subtitle_label.pack(fill="x")

    if on_click is not None:
        def on_enter(_event):
            card.configure(highlightbackground=PALETTE["primary"])

        def on_leave(_event):
            card.configure(highlightbackground=PALETTE["border"])

        for widget in (card, top, title_label, badge, val_label, subtitle_label):
            widget.configure(cursor="hand2")
            widget.bind("<Button-1>", lambda _event: on_click())
            widget.bind("<Enter>", on_enter)
            widget.bind("<Leave>", on_leave)

    card.value_label = val_label
    card.on_click = on_click
    return card


def _create_quick_card(parent, title, subtitle, accent_color, tint_color, icon_text, on_click):
    """Build a clickable module card for the Dashboard overview."""
    card = tk.Frame(
        parent,
        bg=PALETTE["surface"],
        highlightbackground=PALETTE["border"],
        highlightthickness=1,
        cursor="hand2",
        padx=16,
        pady=12,
    )

    icon_badge = tk.Label(
        card,
        text=icon_text,
        font=(FONT_FAMILY, 11, "bold"),
        bg=tint_color,
        fg=accent_color,
        width=3,
        pady=7,
    )
    icon_badge.pack(side="left", padx=(0, 12))

    inner = tk.Frame(card, bg=PALETTE["surface"])
    inner.pack(side="left", fill="both", expand=True)

    title_lbl = tk.Label(
        inner,
        text=title,
        font=(FONT_FAMILY, 10, "bold"),
        bg=PALETTE["surface"],
        fg=PALETTE["text"],
        anchor="w",
    )
    title_lbl.pack(fill="x")

    sub_lbl = tk.Label(
        inner,
        text=subtitle,
        font=(FONT_FAMILY, 9),
        bg=PALETTE["surface"],
        fg=PALETTE["muted"],
        anchor="w",
        pady=2,
    )
    sub_lbl.pack(fill="x")

    arrow_lbl = tk.Label(
        card,
        text="›",
        font=(FONT_FAMILY, 16, "bold"),
        bg=PALETTE["surface"],
        fg=PALETTE["border_strong"],
    )
    arrow_lbl.pack(side="right", padx=(8, 0))

    def on_enter(_event):
        card.configure(highlightbackground=PALETTE["primary"])
        for widget in (card, inner, title_lbl, sub_lbl, arrow_lbl):
            widget.configure(bg=PALETTE["surface_hover"])
        title_lbl.configure(fg=PALETTE["primary_hover"])
        arrow_lbl.configure(fg=PALETTE["primary"])

    def on_leave(_event):
        card.configure(highlightbackground=PALETTE["border"])
        for widget in (card, inner, title_lbl, sub_lbl, arrow_lbl):
            widget.configure(bg=PALETTE["surface"])
        title_lbl.configure(fg=PALETTE["text"])
        arrow_lbl.configure(fg=PALETTE["border_strong"])

    for widget in (card, icon_badge, inner, title_lbl, sub_lbl, arrow_lbl):
        widget.bind("<Enter>", on_enter)
        widget.bind("<Leave>", on_leave)
        widget.bind("<Button-1>", lambda _event: on_click())

    return card


def _apply_connection_badge(dot, label, connected, dark=False):
    """Paint a connection dot and label for the current connection state."""
    if connected is True:
        dot.configure(fg="#34D399")
        label.configure(
            text="Connected",
            fg="#CBD5E1" if dark else PALETTE["text_secondary"],
        )
    elif connected is False:
        dot.configure(fg="#F87171")
        label.configure(
            text="Offline",
            fg="#FCA5A5" if dark else PALETTE["danger_text"],
        )
    else:
        dot.configure(fg=PALETTE["sidebar_muted"] if dark else PALETTE["muted"])
        label.configure(
            text="Checking…",
            fg=PALETTE["sidebar_muted"] if dark else PALETTE["muted"],
        )


def build_app():
    enable_dpi_awareness()
    root = tk.Tk()
    root.title(f"{APP_NAME} — Repair Management")
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()
    window_width = min(1440, max(1120, screen_width - 80))
    window_height = min(860, max(680, screen_height - 100))
    root.geometry(f"{window_width}x{window_height}")
    root.minsize(min(1120, window_width), min(660, window_height))
    apply_theme(root)

    settings = database.settings()
    connection_state = {"value": None}
    connection_widgets = []

    def register_connection_badge(dot, label, dark=False):
        connection_widgets.append((dot, label, dark))
        _apply_connection_badge(dot, label, connection_state["value"], dark)

    def set_connection_state(connected):
        connection_state["value"] = connected
        alive = []
        for dot, label, dark in connection_widgets:
            try:
                if dot.winfo_exists() and label.winfo_exists():
                    _apply_connection_badge(dot, label, connected, dark)
                    alive.append((dot, label, dark))
            except tk.TclError:
                pass
        connection_widgets[:] = alive

    # App shell: left dark sidebar + right workspace
    sidebar = tk.Frame(root, bg=PALETTE["sidebar_bg"], width=248)
    sidebar.pack(side="left", fill="y")
    sidebar.pack_propagate(False)

    workspace = tk.Frame(root, bg=PALETTE["bg"])
    workspace.pack(side="right", fill="both", expand=True)

    # Sidebar brand header
    brand = tk.Frame(sidebar, bg=PALETTE["sidebar_bg"], padx=20, pady=16)
    brand.pack(fill="x")

    badge = tk.Label(
        brand,
        text="RM",
        font=(FONT_FAMILY, 11, "bold"),
        bg=PALETTE["primary"],
        fg="#FFFFFF",
        width=3,
        pady=4,
    )
    badge.pack(side="left", padx=(0, 12))

    brand_text = tk.Frame(brand, bg=PALETTE["sidebar_bg"])
    brand_text.pack(side="left", fill="x")
    tk.Label(
        brand_text,
        text=APP_NAME,
        font=(FONT_FAMILY, 13, "bold"),
        bg=PALETTE["sidebar_bg"],
        fg="#FFFFFF",
        anchor="w",
    ).pack(anchor="w")
    tk.Label(
        brand_text,
        text="Management Suite",
        font=(FONT_FAMILY, 9),
        bg=PALETTE["sidebar_bg"],
        fg=PALETTE["sidebar_muted"],
        anchor="w",
    ).pack(anchor="w")

    tk.Frame(sidebar, bg=PALETTE["sidebar_sep"], height=1).pack(
        fill="x", padx=16, pady=(0, 10)
    )

    sections = [
        (
            "dashboard",
            "Dashboard",
            "Overview & live metrics",
            PALETTE["primary"],
            "#EFF6FF",
            "◈",
            None,
        ),
        (
            "customers",
            "Customers",
            "Client profiles & contacts",
            PALETTE["primary"],
            "#EFF6FF",
            "CU",
            customers.CONFIG,
        ),
        (
            "devices",
            "Devices",
            "Registered customer devices",
            PALETTE["purple"],
            "#F5F3FF",
            "DV",
            devices.CONFIG,
        ),
        (
            "repair_shops",
            "Repair Shops",
            "Service centers & staff",
            PALETTE["success"],
            "#ECFDF5",
            "RS",
            repair_shops.CONFIG,
        ),
        (
            "suppliers",
            "Module Suppliers",
            "Vendors & supplied parts",
            PALETTE["warning"],
            "#FFFBEB",
            "MS",
            suppliers.CONFIG,
        ),
        (
            "modules",
            "Modules",
            "Parts catalog & inventory",
            PALETTE["primary"],
            "#EFF6FF",
            "MD",
            modules.CONFIG,
        ),
        (
            "repairs",
            "Repairs",
            "Tickets, status & costs",
            PALETTE["danger"],
            "#FEF2F2",
            "RP",
            repairs.CONFIG,
        ),
        (
            "payments",
            "Payments",
            "Invoices & payment tracking",
            PALETTE["success"],
            "#ECFDF5",
            "PY",
            payments.CONFIG,
        ),
    ]

    nav_buttons = {}
    current_view = {"frame": None, "key": None}

    def render_dashboard():
        dash = tk.Frame(workspace, bg=PALETTE["bg"])

        header = tk.Frame(dash, bg=PALETTE["bg"])
        header.pack(fill="x", padx=28, pady=(18, 12))

        title_col = tk.Frame(header, bg=PALETTE["bg"])
        title_col.pack(side="left")
        tk.Label(
            title_col,
            text="Dashboard",
            font=(FONT_FAMILY, 20, "bold"),
            bg=PALETTE["bg"],
            fg=PALETTE["text"],
        ).pack(anchor="w")
        tk.Label(
            title_col,
            text="Real-time overview of your repair center operations",
            font=(FONT_FAMILY, 10),
            bg=PALETTE["bg"],
            fg=PALETTE["muted"],
        ).pack(anchor="w", pady=(2, 0))
        updated_var = tk.StringVar(value="Loading live data…")
        tk.Label(
            title_col,
            textvariable=updated_var,
            font=(FONT_FAMILY, 8),
            bg=PALETTE["bg"],
            fg=PALETTE["muted"],
        ).pack(anchor="w", pady=(2, 0))

        right_controls = tk.Frame(header, bg=PALETTE["bg"])
        right_controls.pack(side="right", anchor="center")
        dash_dot = tk.Label(
            right_controls,
            text="●",
            font=(FONT_FAMILY, 11),
            bg=PALETTE["bg"],
            fg=PALETTE["muted"],
        )
        dash_dot.pack(side="left")
        dash_conn = tk.Label(
            right_controls,
            text="Checking…",
            font=(FONT_FAMILY, 9, "bold"),
            bg=PALETTE["bg"],
            fg=PALETTE["muted"],
        )
        dash_conn.pack(side="left", padx=(6, 14))
        register_connection_badge(dash_dot, dash_conn)

        stats = _fetch_dashboard_stats()
        set_connection_state(stats["connected"])

        kpi_row = tk.Frame(dash, bg=PALETTE["bg"])
        kpi_row.pack(fill="x", padx=28, pady=(0, 14))
        for index in range(4):
            kpi_row.columnconfigure(index, weight=1, uniform="kpi")

        kpi_defs = [
            (
                "Total Customers",
                stats["customers"],
                "Registered clients",
                PALETTE["primary"],
                "#EFF6FF",
                "CU",
                lambda: select_section("customers"),
            ),
            (
                "Devices",
                stats["devices"],
                "Tracked hardware",
                PALETTE["purple"],
                "#F5F3FF",
                "DV",
                lambda: select_section("devices"),
            ),
            (
                "Active Repairs",
                stats["repairs"],
                "Open service tickets",
                PALETTE["warning"],
                "#FFFBEB",
                "RP",
                lambda: select_section("repairs"),
            ),
            (
                "Paid Revenue",
                stats["revenue"],
                "Completed payments",
                PALETTE["success"],
                "#ECFDF5",
                "EGP",
                lambda: select_section("payments"),
            ),
        ]
        kpi_cards = []
        for index, (
            label,
            value,
            subtitle,
            color,
            tint,
            icon_text,
            on_click,
        ) in enumerate(kpi_defs):
            card = _create_kpi_card(
                kpi_row,
                label,
                value,
                subtitle,
                color,
                tint,
                icon_text,
                on_click=on_click,
            )
            pad_right = 0 if index == 3 else 12
            card.grid(row=0, column=index, sticky="ew", padx=(0, pad_right))
            kpi_cards.append(card)

        content = tk.Frame(dash, bg=PALETTE["bg"])
        content.pack(fill="both", expand=True, padx=28, pady=(0, 18))
        content.columnconfigure(0, weight=3, minsize=470)
        content.columnconfigure(1, weight=2, minsize=330)
        content.rowconfigure(0, weight=1)

        modules_col = tk.Frame(content, bg=PALETTE["bg"])
        modules_col.grid(row=0, column=0, sticky="nsew", padx=(0, 16))

        tk.Label(
            modules_col,
            text="Modules & Workspace",
            font=(FONT_FAMILY, 12, "bold"),
            bg=PALETTE["bg"],
            fg=PALETTE["text"],
        ).pack(anchor="w", pady=(0, 10))

        modules_grid = tk.Frame(modules_col, bg=PALETTE["bg"])
        modules_grid.pack(fill="x")
        modules_grid.columnconfigure(0, weight=1, uniform="qcards")
        modules_grid.columnconfigure(1, weight=1, uniform="qcards")

        module_items = [section for section in sections if section[0] != "dashboard"]
        for index, (key, title, subtitle, color, tint, icon_text, _cfg) in enumerate(
            module_items
        ):
            row, column = index // 2, index % 2
            quick_card = _create_quick_card(
                modules_grid,
                title,
                subtitle,
                color,
                tint,
                icon_text,
                lambda key=key: select_section(key),
            )
            if index == len(module_items) - 1 and len(module_items) % 2 == 1:
                quick_card.grid(row=row, column=0, columnspan=2, pady=5, sticky="ew")
            else:
                pad_right = 0 if column == 1 else 10
                quick_card.grid(
                    row=row,
                    column=column,
                    padx=(0, pad_right),
                    pady=5,
                    sticky="ew",
                )

        right_col = tk.Frame(content, bg=PALETTE["bg"])
        right_col.grid(row=0, column=1, sticky="nsew")

        # Repair pipeline card
        pipeline_card = tk.Frame(
            right_col,
            bg=PALETTE["surface"],
            highlightbackground=PALETTE["border"],
            highlightthickness=1,
            padx=14,
            pady=10,
        )
        pipeline_card.pack(fill="x", pady=(0, 12))
        pipeline_head = tk.Frame(pipeline_card, bg=PALETTE["surface"])
        pipeline_head.pack(fill="x")
        tk.Label(
            pipeline_head,
            text="Repair Pipeline",
            font=(FONT_FAMILY, 11, "bold"),
            bg=PALETTE["surface"],
            fg=PALETTE["text"],
        ).pack(side="left")
        pipeline_total = tk.Label(
            pipeline_head,
            text="—",
            font=(FONT_FAMILY, 8, "bold"),
            bg=PALETTE["surface_alt"],
            fg=PALETTE["text_secondary"],
            padx=7,
            pady=1,
        )
        pipeline_total.pack(side="right")
        pipeline_body = tk.Frame(pipeline_card, bg=PALETTE["surface"])
        pipeline_body.pack(fill="x", pady=(8, 0))

        # Activity card with tabs: Recent Repairs / Customer Balances
        activity_card = tk.Frame(
            right_col,
            bg=PALETTE["surface"],
            highlightbackground=PALETTE["border"],
            highlightthickness=1,
            padx=14,
            pady=10,
        )
        activity_card.pack(fill="both", expand=True)

        activity_head = tk.Frame(activity_card, bg=PALETTE["surface"])
        activity_head.pack(fill="x")

        tab_bar = tk.Frame(activity_head, bg=PALETTE["surface"])
        tab_bar.pack(side="left")

        activity_tabs = {}
        activity_state = {"active": "recent"}

        def make_activity_tab(name, text):
            holder = tk.Frame(tab_bar, bg=PALETTE["surface"])
            holder.pack(side="left", padx=(0, 12))
            label = tk.Label(
                holder,
                text=text,
                font=(FONT_FAMILY, 10, "bold"),
                bg=PALETTE["surface"],
                fg=PALETTE["muted"],
                cursor="hand2",
            )
            label.pack()
            underline = tk.Frame(holder, bg=PALETTE["surface"], height=2)
            underline.pack(fill="x", pady=(3, 0))
            for widget in (holder, label):
                widget.bind(
                    "<Button-1>",
                    lambda _event, tab_name=name: switch_activity_tab(tab_name),
                )
            activity_tabs[name] = (label, underline)

        make_activity_tab("recent", "Recent Repairs")
        make_activity_tab("balances", "Balances")

        due_badge = tk.Label(
            activity_head,
            text="—",
            font=(FONT_FAMILY, 8, "bold"),
            bg="#FEF2F2",
            fg="#991B1B",
            padx=7,
            pady=1,
        )

        activity_link = tk.Label(
            activity_head,
            text="View all  ›",
            font=(FONT_FAMILY, 8, "bold"),
            bg=PALETTE["surface"],
            fg=PALETTE["primary"],
            cursor="hand2",
        )
        activity_link.pack(side="right")
        activity_link.bind(
            "<Enter>",
            lambda _event: activity_link.configure(fg=PALETTE["primary_hover"]),
        )
        activity_link.bind(
            "<Leave>", lambda _event: activity_link.configure(fg=PALETTE["primary"])
        )

        activity_body = tk.Frame(activity_card, bg=PALETTE["surface"])
        activity_body.pack(fill="both", expand=True, pady=(8, 0))

        # Recent repairs pane
        recent_pane = tk.Frame(activity_body, bg=PALETTE["surface"])
        recent_pane.columnconfigure(0, weight=1)
        recent_pane.rowconfigure(0, weight=1)
        recent_tree = ttk.Treeview(
            recent_pane,
            columns=("device", "status", "date"),
            show="headings",
            height=3,
            selectmode="browse",
            style="Dashboard.Treeview",
        )
        recent_tree.heading("device", text="Device", anchor="w")
        recent_tree.heading("status", text="Status", anchor="center")
        recent_tree.heading("date", text="Date", anchor="center")
        recent_tree.column("device", width=150, minwidth=110, anchor="w", stretch=True)
        recent_tree.column("status", width=95, minwidth=80, anchor="center", stretch=False)
        recent_tree.column("date", width=72, minwidth=64, anchor="center", stretch=False)
        for status_value, style in repairs.CONFIG.get("status_styles", {}).items():
            tag_name = "status::" + status_value.replace(" ", "_")
            if isinstance(style, dict):
                recent_tree.tag_configure(
                    tag_name,
                    background=style.get("bg", PALETTE["surface"]),
                    foreground=style.get("fg", PALETTE["text"]),
                )
            else:
                recent_tree.tag_configure(tag_name, background=style)
        recent_tree.grid(row=0, column=0, sticky="nsew")
        recent_scroll = ttk.Scrollbar(
            recent_pane, orient="vertical", command=recent_tree.yview
        )
        recent_scroll.grid(row=0, column=1, sticky="ns")
        recent_tree.configure(yscrollcommand=recent_scroll.set)
        recent_empty = tk.Label(
            recent_pane,
            text="No repairs yet.",
            font=(FONT_FAMILY, 9),
            bg=PALETTE["surface"],
            fg=PALETTE["muted"],
        )

        def open_recent_repair(_event=None):
            selection = recent_tree.selection()
            if selection:
                select_section("repairs", focus_id=selection[0], open_form=True)
            else:
                select_section("repairs")

        recent_tree.bind("<Double-1>", open_recent_repair)

        # Customer balances pane
        balances_pane = tk.Frame(activity_body, bg=PALETTE["surface"])
        balances_pane.columnconfigure(0, weight=1)
        balances_pane.rowconfigure(0, weight=1)
        balances_tree = ttk.Treeview(
            balances_pane,
            columns=("customer", "paid", "remaining"),
            show="headings",
            height=3,
            selectmode="browse",
            style="Dashboard.Treeview",
        )
        balances_tree.heading("customer", text="Customer", anchor="w")
        balances_tree.heading("paid", text="Paid", anchor="e")
        balances_tree.heading("remaining", text="Remaining", anchor="e")
        balances_tree.column("customer", width=120, minwidth=80, anchor="w", stretch=True)
        balances_tree.column("paid", width=95, minwidth=80, anchor="e", stretch=False)
        balances_tree.column("remaining", width=100, minwidth=80, anchor="e", stretch=False)
        balances_tree.tag_configure("due", background="#FEF2F2", foreground="#991B1B")
        balances_tree.grid(row=0, column=0, sticky="nsew")
        balances_scroll = ttk.Scrollbar(
            balances_pane, orient="vertical", command=balances_tree.yview
        )
        balances_scroll.grid(row=0, column=1, sticky="ns")
        balances_tree.configure(yscrollcommand=balances_scroll.set)
        balances_empty = tk.Label(
            balances_pane,
            text="All customers are settled up.",
            font=(FONT_FAMILY, 9),
            bg=PALETTE["surface"],
            fg=PALETTE["muted"],
        )

        balance_names = {}

        def open_balance_customer(_event=None):
            selection = balances_tree.selection()
            if not selection:
                select_section("payments")
                return
            name = balance_names.get(selection[0])
            if name:
                select_section("payments", search_term=name)
            else:
                select_section("payments")

        balances_tree.bind("<Double-1>", open_balance_customer)

        def switch_activity_tab(name):
            activity_state["active"] = name
            for tab_name, (label, underline) in activity_tabs.items():
                active = tab_name == name
                label.configure(
                    fg=PALETTE["primary"] if active else PALETTE["muted"]
                )
                underline.configure(
                    bg=PALETTE["primary"] if active else PALETTE["surface"]
                )
            if name == "recent":
                balances_pane.pack_forget()
                due_badge.pack_forget()
                recent_pane.pack(fill="both", expand=True)
                activity_link.configure(text="View all  ›")
            else:
                recent_pane.pack_forget()
                balances_pane.pack(fill="both", expand=True)
                due_badge.pack(side="left", padx=(2, 0))
                activity_link.configure(text="Payments  ›")

        def open_activity_target(_event=None):
            if activity_state["active"] == "recent":
                select_section("repairs")
            else:
                select_section("payments")

        activity_link.bind("<Button-1>", open_activity_target)
        switch_activity_tab("recent")

        def update_pipeline(current):
            for child in pipeline_body.winfo_children():
                child.destroy()
            if not current["connected"]:
                pipeline_total.configure(text="—")
                tk.Label(
                    pipeline_body,
                    text="Connect to SQL Server to see the pipeline.",
                    font=(FONT_FAMILY, 9),
                    bg=PALETTE["surface"],
                    fg=PALETTE["muted"],
                    anchor="w",
                ).pack(fill="x", pady=(2, 0))
                return
            total = current["total_repairs"]
            pipeline_total.configure(text=f"{total:,} total")
            if total == 0:
                tk.Label(
                    pipeline_body,
                    text="No repairs yet.",
                    font=(FONT_FAMILY, 9),
                    bg=PALETTE["surface"],
                    fg=PALETTE["muted"],
                    anchor="w",
                ).pack(fill="x", pady=(2, 0))
                return
            max_count = max((count for _status, count in current["pipeline"]), default=0)
            max_count = max(max_count, 1)
            for status, count in current["pipeline"]:
                color = STATUS_COLORS.get(status, PALETTE["muted"])
                row = tk.Frame(pipeline_body, bg=PALETTE["surface"], cursor="hand2")
                row.pack(fill="x", pady=(0, 6))
                top = tk.Frame(row, bg=PALETTE["surface"], cursor="hand2")
                top.pack(fill="x")
                dot_label = tk.Label(
                    top,
                    text="●",
                    font=(FONT_FAMILY, 9),
                    bg=PALETTE["surface"],
                    fg=color,
                    cursor="hand2",
                )
                dot_label.pack(side="left")
                status_label = tk.Label(
                    top,
                    text=status,
                    font=(FONT_FAMILY, 9),
                    bg=PALETTE["surface"],
                    fg=PALETTE["text_secondary"],
                    cursor="hand2",
                )
                status_label.pack(side="left", padx=(6, 0))
                count_label = tk.Label(
                    top,
                    text=f"{count:,}",
                    font=(FONT_FAMILY, 9, "bold"),
                    bg=PALETTE["surface"],
                    fg=PALETTE["text"],
                    cursor="hand2",
                )
                count_label.pack(side="right")
                track = tk.Frame(
                    pipeline_body,
                    bg=PALETTE["surface_alt"],
                    height=5,
                    cursor="hand2",
                )
                track.pack(fill="x", pady=(3, 0))
                track.pack_propagate(False)
                if count:
                    fill = tk.Frame(track, bg=color, height=5)
                    fill.place(x=0, y=0, relwidth=count / max_count, relheight=1)

                def on_pipeline_enter(
                    _event, s_label=status_label, c_label=count_label
                ):
                    s_label.configure(fg=PALETTE["primary"])
                    c_label.configure(fg=PALETTE["primary"])

                def on_pipeline_leave(
                    _event, s_label=status_label, c_label=count_label
                ):
                    s_label.configure(fg=PALETTE["text_secondary"])
                    c_label.configure(fg=PALETTE["text"])

                for widget in (row, top, dot_label, status_label, count_label, track):
                    widget.bind(
                        "<Button-1>",
                        lambda _event, s=status: select_section(
                            "repairs", status_filter=s
                        ),
                    )
                    widget.bind("<Enter>", on_pipeline_enter)
                    widget.bind("<Leave>", on_pipeline_leave)

        def update_recent(current):
            recent_tree.delete(*recent_tree.get_children())
            if not current["connected"]:
                recent_empty.configure(
                    text="Connect to SQL Server to see recent repairs."
                )
                recent_empty.place(relx=0.5, rely=0.5, anchor="center")
                return
            if not current["recent"]:
                recent_empty.configure(text="No repairs yet.")
                recent_empty.place(relx=0.5, rely=0.5, anchor="center")
                return
            recent_empty.place_forget()
            for item in current["recent"]:
                status = str(item["STATUS"] or "")
                date_value = item["DATE_IN"]
                date_text = (
                    date_value.strftime(DATE_DISPLAY_FORMAT)
                    if isinstance(date_value, date)
                    else str(date_value)
                )
                device = f"{item['CUSTOMER_NAME']} · {item['DEVICE_NAME']}"
                tag = "status::" + status.replace(" ", "_")
                recent_tree.insert(
                    "",
                    "end",
                    iid=str(item["REPAIR_ID"]),
                    values=(device, f"● {STATUS_SHORT.get(status, status)}", date_text),
                    tags=(tag,),
                )

        def update_balances(current):
            balances_tree.delete(*balances_tree.get_children())
            balance_names.clear()
            if not current["connected"]:
                due_badge.configure(text="—", bg=PALETTE["surface_alt"], fg=PALETTE["muted"])
                balances_empty.configure(
                    text="Connect to SQL Server to see customer balances."
                )
                balances_empty.place(relx=0.5, rely=0.5, anchor="center")
                return
            if not current["balances"]:
                due_badge.configure(text="0 due", bg="#ECFDF5", fg="#047857")
                balances_empty.configure(text="All customers are settled up.")
                balances_empty.place(relx=0.5, rely=0.5, anchor="center")
                return
            due_badge.configure(
                text=f"{len(current['balances'])} due",
                bg="#FEF2F2",
                fg="#991B1B",
            )
            balances_empty.place_forget()
            for item in current["balances"]:
                customer_id = str(item["CUSTOMER_ID"])
                balance_names[customer_id] = str(item["NAME"])
                balances_tree.insert(
                    "",
                    "end",
                    iid=customer_id,
                    values=(
                        item["NAME"],
                        format_currency(item["TOTAL_PAID"]),
                        format_currency(item["REMAINING"]),
                    ),
                    tags=("due",),
                )

        def apply_stats(current):
            kpi_cards[0].value_label.configure(text=current["customers"])
            kpi_cards[1].value_label.configure(text=current["devices"])
            kpi_cards[2].value_label.configure(text=current["repairs"])
            kpi_cards[3].value_label.configure(text=current["revenue"])
            set_connection_state(current["connected"])
            update_pipeline(current)
            update_recent(current)
            update_balances(current)
            updated_var.set("Updated " + datetime.now().strftime("%H:%M:%S"))

        def refresh_stats():
            apply_stats(_fetch_dashboard_stats())

        ttk.Button(
            right_controls,
            text="+ Customer",
            style="Secondary.TButton",
            command=lambda: open_record_form(root, customers.CONFIG, refresh_stats),
        ).pack(side="left", padx=(0, 6))
        ttk.Button(
            right_controls,
            text="+ Repair",
            style="Secondary.TButton",
            command=lambda: open_record_form(root, repairs.CONFIG, refresh_stats),
        ).pack(side="left", padx=(0, 6))
        ttk.Button(
            right_controls,
            text="+ Payment",
            style="Secondary.TButton",
            command=lambda: open_record_form(root, payments.CONFIG, refresh_stats),
        ).pack(side="left", padx=(0, 8))
        ttk.Button(
            right_controls,
            text="↻  Refresh",
            style="Primary.TButton",
            command=refresh_stats,
        ).pack(side="left")

        apply_stats(stats)
        return dash

    def select_section(
        key, status_filter=None, search_term=None, focus_id=None, open_form=False
    ):
        if current_view["frame"] is not None:
            current_view["frame"].destroy()

        current_view["key"] = key
        for nav_key, widgets in nav_buttons.items():
            active = nav_key == key
            bg = PALETTE["sidebar_active"] if active else PALETTE["sidebar_bg"]
            fg = "#FFFFFF" if active else PALETTE["sidebar_text"]
            row, text_col, title_lbl, sub_lbl, indicator, icon = widgets
            row.configure(bg=bg)
            text_col.configure(bg=bg)
            title_lbl.configure(
                bg=bg,
                fg=fg,
                font=(FONT_FAMILY, 10, "bold" if active else "normal"),
            )
            sub_lbl.configure(
                bg=bg,
                fg="#BFDBFE" if active else PALETTE["sidebar_muted"],
            )
            indicator.configure(bg="#93C5FD" if active else PALETTE["sidebar_bg"])

        section_cfg = next(section[6] for section in sections if section[0] == key)
        if section_cfg is None:
            frame = render_dashboard()
        else:
            frame = build_entity_view(
                workspace,
                section_cfg,
                dialog_parent=root,
                on_connection=set_connection_state,
            )
        frame.pack(fill="both", expand=True)
        current_view["frame"] = frame

        if status_filter is not None and hasattr(frame, "set_status_filter"):
            frame.set_status_filter(status_filter)
        if search_term and hasattr(frame, "search_var"):
            frame.search_var.set(search_term)
        if focus_id is not None and hasattr(frame, "tree"):
            iid = str(focus_id)
            if frame.tree.exists(iid):
                frame.tree.selection_set(iid)
                frame.tree.focus(iid)
                frame.tree.see(iid)
                frame.tree.event_generate("<<TreeviewSelect>>")
                if open_form:
                    frame.edit_record()

    # Build sidebar navigation items
    tk.Label(
        sidebar,
        text="MENU",
        font=(FONT_FAMILY, 8, "bold"),
        bg=PALETTE["sidebar_bg"],
        fg=PALETTE["sidebar_muted"],
        padx=20,
        pady=4,
    ).pack(anchor="w")

    for index, (key, title, subtitle, color, _tint, icon_text, _cfg) in enumerate(
        sections
    ):
        if index == 1:
            tk.Label(
                sidebar,
                text="MANAGEMENT",
                font=(FONT_FAMILY, 8, "bold"),
                bg=PALETTE["sidebar_bg"],
                fg=PALETTE["sidebar_muted"],
                padx=20,
                pady=4,
            ).pack(anchor="w", pady=(8, 0))

        row_frame = tk.Frame(sidebar, bg=PALETTE["sidebar_bg"], cursor="hand2")
        row_frame.pack(fill="x", padx=10, pady=1)

        indicator = tk.Frame(row_frame, bg=PALETTE["sidebar_bg"], width=3)
        indicator.pack(side="left", fill="y")

        icon = tk.Label(
            row_frame,
            text=icon_text,
            font=(FONT_FAMILY, 7, "bold"),
            bg="#172033",
            fg=color,
            width=3,
            pady=5,
            cursor="hand2",
        )
        icon.pack(side="left", padx=(9, 8), pady=5)

        text_col = tk.Frame(row_frame, bg=PALETTE["sidebar_bg"])
        text_col.pack(side="left", fill="x", expand=True, pady=4)

        title_lbl = tk.Label(
            text_col,
            text=title,
            font=(FONT_FAMILY, 10),
            bg=PALETTE["sidebar_bg"],
            fg=PALETTE["sidebar_text"],
            anchor="w",
            cursor="hand2",
        )
        title_lbl.pack(fill="x")

        sub_lbl = tk.Label(
            text_col,
            text=subtitle,
            font=(FONT_FAMILY, 8),
            bg=PALETTE["sidebar_bg"],
            fg=PALETTE["sidebar_muted"],
            anchor="w",
            cursor="hand2",
        )

        def on_enter(_event, k=key):
            if current_view["key"] != k:
                row, text_col, title_lbl, sub_lbl, _indicator, _icon = nav_buttons[k]
                row.configure(bg=PALETTE["sidebar_hover"])
                text_col.configure(bg=PALETTE["sidebar_hover"])
                title_lbl.configure(bg=PALETTE["sidebar_hover"], fg="#FFFFFF")
                sub_lbl.configure(bg=PALETTE["sidebar_hover"], fg="#94A3B8")

        def on_leave(_event, k=key):
            if current_view["key"] != k:
                row, text_col, title_lbl, sub_lbl, _indicator, _icon = nav_buttons[k]
                row.configure(bg=PALETTE["sidebar_bg"])
                text_col.configure(bg=PALETTE["sidebar_bg"])
                title_lbl.configure(bg=PALETTE["sidebar_bg"], fg=PALETTE["sidebar_text"])
                sub_lbl.configure(bg=PALETTE["sidebar_bg"], fg=PALETTE["sidebar_muted"])

        for widget in (row_frame, icon, text_col, title_lbl, sub_lbl):
            widget.bind("<Enter>", on_enter)
            widget.bind("<Leave>", on_leave)
            widget.bind("<Button-1>", lambda _event, k=key: select_section(k))

        nav_buttons[key] = (
            row_frame,
            text_col,
            title_lbl,
            sub_lbl,
            indicator,
            icon,
        )

    # Sidebar footer
    sb_footer = tk.Frame(sidebar, bg=PALETTE["sidebar_bg"], padx=20, pady=12)
    sb_footer.pack(side="bottom", fill="x")
    tk.Frame(sb_footer, bg=PALETTE["sidebar_sep"], height=1).pack(
        fill="x", pady=(0, 8)
    )

    connection_row = tk.Frame(sb_footer, bg=PALETTE["sidebar_bg"])
    connection_row.pack(fill="x")
    sidebar_dot = tk.Label(
        connection_row,
        text="●",
        font=(FONT_FAMILY, 11),
        bg=PALETTE["sidebar_bg"],
        fg=PALETTE["sidebar_muted"],
    )
    sidebar_dot.pack(side="left")
    sidebar_conn = tk.Label(
        connection_row,
        text="Checking…",
        font=(FONT_FAMILY, 9, "bold"),
        bg=PALETTE["sidebar_bg"],
        fg=PALETTE["sidebar_muted"],
    )
    sidebar_conn.pack(side="left", padx=(6, 0))
    register_connection_badge(sidebar_dot, sidebar_conn, dark=True)

    tk.Label(
        sb_footer,
        text="DATABASE",
        font=(FONT_FAMILY, 7, "bold"),
        bg=PALETTE["sidebar_bg"],
        fg=PALETTE["sidebar_muted"],
        anchor="w",
    ).pack(anchor="w", pady=(8, 2))
    tk.Label(
        sb_footer,
        text=settings["server"],
        font=(FONT_FAMILY, 8),
        bg=PALETTE["sidebar_bg"],
        fg=PALETTE["sidebar_text"],
        anchor="w",
        wraplength=200,
        justify="left",
    ).pack(anchor="w")
    tk.Label(
        sb_footer,
        text=settings["database"],
        font=(FONT_FAMILY, 8),
        bg=PALETTE["sidebar_bg"],
        fg=PALETTE["sidebar_muted"],
        anchor="w",
        wraplength=200,
        justify="left",
    ).pack(anchor="w")
    tk.Label(
        sb_footer,
        text=f"{APP_NAME} v{APP_VERSION}",
        font=(FONT_FAMILY, 8),
        bg=PALETTE["sidebar_bg"],
        fg=PALETTE["sidebar_muted"],
        anchor="w",
    ).pack(anchor="w", pady=(6, 0))

    # Global shortcuts for the active view
    def focus_search(_event=None):
        entry = getattr(current_view["frame"], "search_entry", None)
        if entry is not None:
            entry.focus_set()
            return "break"
        return None

    def refresh_active(_event=None):
        refresh = getattr(current_view["frame"], "refresh", None)
        if refresh is not None:
            refresh()
            return "break"
        return None

    root.bind("<Control-f>", focus_search)
    root.bind("<F5>", refresh_active)

    select_section("dashboard")
    root.select_section = select_section
    root.current_view = current_view
    root.nav_buttons = nav_buttons
    root.sections = sections
    return root


def main():
    root = build_app()
    center_window(root)
    root.mainloop()


if __name__ == "__main__":
    main()
