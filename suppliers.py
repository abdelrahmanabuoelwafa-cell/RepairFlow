"""Module supplier management and supplier-module relationships."""

from ui_common import open_entity_window


CONFIG = {
    "title": "Module Suppliers",
    "singular": "supplier",
    "plural": "module suppliers",
    "table": "MODULE_SUPPLIERS",
    "id_column": "SUPPLIER_ID",
    "query": """
        SELECT SUPPLIER_ID, NAME, EMAIL, PHONE, LOCATION
        FROM MODULE_SUPPLIERS ORDER BY NAME
    """,
    "display_columns": [
        ("NAME", "Name"),
        ("EMAIL", "Email"),
        ("PHONE", "Phone"),
        ("LOCATION", "Location"),
    ],
    "column_anchors": {
        "NAME": "w",
        "EMAIL": "w",
        "PHONE": "center",
        "LOCATION": "w",
    },
    "fields": [
        {"name": "NAME", "label": "Name", "max_length": 150},
        {"name": "EMAIL", "label": "Email", "type": "email", "max_length": 254},
        {"name": "PHONE", "label": "Phone", "max_length": 30},
        {"name": "LOCATION", "label": "Location", "max_length": 300},
    ],
    "relationship": {
        "title": "Manage Supplier Modules",
        "junction": "SUPPLIER_MODULE",
        "entity_column": "SUPPLIER_ID",
    },
    "dependents": [
        {
            "label": "module association(s)",
            "query": """
                SELECT COUNT(*) AS cnt
                FROM SUPPLIER_MODULE
                WHERE SUPPLIER_ID = ?
            """,
        },
    ],
}


def open_window(parent):
    return open_entity_window(parent, CONFIG)
