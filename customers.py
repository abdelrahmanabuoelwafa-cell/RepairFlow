"""Customer management window."""

import queries
from ui_common import PALETTE, open_entity_window


CONFIG = {
    "title": "Customers",
    "accent": PALETTE["primary"],
    "icon": "CU",
    "singular": "customer",
    "plural": "customers",
    "table": "CUSTOMER",
    "id_column": "CUSTOMER_ID",
    "query": queries.CUSTOMERS_LIST_QUERY,
    "display_columns": [
        ("NAME", "Name"),
        ("PHONE", "Phone"),
        ("ADDRESS", "Address"),
    ],
    "column_anchors": {"NAME": "w", "PHONE": "center", "ADDRESS": "w"},
    "fields": [
        {"name": "NAME", "label": "Name", "max_length": 150},
        {"name": "PHONE", "label": "Phone", "max_length": 30},
        {"name": "ADDRESS", "label": "Address", "max_length": 300},
    ],
    "dependents": [
        {"label": "device(s)", "query": queries.CUSTOMER_DEVICE_COUNT_QUERY},
        {"label": "repair(s)", "query": queries.CUSTOMER_REPAIR_COUNT_QUERY},
        {"label": "payment(s)", "query": queries.CUSTOMER_PAYMENT_COUNT_QUERY},
        {"label": "repair-module link(s)", "query": queries.CUSTOMER_REPAIR_MODULE_COUNT_QUERY},
    ],
}


def open_window(parent):
    return open_entity_window(parent, CONFIG)
