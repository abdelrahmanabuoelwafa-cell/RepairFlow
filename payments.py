"""Payment management window."""

import queries
from ui_common import PALETTE, open_entity_window


CONFIG = {
    "title": "Payments",
    "accent": PALETTE["success"],
    "icon": "PY",
    "singular": "payment",
    "plural": "payments",
    "table": "PAYMENT",
    "id_column": "PAYMENT_ID",
    "query": queries.PAYMENTS_LIST_QUERY,
    "display_columns": [
        ("CUSTOMER_NAME", "Customer"),
        ("DEVICE_NAME", "Device"),
        ("AMOUNT", "Amount (EGP)"),
        ("PAYMENT_TYPE", "Payment type"),
        ("STATUS", "Status"),
        ("PAYMENT_DATE", "Payment date"),
    ],
    "column_anchors": {
        "CUSTOMER_NAME": "w",
        "DEVICE_NAME": "w",
        "AMOUNT": "e",
        "PAYMENT_TYPE": "center",
        "STATUS": "center",
        "PAYMENT_DATE": "center",
    },
    "column_formats": {
        "AMOUNT": "currency",
        "PAYMENT_DATE": "date",
    },
    "status_column": "STATUS",
    "sum_column": "AMOUNT",
    "status_styles": {
        "Pending": {"bg": "#FFFBEB"},
        "Paid": {"bg": "#ECFDF5"},
        "Failed": {"bg": "#FEF2F2"},
        "Refunded": {"bg": "#F8FAFC", "fg": "#94A3B8"},
    },
    "fields": [
        {
            "name": "REPAIR_ID",
            "label": "Repair",
            "type": "choice",
            "options_query": queries.PAYMENT_REPAIR_OPTIONS_QUERY,
        },
        {"name": "AMOUNT", "label": "Amount (EGP)", "type": "decimal"},
        {
            "name": "PAYMENT_TYPE",
            "label": "Payment type",
            "type": "choice",
            "choices": ["Cash", "Card", "Bank Transfer"],
        },
        {
            "name": "STATUS",
            "label": "Status",
            "type": "choice",
            "choices": ["Pending", "Paid", "Failed", "Refunded"],
        },
        {"name": "PAYMENT_DATE", "label": "Payment date (YYYY-MM-DD)", "type": "date"},
    ],
}


def open_window(parent):
    return open_entity_window(parent, CONFIG)
