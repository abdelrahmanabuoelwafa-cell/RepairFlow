"""Module supplier management and supplier-module relationships."""

from ui_common import open_entity_window


CONFIG = {
    "title": "Module Suppliers",
    "singular": "supplier",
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
    "fields": [
        {"name": "NAME", "label": "Name"},
        {"name": "EMAIL", "label": "Email", "type": "email"},
        {"name": "PHONE", "label": "Phone"},
        {"name": "LOCATION", "label": "Location"},
    ],
    "relationship": {
        "title": "Manage Supplier Modules",
        "junction": "SUPPLIER_MODULE",
        "entity_column": "SUPPLIER_ID",
    },
}


def open_window(parent):
    return open_entity_window(parent, CONFIG)
