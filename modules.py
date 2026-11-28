"""Module management window."""

from ui_common import open_entity_window


CONFIG = {
    "title": "Modules",
    "singular": "module",
    "plural": "modules",
    "table": "MODULE",
    "id_column": "MODULE_ID",
    "query": """
        SELECT MODULE_ID, MANUFACTURER, MODULE_NUMBER, NAME, CATEGORY, QUANTITY
        FROM MODULE ORDER BY NAME, MODULE_NUMBER
    """,
    "display_columns": [
        ("MANUFACTURER", "Manufacturer"),
        ("MODULE_NUMBER", "Module number"),
        ("NAME", "Name"),
        ("CATEGORY", "Category"),
        ("QUANTITY", "Quantity"),
    ],
    "column_anchors": {
        "MANUFACTURER": "w",
        "MODULE_NUMBER": "w",
        "NAME": "w",
        "CATEGORY": "w",
        "QUANTITY": "e",
    },
    "column_formats": {"QUANTITY": "int"},
    "fields": [
        {"name": "MANUFACTURER", "label": "Manufacturer", "max_length": 150},
        {"name": "MODULE_NUMBER", "label": "Module number", "max_length": 100},
        {"name": "NAME", "label": "Name", "max_length": 150},
        {"name": "CATEGORY", "label": "Category", "max_length": 100},
        {"name": "QUANTITY", "label": "Quantity", "type": "integer"},
    ],
    "dependents": [
        {
            "label": "supplier association(s)",
            "query": "SELECT COUNT(*) AS cnt FROM SUPPLIER_MODULE WHERE MODULE_ID = ?",
        },
        {
            "label": "repair association(s)",
            "query": "SELECT COUNT(*) AS cnt FROM REPAIR_MODULE WHERE MODULE_ID = ?",
        },
    ],
}


def open_window(parent):
    return open_entity_window(parent, CONFIG)
