"""Repair shop management window."""

import queries
from ui_common import PALETTE, open_entity_window


CONFIG = {
    "title": "Repair Shops",
    "accent": PALETTE["success"],
    "icon": "RS",
    "singular": "repair shop",
    "plural": "repair shops",
    "table": "REPAIR_SHOP",
    "id_column": "REPAIR_SHOP_ID",
    "query": queries.REPAIR_SHOPS_LIST_QUERY,
    "display_columns": [
        ("NAME", "Name"),
        ("STAFF_COUNT", "Staff count"),
        ("EMAIL", "Email"),
        ("LOCATION", "Location"),
    ],
    "column_anchors": {
        "NAME": "w",
        "STAFF_COUNT": "center",
        "EMAIL": "w",
        "LOCATION": "w",
    },
    "fields": [
        {"name": "NAME", "label": "Name", "max_length": 150},
        {"name": "STAFF_COUNT", "label": "Staff count", "type": "integer"},
        {"name": "EMAIL", "label": "Email", "type": "email", "max_length": 254},
        {"name": "LOCATION", "label": "Location", "max_length": 300},
    ],
    "dependents": [
        {"label": "repair(s)", "query": queries.REPAIR_SHOP_REPAIR_COUNT_QUERY},
        {"label": "payment(s)", "query": queries.REPAIR_SHOP_PAYMENT_COUNT_QUERY},
        {"label": "repair-module link(s)", "query": queries.REPAIR_SHOP_REPAIR_MODULE_COUNT_QUERY},
    ],
}


def open_window(parent):
    return open_entity_window(parent, CONFIG)
