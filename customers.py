"""Customer management window."""

from ui_common import open_entity_window


CONFIG = {
    "title": "Customers",
    "singular": "customer",
    "table": "CUSTOMER",
    "id_column": "CUSTOMER_ID",
    "query": "SELECT CUSTOMER_ID, NAME, PHONE, ADDRESS FROM CUSTOMER ORDER BY NAME",
    "display_columns": [
        ("NAME", "Name"),
        ("PHONE", "Phone"),
        ("ADDRESS", "Address"),
    ],
    "fields": [
        {"name": "NAME", "label": "Name"},
        {"name": "PHONE", "label": "Phone"},
        {"name": "ADDRESS", "label": "Address"},
    ],
}


def open_window(parent):
    return open_entity_window(parent, CONFIG)
