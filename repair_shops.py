"""Repair shop management window."""

from ui_common import open_entity_window


CONFIG = {
    "title": "Repair Shops",
    "singular": "repair shop",
    "table": "REPAIR_SHOP",
    "id_column": "REPAIR_SHOP_ID",
    "query": """
        SELECT REPAIR_SHOP_ID, NAME, STAFF_COUNT, EMAIL, LOCATION
        FROM REPAIR_SHOP ORDER BY NAME
    """,
    "display_columns": [
        ("NAME", "Name"),
        ("STAFF_COUNT", "Staff count"),
        ("EMAIL", "Email"),
        ("LOCATION", "Location"),
    ],
    "fields": [
        {"name": "NAME", "label": "Name"},
        {"name": "STAFF_COUNT", "label": "Staff count", "type": "integer"},
        {"name": "EMAIL", "label": "Email", "type": "email"},
        {"name": "LOCATION", "label": "Location"},
    ],
}


def open_window(parent):
    return open_entity_window(parent, CONFIG)
