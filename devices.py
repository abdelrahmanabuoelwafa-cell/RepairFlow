"""Device management window."""

from ui_common import open_entity_window


CONFIG = {
    "title": "Devices",
    "singular": "device",
    "table": "DEVICE",
    "id_column": "DEVICE_ID",
    "query": """
        SELECT d.DEVICE_ID, c.NAME AS CUSTOMER_NAME, d.CATEGORY, d.BRAND, d.MODEL_NUM
        FROM DEVICE AS d JOIN CUSTOMER AS c ON c.CUSTOMER_ID = d.CUSTOMER_ID
        ORDER BY c.NAME, d.BRAND
    """,
    "display_columns": [
        ("CUSTOMER_NAME", "Customer"),
        ("CATEGORY", "Category"),
        ("BRAND", "Brand"),
        ("MODEL_NUM", "Model number"),
    ],
    "fields": [
        {
            "name": "CUSTOMER_ID",
            "label": "Customer",
            "type": "choice",
            "options_query": """
                SELECT CUSTOMER_ID AS value,
                       CONCAT(NAME, ' (', CUSTOMER_ID, ')') AS label
                FROM CUSTOMER ORDER BY NAME
            """,
        },
        {"name": "CATEGORY", "label": "Category"},
        {"name": "BRAND", "label": "Brand"},
        {"name": "MODEL_NUM", "label": "Model number"},
    ],
}


def open_window(parent):
    return open_entity_window(parent, CONFIG)
