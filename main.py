"""Entry point for the repair management desktop application."""

import tkinter as tk
from tkinter import ttk

import customers
import devices
import modules
import payments
import repair_shops
import repairs
import suppliers


def main():
    root = tk.Tk()
    root.title("Repair Management")
    root.geometry("430x440")
    root.resizable(False, False)

    ttk.Label(
        root,
        text="Repair Management",
        font=("TkDefaultFont", 18, "bold"),
        padding=(20, 20, 20, 12),
    ).pack()
    ttk.Label(
        root,
        text="Choose a section. SQL Server is contacted when a section opens.",
        wraplength=360,
        justify="center",
        padding=(15, 0, 15, 15),
    ).pack()

    sections = [
        ("Customers", customers.open_window),
        ("Devices", devices.open_window),
        ("Repair Shops", repair_shops.open_window),
        ("Module Suppliers", suppliers.open_window),
        ("Modules", modules.open_window),
        ("Repairs", repairs.open_window),
        ("Payments", payments.open_window),
    ]
    for title, open_window in sections:
        ttk.Button(
            root,
            text=title,
            command=lambda callback=open_window: callback(root),
            width=28,
        ).pack(pady=4)

    ttk.Label(
        root,
        text="For database setup and connection options, see README.md.",
        wraplength=360,
        padding=15,
    ).pack()
    root.mainloop()


if __name__ == "__main__":
    main()
