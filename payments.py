"""Payment management window."""

from ui_common import open_entity_window


CONFIG = {
    "title": "Payments",
    "singular": "payment",
    "table": "PAYMENT",
    "id_column": "PAYMENT_ID",
    "query": """
        SELECT p.PAYMENT_ID, CONCAT(d.BRAND, ' ', d.MODEL_NUM, ' / ', r.REPAIR_ID)
                   AS REPAIR_LABEL,
               p.AMOUNT, p.PAYMENT_TYPE, p.STATUS, p.PAYMENT_DATE
        FROM PAYMENT AS p
        JOIN REPAIRS AS r ON r.REPAIR_ID = p.REPAIR_ID
        JOIN DEVICE AS d ON d.DEVICE_ID = r.DEVICE_ID
        ORDER BY p.PAYMENT_DATE DESC
    """,
    "display_columns": [
        ("REPAIR_LABEL", "Repair / device"),
        ("AMOUNT", "Amount"),
        ("PAYMENT_TYPE", "Payment type"),
        ("STATUS", "Status"),
        ("PAYMENT_DATE", "Payment date"),
    ],
    "fields": [
        {
            "name": "REPAIR_ID",
            "label": "Repair",
            "type": "choice",
            "options_query": """
                SELECT r.REPAIR_ID AS value,
                       CONCAT(d.BRAND, ' ', d.MODEL_NUM, ' - ', r.DATE_IN,
                              ' (', r.REPAIR_ID, ')') AS label
                FROM REPAIRS AS r
                JOIN DEVICE AS d ON d.DEVICE_ID = r.DEVICE_ID
                ORDER BY r.DATE_IN DESC
            """,
        },
        {"name": "AMOUNT", "label": "Amount", "type": "decimal"},
        {
            "name": "PAYMENT_TYPE",
            "label": "Payment type",
            "type": "choice",
            "options_query": """
                SELECT payment_type AS value, payment_type AS label
                FROM (VALUES ('Cash'), ('Card'), ('Bank Transfer')) AS types(payment_type)
            """,
        },
        {
            "name": "STATUS",
            "label": "Status",
            "type": "choice",
            "options_query": """
                SELECT status AS value, status AS label
                FROM (VALUES ('Pending'), ('Paid'), ('Failed'), ('Refunded'))
                     AS statuses(status)
            """,
        },
        {"name": "PAYMENT_DATE", "label": "Payment date (YYYY-MM-DD)", "type": "date"},
    ],
}


def open_window(parent):
    return open_entity_window(parent, CONFIG)
