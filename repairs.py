"""Repair management and repair-module relationships."""

from ui_common import open_entity_window


CONFIG = {
    "title": "Repairs",
    "singular": "repair",
    "table": "REPAIRS",
    "id_column": "REPAIR_ID",
    "query": """
        SELECT r.REPAIR_ID, CONCAT(d.BRAND, ' ', d.MODEL_NUM, ' (', d.DEVICE_ID, ')')
                   AS DEVICE_NAME,
               s.NAME AS SHOP_NAME, r.DATE_IN, r.DATE_OUT, r.STATUS, r.REPAIR_COST
        FROM REPAIRS AS r
        JOIN DEVICE AS d ON d.DEVICE_ID = r.DEVICE_ID
        JOIN REPAIR_SHOP AS s ON s.REPAIR_SHOP_ID = r.REPAIR_SHOP_ID
        ORDER BY r.DATE_IN DESC
    """,
    "display_columns": [
        ("DEVICE_NAME", "Device"),
        ("SHOP_NAME", "Repair shop"),
        ("DATE_IN", "Date in"),
        ("DATE_OUT", "Date out"),
        ("STATUS", "Status"),
        ("REPAIR_COST", "Repair cost"),
    ],
    "fields": [
        {
            "name": "DEVICE_ID",
            "label": "Device",
            "type": "choice",
            "options_query": """
                SELECT DEVICE_ID AS value,
                       CONCAT(BRAND, ' ', MODEL_NUM, ' (', DEVICE_ID, ')') AS label
                FROM DEVICE ORDER BY BRAND, MODEL_NUM
            """,
        },
        {
            "name": "REPAIR_SHOP_ID",
            "label": "Repair shop",
            "type": "choice",
            "options_query": """
                SELECT REPAIR_SHOP_ID AS value,
                       CONCAT(NAME, ' (', REPAIR_SHOP_ID, ')') AS label
                FROM REPAIR_SHOP ORDER BY NAME
            """,
        },
        {"name": "DATE_IN", "label": "Date in (YYYY-MM-DD)", "type": "date"},
        {
            "name": "DATE_OUT",
            "label": "Date out (YYYY-MM-DD, optional)",
            "type": "date",
            "required": False,
        },
        {
            "name": "STATUS",
            "label": "Status",
            "type": "choice",
            "choices": ["Received", "In Progress", "Waiting for Parts", "Completed", "Cancelled"],
            "options_query": """
                SELECT status AS value, status AS label
                FROM (VALUES ('Received'), ('In Progress'), ('Waiting for Parts'),
                             ('Completed'), ('Cancelled')) AS statuses(status)
            """,
        },
        {"name": "REPAIR_COST", "label": "Repair cost", "type": "decimal"},
    ],
    "relationship": {
        "title": "Manage Repair Modules",
        "junction": "REPAIR_MODULE",
        "entity_column": "REPAIR_ID",
    },
}


def open_window(parent):
    return open_entity_window(parent, CONFIG)
