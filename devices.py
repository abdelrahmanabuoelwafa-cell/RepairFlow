"""Device management window."""

import queries
from ui_common import PALETTE, open_entity_window


CONFIG = {
    "title": "Devices",
    "accent": PALETTE["purple"],
    "icon": "DV",
    "singular": "device",
    "plural": "devices",
    "table": "DEVICE",
    "id_column": "DEVICE_ID",
    "query": queries.DEVICES_LIST_QUERY,
    "display_columns": [
        ("CUSTOMER_NAME", "Customer"),
        ("CATEGORY", "Category"),
        ("BRAND", "Brand"),
        ("MODEL_NUM", "Model number"),
    ],
    "column_anchors": {
        "CUSTOMER_NAME": "w",
        "CATEGORY": "w",
        "BRAND": "w",
        "MODEL_NUM": "w",
    },
    "fields": [
        {
            "name": "CUSTOMER_ID",
            "label": "Customer",
            "type": "choice",
            "options_query": queries.DEVICE_CUSTOMER_OPTIONS_QUERY,
        },
        {"name": "CATEGORY", "label": "Category", "max_length": 100},
        {"name": "BRAND", "label": "Brand", "max_length": 100},
        {"name": "MODEL_NUM", "label": "Model number", "max_length": 100},
    ],
    "dependents": [
        {"label": "repair(s)", "query": queries.DEVICE_REPAIR_COUNT_QUERY},
        {"label": "payment(s)", "query": queries.DEVICE_PAYMENT_COUNT_QUERY},
        {"label": "repair-module link(s)", "query": queries.DEVICE_REPAIR_MODULE_COUNT_QUERY},
    ],
}


def open_window(parent):
    return open_entity_window(parent, CONFIG)
