"""Reusable Tkinter forms and management windows for the application."""

from datetime import date
from decimal import Decimal, InvalidOperation
import re
import tkinter as tk
from tkinter import messagebox, ttk
from uuid import uuid4

import database


def open_entity_window(parent, config):
    """Open a CRUD window configured for one database entity."""
    window = tk.Toplevel(parent)
    window.title(config["title"])
    window.geometry("900x500")
    window.minsize(680, 360)

    table_frame = ttk.Frame(window, padding=10)
    table_frame.pack(fill="both", expand=True)
    display_columns = config["display_columns"]
    column_names = [name for name, _label in display_columns]
    tree = ttk.Treeview(
        table_frame,
        columns=column_names,
        show="headings",
        selectmode="browse",
    )
    scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=scrollbar.set)
    for name, label in display_columns:
        tree.heading(name, text=label)
        tree.column(name, width=145, minwidth=90)
    tree.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    button_frame = ttk.Frame(window, padding=(10, 0, 10, 10))
    button_frame.pack(fill="x")
    status_text = tk.StringVar(value="Select Refresh to load database records.")
    ttk.Label(window, textvariable=status_text, padding=(10, 0, 10, 8)).pack(
        anchor="w"
    )

    def selected_id():
        selection = tree.selection()
        if not selection:
            messagebox.showwarning(
                "Selection required",
                "Select a record first.",
                parent=window,
            )
            return None
        return selection[0]

    def refresh():
        try:
            records = database.fetch_all(config["query"])
        except database.DatabaseError as error:
            status_text.set("Could not load records.")
            messagebox.showerror("Database error", str(error), parent=window)
            return

        tree.delete(*tree.get_children())
        for record in records:
            values = [record[name] for name in column_names]
            tree.insert("", "end", iid=str(record[config["id_column"]]), values=values)
        status_text.set(f"{len(records)} record(s) loaded.")

    def add_record():
        open_record_form(window, config, refresh)

    def edit_record():
        record_id = selected_id()
        if record_id is not None:
            open_record_form(window, config, refresh, record_id)

    def delete_record():
        record_id = selected_id()
        if record_id is None:
            return
        if not messagebox.askyesno(
            "Confirm deletion",
            "Delete the selected record? Related records may prevent deletion.",
            parent=window,
        ):
            return
        try:
            database.execute(
                f"DELETE FROM {config['table']} WHERE {config['id_column']} = ?",
                (record_id,),
            )
            status_text.set("Record deleted.")
            refresh()
        except database.DatabaseError as error:
            messagebox.showerror(
                "Could not delete record",
                f"The record may have related data, or the database rejected "
                f"the deletion.\n\n{error}",
                parent=window,
            )

    ttk.Button(button_frame, text="Add", command=add_record).pack(
        side="left", padx=(0, 6)
    )
    ttk.Button(button_frame, text="Edit", command=edit_record).pack(
        side="left", padx=6
    )
    ttk.Button(button_frame, text="Delete", command=delete_record).pack(
        side="left", padx=6
    )
    ttk.Button(button_frame, text="Refresh", command=refresh).pack(
        side="left", padx=6
    )
    if config.get("relationship"):
        ttk.Button(
            button_frame,
            text="Manage Modules",
            command=lambda: open_relationship_window(
                window, config["relationship"], selected_id()
            ),
        ).pack(side="right")

    refresh()
    return window


def open_record_form(parent, config, on_saved, record_id=None):
    """Open an add or edit form and save validated values to SQL Server."""
    editing = record_id is not None
    form = tk.Toplevel(parent)
    form.title(f"{'Edit' if editing else 'Add'} {config['singular']}")
    form.transient(parent)
    form.grab_set()

    fields = config["fields"]
    widgets = {}
    option_maps = {}

    for row_number, field in enumerate(fields):
        ttk.Label(form, text=field["label"]).grid(
            row=row_number, column=0, sticky="w", padx=10, pady=5
        )
        field_type = field.get("type")
        if field_type == "choice":
            try:
                options = database.fetch_all(field["options_query"])
            except database.DatabaseError as error:
                form.destroy()
                messagebox.showerror("Database error", str(error), parent=parent)
                return
            labels = [str(option["label"]) for option in options]
            option_maps[field["name"]] = {
                str(option["label"]): option["value"] for option in options
            }
            widget = ttk.Combobox(form, values=labels, state="readonly", width=36)
            if not labels:
                widget.configure(state="disabled")
        else:
            widget = ttk.Entry(form, width=39)
            if field_type == "date" and field.get("required", True):
                widget.insert(0, date.today().isoformat())
        widget.grid(row=row_number, column=1, sticky="ew", padx=10, pady=5)
        widgets[field["name"]] = widget

    if editing:
        selected_fields = ", ".join(field["name"] for field in fields)
        try:
            record = database.fetch_one(
                f"SELECT {selected_fields} FROM {config['table']} "
                f"WHERE {config['id_column']} = ?",
                (record_id,),
            )
        except database.DatabaseError as error:
            form.destroy()
            messagebox.showerror("Database error", str(error), parent=parent)
            return
        if record is None:
            form.destroy()
            messagebox.showerror(
                "Record not found", "Refresh the list and try again.", parent=parent
            )
            return
        for field in fields:
            value = record[field["name"]]
            widget = widgets[field["name"]]
            if field.get("type") == "choice":
                display = next(
                    (
                        label
                        for label, option_value in option_maps[field["name"]].items()
                        if str(option_value) == str(value)
                    ),
                    "",
                )
                widget.set(display)
            else:
                widget.insert(0, "" if value is None else str(value))

    def save():
        values = {}
        try:
            for field in fields:
                raw_value = widgets[field["name"]].get().strip()
                if field.get("required", True) and not raw_value:
                    raise ValueError(f"{field['label']} is required.")
                field_type = field.get("type")
                if not raw_value:
                    values[field["name"]] = None
                elif field_type == "choice":
                    try:
                        values[field["name"]] = option_maps[field["name"]][raw_value]
                    except KeyError as error:
                        raise ValueError(
                            f"Choose a valid value for {field['label']}."
                        ) from error
                elif field_type == "integer":
                    try:
                        number = int(raw_value)
                    except ValueError as error:
                        raise ValueError(
                            f"{field['label']} must be a whole number."
                        ) from error
                    if number < 0:
                        raise ValueError(f"{field['label']} cannot be negative.")
                    values[field["name"]] = number
                elif field_type == "decimal":
                    try:
                        amount = Decimal(raw_value)
                    except InvalidOperation as error:
                        raise ValueError(
                            f"{field['label']} must be a valid amount."
                        ) from error
                    if not amount.is_finite():
                        raise ValueError(f"{field['label']} must be a valid amount.")
                    if amount < 0:
                        raise ValueError(f"{field['label']} cannot be negative.")
                    values[field["name"]] = amount
                elif field_type == "date":
                    try:
                        values[field["name"]] = date.fromisoformat(raw_value)
                    except ValueError as error:
                        raise ValueError(
                            f"{field['label']} must use YYYY-MM-DD format."
                        ) from error
                elif field_type == "email":
                    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", raw_value):
                        raise ValueError(
                            f"Enter a valid email address for {field['label']}."
                        )
                    values[field["name"]] = raw_value
                else:
                    values[field["name"]] = raw_value

            if "date_in" in values and "date_out" in values:
                if (
                    values["date_in"] is not None
                    and values["date_out"] is not None
                    and values["date_out"] < values["date_in"]
                ):
                    raise ValueError("Date out cannot precede date in.")

            if editing:
                assignments = ", ".join(f"{name} = ?" for name in values)
                parameters = tuple(values.values()) + (record_id,)
                query = (
                    f"UPDATE {config['table']} SET {assignments} "
                    f"WHERE {config['id_column']} = ?"
                )
            else:
                values = {config["id_column"]: str(uuid4()), **values}
                names = ", ".join(values)
                parameter_marks = ", ".join("?" for _ in values)
                parameters = tuple(values.values())
                query = (
                    f"INSERT INTO {config['table']} ({names}) "
                    f"VALUES ({parameter_marks})"
                )
            database.execute(query, parameters)
        except (ValueError, database.DatabaseError) as error:
            messagebox.showerror("Could not save record", str(error), parent=form)
            return

        messagebox.showinfo(
            "Saved",
            f"{config['singular']} {'updated' if editing else 'added'} successfully.",
            parent=parent,
        )
        form.destroy()
        on_saved()

    button_row = len(fields)
    ttk.Button(form, text="Save", command=save).grid(
        row=button_row, column=0, padx=10, pady=10, sticky="ew"
    )
    ttk.Button(form, text="Cancel", command=form.destroy).grid(
        row=button_row, column=1, padx=10, pady=10, sticky="ew"
    )
    form.columnconfigure(1, weight=1)


def open_relationship_window(parent, config, entity_id):
    """Manage a many-to-many relationship with immediate database updates."""
    if entity_id is None:
        return

    window = tk.Toplevel(parent)
    window.title(config["title"])
    window.transient(parent)
    window.grab_set()
    ttk.Label(
        window,
        text="Available modules",
        padding=(10, 10, 10, 4),
    ).grid(row=0, column=0)
    ttk.Label(
        window,
        text="Associated modules",
        padding=(10, 10, 10, 4),
    ).grid(row=0, column=2)
    available = tk.Listbox(window, width=42, height=14, exportselection=False)
    associated = tk.Listbox(window, width=42, height=14, exportselection=False)
    available.grid(row=1, column=0, padx=10, pady=5)
    associated.grid(row=1, column=2, padx=10, pady=5)
    available_items = []
    associated_items = []

    def refresh():
        try:
            available_items[:] = database.fetch_all(
                f"""
                SELECT m.module_id AS value,
                       CONCAT(m.name, ' - ', m.module_number, ' (', m.module_id, ')')
                           AS label
                FROM MODULE AS m
                WHERE NOT EXISTS (
                    SELECT 1 FROM {config['junction']} AS j
                    WHERE j.{config['entity_column']} = ?
                      AND j.MODULE_ID = m.MODULE_ID
                )
                ORDER BY m.name
                """,
                (entity_id,),
            )
            associated_items[:] = database.fetch_all(
                f"""
                SELECT m.module_id AS value,
                       CONCAT(m.name, ' - ', m.module_number, ' (', m.module_id, ')')
                           AS label
                FROM MODULE AS m
                JOIN {config['junction']} AS j ON j.MODULE_ID = m.MODULE_ID
                WHERE j.{config['entity_column']} = ?
                ORDER BY m.name
                """,
                (entity_id,),
            )
        except database.DatabaseError as error:
            messagebox.showerror("Database error", str(error), parent=window)
            return
        available.delete(0, tk.END)
        associated.delete(0, tk.END)
        for item in available_items:
            available.insert(tk.END, item["label"])
        for item in associated_items:
            associated.insert(tk.END, item["label"])

    def add():
        selection = available.curselection()
        if not selection:
            messagebox.showwarning(
                "Selection required", "Select an available module.", parent=window
            )
            return
        try:
            database.execute(
                f"INSERT INTO {config['junction']} "
                f"({config['entity_column']}, MODULE_ID) VALUES (?, ?)",
                (entity_id, available_items[selection[0]]["value"]),
            )
            refresh()
        except database.DatabaseError as error:
            messagebox.showerror("Could not add module", str(error), parent=window)

    def remove():
        selection = associated.curselection()
        if not selection:
            messagebox.showwarning(
                "Selection required", "Select an associated module.", parent=window
            )
            return
        if not messagebox.askyesno(
            "Confirm removal",
            "Remove this module association?",
            parent=window,
        ):
            return
        try:
            database.execute(
                f"DELETE FROM {config['junction']} "
                f"WHERE {config['entity_column']} = ? AND MODULE_ID = ?",
                (entity_id, associated_items[selection[0]]["value"]),
            )
            refresh()
        except database.DatabaseError as error:
            messagebox.showerror("Could not remove module", str(error), parent=window)

    ttk.Button(window, text="Add >", command=add).grid(row=1, column=1, padx=5)
    ttk.Button(window, text="< Remove", command=remove).grid(row=1, column=3, padx=5)
    ttk.Button(window, text="Close", command=window.destroy).grid(
        row=2, column=0, columnspan=4, pady=(4, 10)
    )
    refresh()
