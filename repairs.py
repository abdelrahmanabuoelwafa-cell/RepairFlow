"""Repair management and repair-module relationships."""

from ui_common import open_entity_window


CONFIG = {
    "title": "Repairs",
    "singular": "repair",
    "plural": "repairs",
    "table": "REPAIRS",
    "id_column": "REPAIR_ID",
    "query": """
        SELECT r.REPAIR_ID,
               c.NAME AS CUSTOMER_NAME,
               CONCAT(d.BRAND, ' ', d.MODEL_NUM) AS DEVICE_NAME,
               s.NAME AS SHOP_NAME,
               r.DATE_IN, r.DATE_OUT, r.STATUS, r.REPAIR_COST,
               CASE
                   WHEN r.REPAIR_COST - COALESCE(p.PAID_TOTAL, 0) < 0 THEN 0
                   ELSE r.REPAIR_COST - COALESCE(p.PAID_TOTAL, 0)
               END AS REMAINING
        FROM REPAIRS AS r
        JOIN DEVICE AS d ON d.DEVICE_ID = r.DEVICE_ID
        JOIN CUSTOMER AS c ON c.CUSTOMER_ID = d.CUSTOMER_ID
        JOIN REPAIR_SHOP AS s ON s.REPAIR_SHOP_ID = r.REPAIR_SHOP_ID
        LEFT JOIN (
            SELECT REPAIR_ID, SUM(AMOUNT) AS PAID_TOTAL
            FROM PAYMENT
            WHERE STATUS = 'Paid'
            GROUP BY REPAIR_ID
        ) AS p ON p.REPAIR_ID = r.REPAIR_ID
        ORDER BY r.DATE_IN DESC, c.NAME
    """,
    "display_columns": [
        ("CUSTOMER_NAME", "Customer"),
        ("DEVICE_NAME", "Device"),
        ("SHOP_NAME", "Repair shop"),
        ("DATE_IN", "Date in"),
        ("DATE_OUT", "Date out"),
        ("STATUS", "Status"),
        ("REPAIR_COST", "Cost (EGP)"),
        ("REMAINING", "Remaining (EGP)"),
    ],
    "column_anchors": {
        "CUSTOMER_NAME": "w",
        "DEVICE_NAME": "w",
        "SHOP_NAME": "w",
        "DATE_IN": "center",
        "DATE_OUT": "center",
        "STATUS": "center",
        "REPAIR_COST": "e",
        "REMAINING": "e",
    },
    "column_formats": {
        "DATE_IN": "date",
        "DATE_OUT": "date",
        "REPAIR_COST": "currency",
        "REMAINING": "currency",
    },
    "status_column": "STATUS",
    "status_styles": {
        "Received": {"bg": "#F1F5F9"},
        "In Progress": {"bg": "#EFF6FF"},
        "Waiting for Parts": {"bg": "#FFFBEB"},
        "Completed": {"bg": "#ECFDF5"},
        "Cancelled": {"bg": "#F8FAFC", "fg": "#94A3B8"},
    },
    "fields": [
        {
            "name": "DEVICE_ID",
            "label": "Device",
            "type": "choice",
            "options_query": """
                SELECT d.DEVICE_ID AS value,
                       CONCAT(c.NAME, '  ·  ', d.BRAND, ' ', d.MODEL_NUM,
                              '  (', LEFT(d.DEVICE_ID, 8), ')') AS label
                FROM DEVICE AS d
                JOIN CUSTOMER AS c ON c.CUSTOMER_ID = d.CUSTOMER_ID
                ORDER BY c.NAME, d.BRAND, d.MODEL_NUM
            """,
        },
        {
            "name": "REPAIR_SHOP_ID",
            "label": "Repair shop",
            "type": "choice",
            "options_query": """
                SELECT REPAIR_SHOP_ID AS value,
                       CONCAT(NAME, '  ·  ', LOCATION,
                              '  (', LEFT(REPAIR_SHOP_ID, 8), ')') AS label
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
            "choices": [
                "Received",
                "In Progress",
                "Waiting for Parts",
                "Completed",
                "Cancelled",
            ],
        },
        {"name": "REPAIR_COST", "label": "Repair cost (EGP)", "type": "decimal"},
    ],
    "relationship": {
        "title": "Manage Repair Modules",
        "junction": "REPAIR_MODULE",
        "entity_column": "REPAIR_ID",
    },
    "dependents": [
        {
            "label": "payment(s)",
            "query": "SELECT COUNT(*) AS cnt FROM PAYMENT WHERE REPAIR_ID = ?",
        },
        {
            "label": "module association(s)",
            "query": "SELECT COUNT(*) AS cnt FROM REPAIR_MODULE WHERE REPAIR_ID = ?",
        },
    ],
}


def open_window(parent):
    return open_entity_window(parent, CONFIG)
