# RepairFlow — Repair Management Workspace

A polished desktop workspace for managing a repair center: customers, devices,
repair shops, module suppliers, modules, repairs, and payments. Built with
Python + Tkinter/ttk on top of Microsoft SQL Server through `pyodbc`.

The app is a single-window workspace: a dark sidebar switches between a live
**Dashboard** and seven entity sections. The dashboard combines a gradient hero,
pastel KPI cards, a clickable module grid, a live repair pipeline, and tabbed
recent-repairs / customer-balances panes. Every section is a full CRUD surface
with live search, status filters, sorting, CSV export, inline validation, and
relationship management.

## Demo

- `demo/repairflow_demo.mp4` — a 37-second walkthrough: dashboard, customer
  balances, live search, status filtering, row selection, payments, modules, and
  the Add Payment form.
- `demo/screenshots/` — stills for the dashboard, balances, repairs, payments,
  modules, customers, and the payment form.
- `demo/linkedin_post.md` — the technical write-up (Arabic + English).
- `demo/seed_demo.py` — idempotent sample dataset. After creating the schema,
  run `python demo/seed_demo.py` to reproduce the dashboard numbers.

The demo database contains realistic sample rows; the schema and queries are
unchanged. `sql/create_database.sql` still creates an empty database.

## Project files

- `main.py` — application shell, sidebar navigation, gradient dashboard, KPI
  cards, repair pipeline, recent repairs / balances tabs, and quick actions.
- `database.py` — SQL Server connection, query helpers, and friendly errors.
- `ui_common.py` — shared theme, gradient helpers, CRUD views, forms, validation,
  status chips, CSV export, and relationship dialog.
- `customers.py`, `devices.py`, `repair_shops.py`, `suppliers.py`, `modules.py`,
  `repairs.py`, `payments.py` — configuration and entry points for each section.
- `sql/create_database.sql` — creates the database and all nine tables.
- `requirements.txt` — Python package dependencies.
- `setup_windows.bat` and `setup_linux.sh` — dependency setup helpers.

## Windows setup (primary)

### 1. Install prerequisites

Install Python 3 from [python.org](https://www.python.org/downloads/) and select
**Add python.exe to PATH**. Install [SQL Server Express](https://www.microsoft.com/sql-server/sql-server-downloads)
as a Database Engine using either the default instance `MSSQLSERVER` or a named
instance such as `SQLEXPRESS`, and install
[SQL Server Management Studio (SSMS)](https://learn.microsoft.com/sql/ssms/download-sql-server-management-studio-ssms)
to administer the database. During setup, enable Windows Authentication and
grant your Windows account access to the SQL Server instance.

The application defaults to the server `localhost` and the database
`RepairManagementDB` with Windows Authentication. If your instance is named,
set `REPAIR_DB_SERVER` as shown below.

Install Microsoft's [ODBC Driver 18 for SQL Server](https://learn.microsoft.com/sql/connect/odbc/download-odbc-driver-for-sql-server).
`pyodbc` is the Python package; Microsoft's ODBC Driver is a separate system
installation. Both are needed for a database connection.

### 2. Install the Python package

Double-click `setup_windows.bat`, or run from Command Prompt in this folder:

```bat
setup_windows.bat
```

The script creates `.venv` and installs the dependency in `requirements.txt`.

### 3. Create the database

In SSMS, open `sql/create_database.sql` and execute it. The script creates
`RepairManagementDB`, the seven entity tables, and the two junction tables
(`SUPPLIER_MODULE` and `REPAIR_MODULE`). Run it once against a fresh database;
the `CREATE TABLE` statements will fail if the tables already exist.

### 4. Configure the SQL Server connection

The default connection uses Windows Authentication, the server `localhost`, and
the database `RepairManagementDB`. Set environment variables in the same
Command Prompt if your instance or database name differs:

```bat
set REPAIR_DB_SERVER=localhost\SQLEXPRESS
set REPAIR_DB_NAME=RepairManagementDB
set REPAIR_DB_AUTH=windows
```

For SQL Server Authentication, enable SQL Server and Windows Authentication
(mixed mode) in the SQL Server instance, create a SQL login with access to
`RepairManagementDB`, and set credentials in the same shell. Do not place
passwords in source files:

```bat
set REPAIR_DB_AUTH=sql
set REPAIR_DB_USER=your_sql_login
set REPAIR_DB_PASSWORD=your_password
```

Set `REPAIR_DB_DRIVER` only if you want to override the automatic driver
selection, for example:

```bat
set REPAIR_DB_DRIVER=ODBC Driver 18 for SQL Server
```

The Windows account or SQL login must have permission to access the database.
Driver 18 encryption is enabled with server-certificate trust for a typical
local development instance.

### 5. Run the application

```bat
.venv\Scripts\python main.py
```

The window opens immediately. The dashboard and each entity section load data
from SQL Server; if SQL Server or its ODBC driver is unavailable, the affected
view shows a clear inline error with a **Retry** button and the sidebar badge
changes to **Offline**.

## Using the application

- **Dashboard** — a gradient hero with live connection status and one-click
  **+ Customer / + Repair / + Payment** actions; four clickable KPI cards
  (customers, devices, active repairs, paid revenue); a clickable module grid;
  a repair pipeline by status; and tabbed **Recent Repairs** / **Balances**
  panes. Clicking a KPI, pipeline row, or activity row opens the matching
  section with the right filter already applied. **Refresh** reloads the metrics.
- **Sidebar** — switches between Dashboard, Customers, Devices, Repair Shops,
  Module Suppliers, Modules, Repairs, and Payments.
- **Search** — filters the current table as you type; the `✕` button clears it.
- **Status chips** — one-click filters on Repairs and Payments, with live counts.
- **Sort** — click any column header to sort, and click again to reverse.
- **Add / Edit / Delete / Refresh** — buttons above each table. Double-click a
  row (or press Enter) to edit, right-click for a context menu, and press Delete
  to remove the selected record.
- **Forms** — required values, whole numbers, amounts, dates (`YYYY-MM-DD`), and
  email addresses are validated inline. Date fields have a **Today** button.
  Press `Ctrl+Enter` to save or `Esc` to cancel.
- **Shortcuts** — `Ctrl+F` focuses search, `F5` refreshes the current section,
  `Ctrl+N` adds a record, and `Ctrl+E` edits the selected record.
- **Status colors** — repair and payment rows are tinted by status so open,
  waiting, completed, cancelled, paid, pending, failed, and refunded records are
  easy to scan.

Deleting a record shows how many related rows will also be removed. The schema
uses `ON DELETE CASCADE`, so deleting a customer also removes that customer's
devices, repairs, payments, and repair-module links. The confirmation dialog
lists the affected counts before anything is deleted.

Supplier and repair sections include **Manage Modules**. Add/remove actions are
saved immediately to the appropriate junction table; they do not create or
delete the module records themselves.

Repair statuses are `Received`, `In Progress`, `Waiting for Parts`, `Completed`,
and `Cancelled`. Payment types are `Cash`, `Card`, and `Bank Transfer`; payment
statuses are `Pending`, `Paid`, `Failed`, and `Refunded`. These choices can be
changed in the corresponding entity file.

## Linux Mint (secondary development setup)

Python, pip, and Tkinter are needed. If Tkinter is missing:

```bash
sudo apt install python3-tk python3-venv unixodbc libodbc2
```

Run `./setup_linux.sh`, then `source .venv/bin/activate` and
`python main.py`. This script does not install SQL Server. To connect from Linux
to a SQL Server, Microsoft's ODBC Driver and compatible
authentication/network configuration must also be installed separately.
`pyodbc`, the unixODBC runtime, and Microsoft's SQL Server ODBC Driver are
separate requirements on Linux. Linux is a development convenience; the
intended production database runs locally on Windows.

## Tech stack

- **Python 3.14** with **Tkinter + ttk**: canvas gradients, custom ttk styles,
  Treeview tables, modal forms, and a responsive single-window layout.
- **Microsoft SQL Server** with **T-SQL** and **`pyodbc`** (ODBC Driver 18).
- UUID string primary keys, `DECIMAL(10,2)` money, `DATE` columns, and
  `ON DELETE CASCADE` / `ON UPDATE CASCADE` foreign keys.
- Python's built-in `csv` module for exports.
- `mss` + `imageio-ffmpeg` are used only to record the demo (not runtime deps).

## Database design

Primary keys are UUID strings generated by the application. Foreign keys use
`ON DELETE CASCADE` and `ON UPDATE CASCADE`, so related rows are kept consistent
when a parent record is removed or re-keyed. The schema includes unique customer
phone, repair shop name/email, and supplier email/phone constraints. Monetary
amounts use `DECIMAL(10,2)`, dates use `DATE`, and relationship tables have
composite primary keys.

All application queries are written in SQL Server T-SQL: `TOP`, `CONCAT`,
`LEFT`, `COALESCE`, `DATE` conversion with style `23`, and `?` parameter markers
executed through `pyodbc`.
