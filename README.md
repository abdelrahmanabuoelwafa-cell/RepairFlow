# Repair Management

A beginner-friendly Tkinter desktop application for managing repair customers,
devices, repair shops, module suppliers, modules, repairs, and payments. The
application uses Microsoft SQL Server through `pyodbc`; SQL Server is required
for database operations. Windows with a local SQL Server installation is the
primary target.

## Project files

- `main.py` — main menu and application entry point.
- `database.py` — SQL Server configuration and database operations.
- `ui_common.py` — shared forms, CRUD window, validation, and relationship dialog.
- `customers.py`, `devices.py`, `repair_shops.py`, `suppliers.py`, `modules.py`,
  `repairs.py`, `payments.py` — configuration and entry points for each section.
- `sql/create_database.sql` — creates the database and all nine tables.
- `requirements.txt` — Python package dependencies.
- `setup_windows.bat` and `setup_linux.sh` — dependency setup helpers.

## Windows setup (primary)

### 1. Install prerequisites

Install Python 3 from [python.org](https://www.python.org/downloads/) and select
**Add python.exe to PATH**. Install [SQL Server Express](https://www.microsoft.com/sql-server/sql-server-downloads)
as a Database Engine using the default named instance `SQLEXPRESS`, and install
[SQL Server Management Studio (SSMS)](https://learn.microsoft.com/sql/ssms/download-sql-server-management-studio-ssms)
to administer the database. During setup, enable Windows Authentication and
grant your Windows account access to the SQL Server instance. The application
defaults to `localhost\SQLEXPRESS` with Windows Authentication.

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
`RepairManagementDB` and the seven entity tables plus `SUPPLIER_MODULE` and
`REPAIR_MODULE`. It is intended for a fresh database; do not run it again after
the tables have already been created.

### 4. Configure the SQL Server connection

The default connection uses Windows Authentication and
`localhost\SQLEXPRESS`. Before launching, set environment variables in the
same Command Prompt if your instance or database name differs:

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

The main menu opens without connecting to SQL Server. Opening an entity window
attempts the database connection and shows a clear error if SQL Server or its
ODBC driver is unavailable.

## Using the application

Each main-menu button opens a window with a record table and Add, Edit, Delete,
and Refresh actions. Device, repair, and payment forms use dropdowns that show
readable customer, device, shop, and repair choices. Required values, numbers,
dates, and email addresses are validated. Deleting a record referenced by
another record is blocked by SQL Server foreign keys and shown as an error.

Supplier and repair windows include **Manage Modules**. Add/remove actions are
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

## Database design

Primary keys are UUID strings generated by the application. Foreign keys
prevent orphaned records, and deletes do not cascade. The schema includes
unique customer phone, repair shop name/email, and supplier email/phone
constraints. Monetary amounts use `DECIMAL(10,2)`, dates use `DATE`, and
relationship tables have composite primary keys.
