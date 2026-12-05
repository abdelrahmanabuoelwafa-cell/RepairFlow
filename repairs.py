"""Repair management and repair-module relationships."""

import queries
from ui_common import PALETTE, open_entity_window


# A repair is still "active" until it is completed or cancelled.
ACTIVE_STATUSES = ("Received", "In Progress", "Waiting for Parts")

CONFIG = {
    "title": "Repairs",
    "accent": PALETTE["danger"],
    "icon": "RP",
    "singular": "repair",
    "plural": "repairs",
    "table": "REPAIRS",
    "id_column": "REPAIR_ID",
    "query": queries.REPAIRS_LIST_QUERY,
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
    "status_groups": {"Active": ACTIVE_STATUSES},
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
            "options_query": queries.REPAIR_DEVICE_OPTIONS_QUERY,
        },
        {
            "name": "REPAIR_SHOP_ID",
            "label": "Repair shop",
            "type": "choice",
            "options_query": queries.REPAIR_SHOP_OPTIONS_QUERY,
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
        {"label": "payment(s)", "query": queries.REPAIR_PAYMENT_COUNT_QUERY},
        {"label": "module association(s)", "query": queries.REPAIR_MODULE_COUNT_QUERY},
    ],
}


def open_window(parent):
    return open_entity_window(parent, CONFIG)
