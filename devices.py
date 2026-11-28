"""Device management window."""

from ui_common import open_entity_window


CONFIG = {
    "title": "Devices",
    "singular": "device",
    "plural": "devices",
    "table": "DEVICE",
    "id_column": "DEVICE_ID",
    "query": """
        SELECT d.DEVICE_ID, c.NAME AS CUSTOMER_NAME, d.CATEGORY, d.BRAND, d.MODEL_NUM
        FROM DEVICE AS d JOIN CUSTOMER AS c ON c.CUSTOMER_ID = d.CUSTOMER_ID
        ORDER BY c.NAME, d.BRAND, d.MODEL_NUM
    """,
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
            "options_query": """
                SELECT CUSTOMER_ID AS value,
                       CONCAT(NAME, '  ·  ', PHONE) AS label
                FROM CUSTOMER ORDER BY NAME
            """,
        },
        {"name": "CATEGORY", "label": "Category", "max_length": 100},
        {"name": "BRAND", "label": "Brand", "max_length": 100},
        {"name": "MODEL_NUM", "label": "Model number", "max_length": 100},
    ],
    "dependents": [
        {
            "label": "repair(s)",
            "query": "SELECT COUNT(*) AS cnt FROM REPAIRS WHERE DEVICE_ID = ?",
        },
        {
            "label": "payment(s)",
            "query": """
                SELECT COUNT(*) AS cnt
                FROM PAYMENT AS p
                JOIN REPAIRS AS r ON r.REPAIR_ID = p.REPAIR_ID
                WHERE r.DEVICE_ID = ?
            """,
        },
        {
            "label": "repair-module link(s)",
            "query": """
                SELECT COUNT(*) AS cnt
                FROM REPAIR_MODULE AS rm
                JOIN REPAIRS AS r ON r.REPAIR_ID = rm.REPAIR_ID
                WHERE r.DEVICE_ID = ?
            """,
        },
    ],
}


def open_window(parent):
    return open_entity_window(parent, CONFIG)
