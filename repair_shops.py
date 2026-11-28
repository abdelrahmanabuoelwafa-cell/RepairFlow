"""Repair shop management window."""

from ui_common import open_entity_window


CONFIG = {
    "title": "Repair Shops",
    "singular": "repair shop",
    "plural": "repair shops",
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
        {
            "label": "repair(s)",
            "query": "SELECT COUNT(*) AS cnt FROM REPAIRS WHERE REPAIR_SHOP_ID = ?",
        },
        {
            "label": "payment(s)",
            "query": """
                SELECT COUNT(*) AS cnt
                FROM PAYMENT AS p
                JOIN REPAIRS AS r ON r.REPAIR_ID = p.REPAIR_ID
                WHERE r.REPAIR_SHOP_ID = ?
            """,
        },
        {
            "label": "repair-module link(s)",
            "query": """
                SELECT COUNT(*) AS cnt
                FROM REPAIR_MODULE AS rm
                JOIN REPAIRS AS r ON r.REPAIR_ID = rm.REPAIR_ID
                WHERE r.REPAIR_SHOP_ID = ?
            """,
        },
    ],
}


def open_window(parent):
    return open_entity_window(parent, CONFIG)
