"""SQL Server connection and small database helpers."""

import os


class DatabaseError(RuntimeError):
    """A database operation failed or its required driver is unavailable."""


def _connection_value(value):
    """Quote a connection-string value, including any closing braces."""
    return "{" + value.replace("}", "}}") + "}"


def connect():
    """Connect to SQL Server using environment-based settings."""
    try:
        import pyodbc
    except ImportError as error:
        raise DatabaseError(
            "pyodbc or its system ODBC runtime is unavailable. Run the setup "
            "script; on Linux Mint, also install unixODBC with "
            "'sudo apt install unixodbc libodbc2'."
        ) from error

    driver = os.getenv("REPAIR_DB_DRIVER")
    if not driver:
        installed_drivers = pyodbc.drivers()
        preferred_drivers = (
            "ODBC Driver 18 for SQL Server",
            "ODBC Driver 17 for SQL Server",
            "ODBC Driver 13 for SQL Server",
        )
        driver = next(
            (name for name in preferred_drivers if name in installed_drivers),
            None,
        )
    if not driver:
        raise DatabaseError(
            "Microsoft ODBC Driver for SQL Server was not found. Install "
            "ODBC Driver 18 or set REPAIR_DB_DRIVER to an installed driver name."
        )

    server = os.getenv("REPAIR_DB_SERVER", r"localhost\SQLEXPRESS")
    database = os.getenv("REPAIR_DB_NAME", "RepairManagementDB")
    authentication = os.getenv("REPAIR_DB_AUTH", "windows").lower()
    connection_parts = [
        f"DRIVER={{{driver}}}",
        f"SERVER={server}",
        f"DATABASE={database}",
        "Encrypt=yes",
        "TrustServerCertificate=yes",
    ]

    if authentication == "windows":
        connection_parts.append("Trusted_Connection=yes")
    elif authentication == "sql":
        username = os.getenv("REPAIR_DB_USER")
        password = os.getenv("REPAIR_DB_PASSWORD")
        if not username or password is None:
            raise DatabaseError(
                "SQL authentication requires REPAIR_DB_USER and "
                "REPAIR_DB_PASSWORD environment variables."
            )
        connection_parts.extend(
            (f"UID={_connection_value(username)}", f"PWD={_connection_value(password)}")
        )
    else:
        raise DatabaseError(
            "REPAIR_DB_AUTH must be 'windows' or 'sql'."
        )

    try:
        return pyodbc.connect(";".join(connection_parts), timeout=5)
    except pyodbc.Error as error:
        raise DatabaseError(f"Could not connect to SQL Server: {error}") from error


def fetch_all(query, parameters=()):
    """Return query results as dictionaries keyed by column name."""
    connection = connect()
    cursor = connection.cursor()
    try:
        cursor.execute(query, parameters)
        column_names = [description[0] for description in cursor.description]
        return [dict(zip(column_names, row)) for row in cursor.fetchall()]
    except Exception as error:
        if isinstance(error, DatabaseError):
            raise
        try:
            import pyodbc
        except ImportError:
            raise DatabaseError(str(error)) from error
        if isinstance(error, pyodbc.Error):
            raise DatabaseError(f"Database query failed: {error}") from error
        raise
    finally:
        cursor.close()
        connection.close()


def fetch_one(query, parameters=()):
    """Return a single query result as a dictionary, or None."""
    rows = fetch_all(query, parameters)
    return rows[0] if rows else None


def execute(query, parameters=()):
    """Run one insert, update, or delete statement and commit it."""
    connection = connect()
    cursor = connection.cursor()
    try:
        cursor.execute(query, parameters)
        connection.commit()
    except Exception as error:
        connection.rollback()
        try:
            import pyodbc
        except ImportError:
            raise DatabaseError(str(error)) from error
        if isinstance(error, pyodbc.Error):
            raise DatabaseError(f"Database operation failed: {error}") from error
        raise
    finally:
        cursor.close()
        connection.close()
