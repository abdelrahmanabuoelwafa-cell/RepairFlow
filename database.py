"""SQL Server connection and small database helpers."""

import os


class DatabaseError(RuntimeError):
    """A database operation failed or its required driver is unavailable."""


def _connection_value(value):
    """Quote a connection-string value, including any closing braces."""
    return "{" + value.replace("}", "}}") + "}"


def settings():
    """Return the effective connection settings for display in the UI."""
    return {
        "server": os.getenv("REPAIR_DB_SERVER", "localhost"),
        "database": os.getenv("REPAIR_DB_NAME", "RepairManagementDB"),
        "authentication": os.getenv("REPAIR_DB_AUTH", "windows").lower(),
    }


def _friendly_message(message):
    """Turn common SQL Server errors into actionable, human-readable text."""
    lowered = message.lower()

    if "duplicate key" in lowered or "unique key constraint" in lowered:
        return (
            "A record with the same unique value already exists. Check for a "
            "duplicate phone number, email address, or name.\n\n" + message
        )
    if "string or binary data would be truncated" in lowered:
        return (
            "One of the entered values is too long for its database column. "
            "Shorten it and try again.\n\n" + message
        )
    if "check constraint" in lowered:
        return (
            "A value breaks a database rule. For example, numbers cannot be "
            "negative and a repair cannot be dated out before it was dated in."
            "\n\n" + message
        )
    if "reference constraint" in lowered or "foreign key" in lowered:
        return (
            "This record is still referenced by other records, so the database "
            "rejected the change.\n\n" + message
        )
    if "invalid object name" in lowered:
        return (
            "A required table is missing. Run sql/create_database.sql to create "
            "the schema.\n\n" + message
        )
    if "cannot open database" in lowered or "does not exist" in lowered:
        return (
            "The database could not be opened. Create RepairManagementDB with "
            "sql/create_database.sql, or set REPAIR_DB_NAME.\n\n" + message
        )
    if "login failed" in lowered:
        return (
            "SQL Server rejected the login. Check REPAIR_DB_AUTH, "
            "REPAIR_DB_USER, and REPAIR_DB_PASSWORD.\n\n" + message
        )
    if (
        "server was not found" in lowered
        or "error: 40" in lowered
        or "named pipes" in lowered
        or "tcp provider" in lowered
    ):
        return (
            "SQL Server could not be reached. Check that the service is running "
            "and that REPAIR_DB_SERVER is correct.\n\n" + message
        )
    return message


def _raise_database_error(error):
    """Convert a driver error into a DatabaseError, preserving other errors."""
    if isinstance(error, DatabaseError):
        raise error
    try:
        import pyodbc
    except ImportError:
        raise DatabaseError(str(error)) from error
    if isinstance(error, pyodbc.Error):
        raise DatabaseError(_friendly_message(str(error))) from error
    raise error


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

    current = settings()
    server = current["server"]
    database = current["database"]
    authentication = current["authentication"]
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
        raise DatabaseError("REPAIR_DB_AUTH must be 'windows' or 'sql'.")

    try:
        return pyodbc.connect(";".join(connection_parts), timeout=5)
    except pyodbc.Error as error:
        raise DatabaseError(
            "Could not connect to SQL Server.\n\n" + _friendly_message(str(error))
        ) from error


def _rows_from_cursor(cursor):
    """Return the current result set as a list of dictionaries."""
    column_names = [description[0] for description in cursor.description]
    return [dict(zip(column_names, row)) for row in cursor.fetchall()]


def fetch_all(query, parameters=()):
    """Return query results as dictionaries keyed by column name."""
    connection = connect()
    cursor = connection.cursor()
    try:
        cursor.execute(query, parameters)
        return _rows_from_cursor(cursor)
    except Exception as error:
        _raise_database_error(error)
    finally:
        cursor.close()
        connection.close()


def fetch_one(query, parameters=()):
    """Return a single query result as a dictionary, or None."""
    rows = fetch_all(query, parameters)
    return rows[0] if rows else None


def fetch_many(statements):
    """Run several (query, parameters) pairs on one connection.

    Returns one list of dictionaries per statement, in the same order.
    """
    connection = connect()
    cursor = connection.cursor()
    try:
        results = []
        for query, parameters in statements:
            cursor.execute(query, parameters)
            results.append(_rows_from_cursor(cursor))
        return results
    except Exception as error:
        _raise_database_error(error)
    finally:
        cursor.close()
        connection.close()


def execute(query, parameters=()):
    """Run one insert, update, or delete statement and commit it."""
    connection = connect()
    cursor = connection.cursor()
    try:
        cursor.execute(query, parameters)
        affected = cursor.rowcount
        connection.commit()
        return affected
    except Exception as error:
        connection.rollback()
        _raise_database_error(error)
    finally:
        cursor.close()
        connection.close()


def execute_transaction(statements, require_affected=()):
    """Run multiple write statements atomically in a single transaction.

    Each item is a (query, parameters) tuple. Returns the list of rowcounts.
    If any index in ``require_affected`` affects 0 rows, rolls back and raises
    DatabaseError.
    """
    connection = connect()
    cursor = connection.cursor()
    try:
        counts = []
        for index, (query, parameters) in enumerate(statements):
            cursor.execute(query, parameters)
            affected = cursor.rowcount
            if index in require_affected and affected == 0:
                raise DatabaseError("Insufficient stock for the selected module.")
            counts.append(affected)
        connection.commit()
        return counts
    except Exception as error:
        connection.rollback()
        _raise_database_error(error)
    finally:
        cursor.close()
        connection.close()
