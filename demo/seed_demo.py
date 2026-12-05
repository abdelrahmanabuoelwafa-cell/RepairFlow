"""Populate the demo database with a realistic repair-center dataset.

Run from the project root with ``python demo/seed_demo.py``. Existing rows are
preserved; the one sample customer/shop/supplier/module is normalized, and demo
rows (ids that start with ``demo-``) are replaced safely on every run.

By default the seed keeps a compact five-customer demo and all of their related
devices, repairs, payments, and module links. Set ``KEEP_CUSTOMER_IDS = None``
to seed the full twelve-customer dataset instead.
"""

from datetime import date
from decimal import Decimal
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import database

EXISTING_CUSTOMER = "7f76004a-93e2-4eae-b04f-5c22a794b17f"
EXISTING_DEVICE = "027ee7fd-0dff-4598-8467-20c7fce4ed6c"
EXISTING_SHOP = "37814e1e-c17d-4e5e-9990-0de425043adf"
EXISTING_SUPPLIER = "27950c92-af96-4dd9-b307-16a8bb4e38c3"
EXISTING_MODULE = "b4dbb5b9-e179-4090-9391-b7e57ad67158"

# Compact demo: keep only these five customers and all of their related rows.
# Set to None to seed the full twelve-customer dataset.
KEEP_CUSTOMER_IDS = {
    "demo-cust-01",  # Mona El-Sayed
    "demo-cust-02",  # Youssef Ibrahim
    "demo-cust-04",  # Omar Khaled
    "demo-cust-06",  # Karim Mostafa
    "demo-cust-07",  # Salma Adel
}

CUSTOMERS = [
    ("demo-cust-00", "Ahmed Hassan", "01009876543", "Nasr City, Cairo"),
    ("demo-cust-01", "Mona El-Sayed", "01102345678", "Mohandessin, Giza"),
    ("demo-cust-02", "Youssef Ibrahim", "01203456789", "Sidi Gaber, Alexandria"),
    ("demo-cust-03", "Sara Mahmoud", "01504567890", "New Cairo, Cairo"),
    ("demo-cust-04", "Omar Khaled", "01005678901", "Dokki, Giza"),
    ("demo-cust-05", "Nour Abdelrahman", "01106789012", "Heliopolis, Cairo"),
    ("demo-cust-06", "Karim Mostafa", "01207890123", "Smouha, Alexandria"),
    ("demo-cust-07", "Salma Adel", "01508901234", "Maadi, Cairo"),
    ("demo-cust-08", "Mostafa Gamal", "01009012345", "6th of October, Giza"),
    ("demo-cust-09", "Dina Samir", "01100123456", "Zamalek, Cairo"),
    ("demo-cust-10", "Hany Fathy", "01201234567", "Gleem, Alexandria"),
    ("demo-cust-11", "Reem Ashraf", "01502345678", "Nasr City, Cairo"),
]

SHOPS = [
    ("demo-shop-01", "Cairo Central Lab", 8, "cairo.central@repairflow.local", "Nasr City, Cairo"),
    ("demo-shop-02", "Giza Tech Hub", 5, "giza.hub@repairflow.local", "Mohandessin, Giza"),
    ("demo-shop-03", "Alex Mobile Clinic", 4, "alex.clinic@repairflow.local", "Sidi Gaber, Alexandria"),
]

SUPPLIERS = [
    ("demo-sup-01", "orders@deltamobile.local", "01122223333", "Delta Mobile Supplies", "Dokki, Giza"),
    ("demo-sup-02", "info@alexcomponents.local", "01233334444", "Alexandria Components", "Smouha, Alexandria"),
    ("demo-sup-03", "support@cairoscreen.local", "01544445555", "Cairo Screen House", "Maadi, Cairo"),
    ("demo-sup-04", "hello@techlink.local", "01055556666", "TechLink Distribution", "6th of October, Giza"),
]

MODULES = [
    ("demo-mod-01", "Apple", "SC-IP12P", "iPhone 12 Pro OLED Screen", "Screens", 10),
    ("demo-mod-02", "Samsung", "BT-S22", "Galaxy S22 Battery", "Batteries", 14),
    ("demo-mod-03", "Generic", "CP-USBC-01", "USB-C Charging Port", "Charging Ports", 35),
    ("demo-mod-04", "Xiaomi", "SC-RN13", "Redmi Note 13 Screen", "Screens", 7),
    ("demo-mod-05", "Apple", "KB-MBA-M2", "MacBook Air M2 Keyboard", "Keyboards", 3),
    ("demo-mod-06", "Samsung", "SSD-512-NVME", "Dell XPS 13 SSD 512GB", "Storage", 9),
    ("demo-mod-07", "Huawei", "CAM-P60", "Huawei P60 Camera Module", "Cameras", 5),
    ("demo-mod-08", "Apple", "SC-IP13", "iPhone 13 OLED Screen", "Screens", 12),
]

DEVICES = [
    ("demo-dev-00", "demo-cust-00", "Smartphone", "Apple", "iPhone 12 Pro"),
    ("demo-dev-01", "demo-cust-00", "Smartphone", "Samsung", "Galaxy S22"),
    ("demo-dev-02", "demo-cust-01", "Smartphone", "Apple", "iPhone 14"),
    ("demo-dev-03", "demo-cust-01", "Laptop", "Apple", "MacBook Air M2"),
    ("demo-dev-04", "demo-cust-02", "Smartphone", "Samsung", "Galaxy A54"),
    ("demo-dev-05", "demo-cust-02", "Smartphone", "Xiaomi", "Redmi Note 13"),
    ("demo-dev-06", "demo-cust-03", "Smartphone", "Apple", "iPhone 13"),
    ("demo-dev-07", "demo-cust-04", "Laptop", "Dell", "XPS 13"),
    ("demo-dev-08", "demo-cust-04", "Tablet", "Apple", "iPad Air"),
    ("demo-dev-09", "demo-cust-05", "Smartphone", "Oppo", "Reno 10"),
    ("demo-dev-10", "demo-cust-06", "Smartphone", "Huawei", "P60"),
    ("demo-dev-11", "demo-cust-06", "Laptop", "Lenovo", "ThinkPad X1"),
    ("demo-dev-12", "demo-cust-07", "Smartphone", "Samsung", "Galaxy S23"),
    ("demo-dev-13", "demo-cust-08", "Smartphone", "Apple", "iPhone 11"),
    ("demo-dev-14", "demo-cust-09", "Smartphone", "Xiaomi", "Xiaomi 13"),
    ("demo-dev-15", "demo-cust-10", "Smartphone", "Realme", "11 Pro"),
    ("demo-dev-16", "demo-cust-11", "Smartphone", "Apple", "iPhone 15 Pro"),
]

REPAIRS = [
    ("demo-rep-00", "demo-dev-00", "demo-shop-01", date(2026, 11, 28), None, "In Progress", Decimal("1800.00")),
    ("demo-rep-01", "demo-dev-02", "demo-shop-02", date(2026, 11, 27), None, "Waiting for Parts", Decimal("2200.00")),
    ("demo-rep-02", "demo-dev-04", "demo-shop-03", date(2026, 11, 26), date(2026, 11, 30), "Completed", Decimal("950.00")),
    ("demo-rep-03", "demo-dev-06", "demo-shop-01", date(2026, 11, 25), None, "In Progress", Decimal("1500.00")),
    ("demo-rep-04", "demo-dev-07", "demo-shop-02", date(2026, 11, 24), date(2026, 11, 29), "Completed", Decimal("2800.00")),
    ("demo-rep-05", "demo-dev-09", "demo-shop-01", date(2026, 11, 23), None, "Received", Decimal("700.00")),
    ("demo-rep-06", "demo-dev-10", "demo-shop-03", date(2026, 11, 22), date(2026, 11, 28), "Completed", Decimal("1200.00")),
    ("demo-rep-07", "demo-dev-12", "demo-shop-01", date(2026, 11, 21), None, "Waiting for Parts", Decimal("3500.00")),
    ("demo-rep-08", "demo-dev-13", "demo-shop-02", date(2026, 11, 20), date(2026, 11, 25), "Completed", Decimal("600.00")),
    ("demo-rep-09", "demo-dev-14", "demo-shop-01", date(2026, 11, 19), date(2026, 11, 24), "Completed", Decimal("1100.00")),
    ("demo-rep-10", "demo-dev-15", "demo-shop-03", date(2026, 11, 18), None, "In Progress", Decimal("450.00")),
    ("demo-rep-11", "demo-dev-16", "demo-shop-01", date(2026, 11, 17), date(2026, 11, 23), "Completed", Decimal("4200.00")),
    ("demo-rep-12", "demo-dev-03", "demo-shop-02", date(2026, 11, 12), date(2026, 11, 20), "Completed", Decimal("4500.00")),
    ("demo-rep-13", "demo-dev-05", "demo-shop-03", date(2026, 11, 10), date(2026, 11, 16), "Completed", Decimal("800.00")),
    ("demo-rep-14", "demo-dev-08", "demo-shop-02", date(2026, 11, 8), None, "Cancelled", Decimal("0.00")),
    ("demo-rep-15", "demo-dev-11", "demo-shop-03", date(2026, 11, 5), date(2026, 11, 14), "Completed", Decimal("2600.00")),
    ("demo-rep-16", "demo-dev-12", "demo-shop-01", date(2026, 10, 28), date(2026, 11, 6), "Completed", Decimal("1900.00")),
    ("demo-rep-17", "demo-dev-03", "demo-shop-02", date(2026, 11, 29), None, "In Progress", Decimal("3100.00")),
    ("demo-rep-18", "demo-dev-12", "demo-shop-01", date(2026, 12, 2), None, "Received", Decimal("650.00")),
    ("demo-rep-19", "demo-dev-01", "demo-shop-01", date(2026, 11, 15), None, "In Progress", Decimal("1300.00")),
]

PAYMENTS = [
    ("demo-pay-00", "demo-rep-00", Decimal("800.00"), "Cash", "Paid", date(2026, 11, 28)),
    ("demo-pay-01", "demo-rep-00", Decimal("400.00"), "Card", "Failed", date(2026, 11, 29)),
    ("demo-pay-02", "demo-rep-01", Decimal("1000.00"), "Card", "Paid", date(2026, 11, 28)),
    ("demo-pay-03", "demo-rep-01", Decimal("300.00"), "Cash", "Failed", date(2026, 11, 29)),
    ("demo-pay-04", "demo-rep-01", Decimal("200.00"), "Card", "Refunded", date(2026, 11, 30)),
    ("demo-pay-05", "demo-rep-02", Decimal("950.00"), "Cash", "Paid", date(2026, 11, 30)),
    ("demo-pay-06", "demo-rep-03", Decimal("500.00"), "Bank Transfer", "Paid", date(2026, 11, 26)),
    ("demo-pay-07", "demo-rep-03", Decimal("250.00"), "Card", "Refunded", date(2026, 12, 1)),
    ("demo-pay-08", "demo-rep-04", Decimal("2800.00"), "Bank Transfer", "Paid", date(2026, 11, 29)),
    ("demo-pay-09", "demo-rep-05", Decimal("300.00"), "Cash", "Pending", date(2026, 11, 25)),
    ("demo-pay-10", "demo-rep-06", Decimal("1200.00"), "Card", "Paid", date(2026, 11, 28)),
    ("demo-pay-11", "demo-rep-07", Decimal("1500.00"), "Bank Transfer", "Paid", date(2026, 11, 23)),
    ("demo-pay-12", "demo-rep-07", Decimal("500.00"), "Cash", "Pending", date(2026, 11, 26)),
    ("demo-pay-13", "demo-rep-08", Decimal("600.00"), "Cash", "Paid", date(2026, 11, 25)),
    ("demo-pay-14", "demo-rep-09", Decimal("1100.00"), "Card", "Paid", date(2026, 11, 24)),
    ("demo-pay-15", "demo-rep-10", Decimal("200.00"), "Cash", "Paid", date(2026, 11, 20)),
    ("demo-pay-16", "demo-rep-11", Decimal("4200.00"), "Bank Transfer", "Paid", date(2026, 11, 23)),
    ("demo-pay-17", "demo-rep-12", Decimal("4500.00"), "Card", "Paid", date(2026, 11, 20)),
    ("demo-pay-18", "demo-rep-13", Decimal("800.00"), "Cash", "Paid", date(2026, 11, 16)),
    ("demo-pay-19", "demo-rep-15", Decimal("2600.00"), "Bank Transfer", "Paid", date(2026, 11, 14)),
    ("demo-pay-20", "demo-rep-16", Decimal("1900.00"), "Cash", "Paid", date(2026, 11, 6)),
    ("demo-pay-21", "demo-rep-17", Decimal("1000.00"), "Card", "Paid", date(2026, 11, 30)),
    ("demo-pay-22", "demo-rep-19", Decimal("600.00"), "Cash", "Paid", date(2026, 11, 18)),
]

REPAIR_MODULES = [
    ("demo-rep-00", "demo-mod-01"),
    ("demo-rep-01", EXISTING_MODULE),
    ("demo-rep-03", "demo-mod-08"),
    ("demo-rep-04", "demo-mod-06"),
    ("demo-rep-06", "demo-mod-07"),
    ("demo-rep-07", "demo-mod-02"),
    ("demo-rep-09", "demo-mod-03"),
    ("demo-rep-12", "demo-mod-05"),
    ("demo-rep-13", "demo-mod-04"),
    ("demo-rep-15", "demo-mod-06"),
    ("demo-rep-16", "demo-mod-02"),
    ("demo-rep-17", "demo-mod-05"),
    ("demo-rep-19", "demo-mod-02"),
]

SUPPLIER_MODULES = [
    (EXISTING_SUPPLIER, EXISTING_MODULE),
    (EXISTING_SUPPLIER, "demo-mod-01"),
    (EXISTING_SUPPLIER, "demo-mod-03"),
    (EXISTING_SUPPLIER, "demo-mod-08"),
    ("demo-sup-01", "demo-mod-02"),
    ("demo-sup-01", "demo-mod-04"),
    ("demo-sup-02", "demo-mod-07"),
    ("demo-sup-03", "demo-mod-01"),
    ("demo-sup-03", "demo-mod-04"),
    ("demo-sup-03", "demo-mod-08"),
    ("demo-sup-04", "demo-mod-05"),
    ("demo-sup-04", "demo-mod-06"),
]


def execute(query, params=()):
    database.execute(query, params)


def main():
    # Normalize the original sample row so the dashboard reads naturally.
    execute(
        "UPDATE CUSTOMER SET NAME = ?, PHONE = ?, ADDRESS = ? WHERE CUSTOMER_ID = ?",
        ("Ayman Hassan", "01001234567", "Nasr City, Cairo", EXISTING_CUSTOMER),
    )
    execute(
        "UPDATE DEVICE SET CATEGORY = ?, BRAND = ?, MODEL_NUM = ? WHERE DEVICE_ID = ?",
        ("Smartphone", "Samsung", "Galaxy S21", EXISTING_DEVICE),
    )
    execute(
        "UPDATE REPAIR_SHOP SET NAME = ?, STAFF_COUNT = ?, EMAIL = ?, LOCATION = ? "
        "WHERE REPAIR_SHOP_ID = ?",
        ("Heliopolis Repair", 6, "heliopolis@repairflow.local", "Heliopolis, Cairo", EXISTING_SHOP),
    )
    execute(
        "UPDATE MODULE_SUPPLIERS SET NAME = ?, EMAIL = ?, PHONE = ?, LOCATION = ? "
        "WHERE SUPPLIER_ID = ?",
        ("Nile Parts Trading", "sales@nileparts.local", "01011112222", "Downtown, Cairo", EXISTING_SUPPLIER),
    )
    execute(
        "UPDATE MODULE SET MANUFACTURER = ?, MODULE_NUMBER = ?, NAME = ?, "
        "CATEGORY = ?, QUANTITY = ? WHERE MODULE_ID = ?",
        ("Apple", "BT-IP14", "iPhone 14 Battery", "Batteries", 20, EXISTING_MODULE),
    )

    # Relationship rows can reference demo ids from either side, so clear them
    # before any parent rows are deleted.
    execute(
        "DELETE FROM SUPPLIER_MODULE WHERE SUPPLIER_ID LIKE ? OR MODULE_ID LIKE ?",
        ("demo-%", "demo-%"),
    )
    execute(
        "DELETE FROM SUPPLIER_MODULE WHERE SUPPLIER_ID = ? AND MODULE_ID = ?",
        (EXISTING_SUPPLIER, EXISTING_MODULE),
    )
    execute(
        "DELETE FROM REPAIR_MODULE WHERE REPAIR_ID LIKE ? OR MODULE_ID LIKE ?",
        ("demo-%", "demo-%"),
    )

    for table, column in (
        ("PAYMENT", "PAYMENT_ID"),
        ("REPAIRS", "REPAIR_ID"),
        ("MODULE", "MODULE_ID"),
        ("MODULE_SUPPLIERS", "SUPPLIER_ID"),
        ("REPAIR_SHOP", "REPAIR_SHOP_ID"),
        ("DEVICE", "DEVICE_ID"),
        ("CUSTOMER", "CUSTOMER_ID"),
    ):
        execute(f"DELETE FROM {table} WHERE {column} LIKE ?", ("demo-%",))

    if KEEP_CUSTOMER_IDS is None:
        customers = CUSTOMERS
        devices = DEVICES
        repairs = REPAIRS
        payments = PAYMENTS
        repair_modules = REPAIR_MODULES
    else:
        customers = [row for row in CUSTOMERS if row[0] in KEEP_CUSTOMER_IDS]
        device_ids = {
            row[0] for row in DEVICES if row[1] in KEEP_CUSTOMER_IDS
        }
        devices = [row for row in DEVICES if row[0] in device_ids]
        repair_ids = {row[0] for row in REPAIRS if row[1] in device_ids}
        repairs = [row for row in REPAIRS if row[0] in repair_ids]
        payments = [row for row in PAYMENTS if row[1] in repair_ids]
        repair_modules = [
            row for row in REPAIR_MODULES if row[0] in repair_ids
        ]

    for row in customers:
        execute(
            "INSERT INTO CUSTOMER (CUSTOMER_ID, NAME, PHONE, ADDRESS) VALUES (?, ?, ?, ?)",
            row,
        )
    for row in SHOPS:
        execute(
            "INSERT INTO REPAIR_SHOP (REPAIR_SHOP_ID, NAME, STAFF_COUNT, EMAIL, LOCATION) "
            "VALUES (?, ?, ?, ?, ?)",
            row,
        )
    for row in SUPPLIERS:
        execute(
            "INSERT INTO MODULE_SUPPLIERS (SUPPLIER_ID, EMAIL, PHONE, NAME, LOCATION) "
            "VALUES (?, ?, ?, ?, ?)",
            row,
        )
    for row in MODULES:
        execute(
            "INSERT INTO MODULE (MODULE_ID, MANUFACTURER, MODULE_NUMBER, NAME, CATEGORY, QUANTITY) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            row,
        )
    for row in devices:
        execute(
            "INSERT INTO DEVICE (DEVICE_ID, CUSTOMER_ID, CATEGORY, BRAND, MODEL_NUM) "
            "VALUES (?, ?, ?, ?, ?)",
            row,
        )
    for row in repairs:
        execute(
            "INSERT INTO REPAIRS (REPAIR_ID, DEVICE_ID, REPAIR_SHOP_ID, DATE_IN, DATE_OUT, STATUS, REPAIR_COST) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            row,
        )
    for row in payments:
        execute(
            "INSERT INTO PAYMENT (PAYMENT_ID, REPAIR_ID, AMOUNT, PAYMENT_TYPE, STATUS, PAYMENT_DATE) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            row,
        )
    for repair_id, module_id in repair_modules:
        execute(
            "INSERT INTO REPAIR_MODULE (REPAIR_ID, MODULE_ID) VALUES (?, ?)",
            (repair_id, module_id),
        )
    for supplier_id, module_id in SUPPLIER_MODULES:
        execute(
            "INSERT INTO SUPPLIER_MODULE (SUPPLIER_ID, MODULE_ID) VALUES (?, ?)",
            (supplier_id, module_id),
        )

    counts = {}
    for table in (
        "CUSTOMER",
        "DEVICE",
        "REPAIR_SHOP",
        "MODULE_SUPPLIERS",
        "MODULE",
        "REPAIRS",
        "PAYMENT",
        "REPAIR_MODULE",
        "SUPPLIER_MODULE",
    ):
        counts[table] = database.fetch_one(f"SELECT COUNT(*) AS c FROM {table}")["c"]
    print("SEEDED", counts)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
