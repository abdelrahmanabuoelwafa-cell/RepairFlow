"""Payment management window."""

from ui_common import open_entity_window


CONFIG = {
    "title": "Payments",
    "singular": "payment",
    "plural": "payments",
    "table": "PAYMENT",
    "id_column": "PAYMENT_ID",
    "query": """
        SELECT p.PAYMENT_ID,
               c.NAME AS CUSTOMER_NAME,
               CONCAT(d.BRAND, ' ', d.MODEL_NUM) AS DEVICE_NAME,
               p.AMOUNT, p.PAYMENT_TYPE, p.STATUS, p.PAYMENT_DATE
        FROM PAYMENT AS p
        JOIN REPAIRS AS r ON r.REPAIR_ID = p.REPAIR_ID
        JOIN DEVICE AS d ON d.DEVICE_ID = r.DEVICE_ID
        JOIN CUSTOMER AS c ON c.CUSTOMER_ID = d.CUSTOMER_ID
        ORDER BY p.PAYMENT_DATE DESC, c.NAME
    """,
    "display_columns": [
        ("CUSTOMER_NAME", "Customer"),
        ("DEVICE_NAME", "Device"),
        ("AMOUNT", "Amount (EGP)"),
        ("PAYMENT_TYPE", "Payment type"),
        ("STATUS", "Status"),
        ("PAYMENT_DATE", "Payment date"),
    ],
    "column_anchors": {
        "CUSTOMER_NAME": "w",
        "DEVICE_NAME": "w",
        "AMOUNT": "e",
        "PAYMENT_TYPE": "center",
        "STATUS": "center",
        "PAYMENT_DATE": "center",
    },
    "column_formats": {
        "AMOUNT": "currency",
        "PAYMENT_DATE": "date",
    },
    "status_column": "STATUS",
    "status_styles": {
        "Pending": {"bg": "#FFFBEB"},
        "Paid": {"bg": "#ECFDF5"},
        "Failed": {"bg": "#FEF2F2"},
        "Refunded": {"bg": "#F8FAFC", "fg": "#94A3B8"},
    },
    "fields": [
        {
            "name": "REPAIR_ID",
            "label": "Repair",
            "type": "choice",
            "options_query": """
                SELECT r.REPAIR_ID AS value,
                       CONCAT(c.NAME, '  ·  ', d.BRAND, ' ', d.MODEL_NUM,
                              '  ·  ', CONVERT(varchar(10), r.DATE_IN, 23),
                              '  (', LEFT(r.REPAIR_ID, 8), ')') AS label
                FROM REPAIRS AS r
                JOIN DEVICE AS d ON d.DEVICE_ID = r.DEVICE_ID
                JOIN CUSTOMER AS c ON c.CUSTOMER_ID = d.CUSTOMER_ID
                ORDER BY r.DATE_IN DESC, c.NAME
            """,
        },
        {"name": "AMOUNT", "label": "Amount (EGP)", "type": "decimal"},
        {
            "name": "PAYMENT_TYPE",
            "label": "Payment type",
            "type": "choice",
            "choices": ["Cash", "Card", "Bank Transfer"],
        },
        {
            "name": "STATUS",
            "label": "Status",
            "type": "choice",
            "choices": ["Pending", "Paid", "Failed", "Refunded"],
        },
        {"name": "PAYMENT_DATE", "label": "Payment date (YYYY-MM-DD)", "type": "date"},
    ],
}


def open_window(parent):
    return open_entity_window(parent, CONFIG)
