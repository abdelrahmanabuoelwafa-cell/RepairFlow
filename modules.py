"""Module management window."""

import queries
from ui_common import PALETTE, open_entity_window


CONFIG = {
    "title": "Modules",
    "accent": PALETTE["primary"],
    "icon": "MD",
    "singular": "module",
    "plural": "modules",
    "table": "MODULE",
    "id_column": "MODULE_ID",
    "query": queries.MODULES_LIST_QUERY,
    "display_columns": [
        ("MANUFACTURER", "Manufacturer"),
        ("MODULE_NUMBER", "Module number"),
        ("NAME", "Name"),
        ("CATEGORY", "Category"),
        ("QUANTITY", "Quantity"),
    ],
    "column_anchors": {
        "MANUFACTURER": "w",
        "MODULE_NUMBER": "w",
        "NAME": "w",
        "CATEGORY": "w",
        "QUANTITY": "e",
    },
    "column_formats": {"QUANTITY": "int"},
    "fields": [
        {"name": "MANUFACTURER", "label": "Manufacturer", "max_length": 150},
        {"name": "MODULE_NUMBER", "label": "Module number", "max_length": 100},
        {"name": "NAME", "label": "Name", "max_length": 150},
        {"name": "CATEGORY", "label": "Category", "max_length": 100},
        {"name": "QUANTITY", "label": "Quantity", "type": "integer"},
    ],
    "dependents": [
        {"label": "supplier association(s)", "query": queries.MODULE_SUPPLIER_COUNT_QUERY},
        {"label": "repair association(s)", "query": queries.MODULE_REPAIR_COUNT_QUERY},
    ],
}


def open_window(parent):
    return open_entity_window(parent, CONFIG)
