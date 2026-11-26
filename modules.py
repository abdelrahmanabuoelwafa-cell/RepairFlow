"""Module management window."""

from ui_common import open_entity_window


CONFIG = {
    "title": "Modules",
    "singular": "module",
    "table": "MODULE",
    "id_column": "MODULE_ID",
    "query": """
        SELECT MODULE_ID, MANUFACTURER, MODULE_NUMBER, NAME, CATEGORY, QUANTITY
        FROM MODULE ORDER BY NAME
    """,
    "display_columns": [
        ("MANUFACTURER", "Manufacturer"),
        ("MODULE_NUMBER", "Module number"),
        ("NAME", "Name"),
        ("CATEGORY", "Category"),
        ("QUANTITY", "Quantity"),
    ],
    "fields": [
        {"name": "MANUFACTURER", "label": "Manufacturer"},
        {"name": "MODULE_NUMBER", "label": "Module number"},
        {"name": "NAME", "label": "Name"},
        {"name": "CATEGORY", "label": "Category"},
        {"name": "QUANTITY", "label": "Quantity", "type": "integer"},
    ],
}


def open_window(parent):
    return open_entity_window(parent, CONFIG)
