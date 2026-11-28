"""Customer management window."""

from ui_common import open_entity_window


CONFIG = {
    "title": "Customers",
    "singular": "customer",
    "plural": "customers",
    "table": "CUSTOMER",
    "id_column": "CUSTOMER_ID",
    "query": "SELECT CUSTOMER_ID, NAME, PHONE, ADDRESS FROM CUSTOMER ORDER BY NAME",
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
        {
            "label": "device(s)",
            "query": "SELECT COUNT(*) AS cnt FROM DEVICE WHERE CUSTOMER_ID = ?",
        },
        {
            "label": "repair(s)",
            "query": """
                SELECT COUNT(*) AS cnt
                FROM REPAIRS AS r
                JOIN DEVICE AS d ON d.DEVICE_ID = r.DEVICE_ID
                WHERE d.CUSTOMER_ID = ?
            """,
        },
        {
            "label": "payment(s)",
            "query": """
                SELECT COUNT(*) AS cnt
                FROM PAYMENT AS p
                JOIN REPAIRS AS r ON r.REPAIR_ID = p.REPAIR_ID
                JOIN DEVICE AS d ON d.DEVICE_ID = r.DEVICE_ID
                WHERE d.CUSTOMER_ID = ?
            """,
        },
        {
            "label": "repair-module link(s)",
            "query": """
                SELECT COUNT(*) AS cnt
                FROM REPAIR_MODULE AS rm
                JOIN REPAIRS AS r ON r.REPAIR_ID = rm.REPAIR_ID
                JOIN DEVICE AS d ON d.DEVICE_ID = r.DEVICE_ID
                WHERE d.CUSTOMER_ID = ?
            """,
        },
    ],
}


def open_window(parent):
    return open_entity_window(parent, CONFIG)
