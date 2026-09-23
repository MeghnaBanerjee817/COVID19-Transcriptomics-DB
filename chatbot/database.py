# ============================================================
# database.py
# COVID-19 Transcriptomics Database
# PostgreSQL Database Interface for AI Chatbot
# ============================================================

import os
import pandas as pd

from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL


# ============================================================
# DATABASE CONFIGURATION
# ============================================================

DB_USER = os.getenv(
    "COVID_DB_USER",
    "postgres"
)

DB_PASSWORD = os.getenv(
    "COVID_DB_PASSWORD",
    "postgres123"
)

DB_HOST = os.getenv(
    "COVID_DB_HOST",
    "localhost"
)

DB_PORT = os.getenv(
    "COVID_DB_PORT",
    "5432"
)

DB_NAME = os.getenv(
    "COVID_DB_NAME",
    "COVID-19_Transcriptomics"
)


# ============================================================
# DATABASE CONNECTION URL
# ============================================================

DATABASE_URL = URL.create(
    drivername="postgresql+psycopg2",
    username=DB_USER,
    password=DB_PASSWORD,
    host=DB_HOST,
    port=int(DB_PORT),
    database=DB_NAME
)


# ============================================================
# DATABASE ENGINE
# ============================================================

_engine = None


def get_engine():

    global _engine

    if _engine is None:

        _engine = create_engine(
            DATABASE_URL,
            pool_pre_ping=True
        )

    return _engine


# ============================================================
# TEST DATABASE CONNECTION
# ============================================================

def test_connection():

    try:

        engine = get_engine()

        with engine.connect() as conn:

            conn.execute(
                text("SELECT 1")
            )

        return True, "Database connection successful."

    except Exception as e:

        return False, (
            "Database connection failed: "
            + str(e)
        )


# ============================================================
# EXECUTE READ-ONLY QUERY
# ============================================================

def execute_query(
    query,
    params=None
):

    if not query or not query.strip():

        raise ValueError(
            "SQL query cannot be empty."
        )

    cleaned_query = query.strip().lower()


    # --------------------------------------------------------
    # Only SELECT and WITH queries are allowed
    # --------------------------------------------------------

    if not (
        cleaned_query.startswith("select")
        or cleaned_query.startswith("with")
    ):

        raise ValueError(
            "Only SELECT queries are allowed."
        )


    # --------------------------------------------------------
    # Prevent database modification
    # --------------------------------------------------------

    forbidden_keywords = [
        "insert ",
        "update ",
        "delete ",
        "drop ",
        "alter ",
        "truncate ",
        "create ",
        "grant ",
        "revoke "
    ]

    for keyword in forbidden_keywords:

        if keyword in cleaned_query:

            raise ValueError(
                "Only read-only database queries are allowed."
            )


    # --------------------------------------------------------
    # Execute query
    # --------------------------------------------------------

    engine = get_engine()

    with engine.connect() as conn:

        df = pd.read_sql_query(
            text(query),
            conn,
            params=params or {}
        )

    return df


# ============================================================
# GET DATABASE TABLES
# ============================================================

def get_tables():

    query = """
        SELECT table_name
        FROM information_schema.tables
        WHERE table_schema = 'public'
        AND table_type = 'BASE TABLE'
        ORDER BY table_name;
    """

    df = execute_query(query)

    if df.empty:

        return []

    return df["table_name"].tolist()


# ============================================================
# GET TABLE COLUMNS
# ============================================================

def get_table_columns(table_name):

    query = """
        SELECT
            column_name,
            data_type,
            is_nullable,
            ordinal_position
        FROM information_schema.columns
        WHERE table_schema = 'public'
        AND table_name = :table_name
        ORDER BY ordinal_position;
    """

    return execute_query(
        query,
        {
            "table_name": table_name
        }
    )


# ============================================================
# GET COMPLETE DATABASE SCHEMA
# ============================================================

def get_database_schema():

    tables = get_tables()

    schema = {}

    for table in tables:

        columns_df = get_table_columns(
            table
        )

        schema[table] = columns_df.to_dict(
            orient="records"
        )

    return schema


# ============================================================
# GET DATABASE SCHEMA AS TEXT
# ============================================================

def get_schema_text():

    schema = get_database_schema()

    if not schema:

        return "No database tables were found."

    output = []

    for table_name, columns in schema.items():

        output.append(
            "\nTABLE: " + table_name
        )

        for column in columns:

            output.append(
                "  - "
                + str(column["column_name"])
                + " ("
                + str(column["data_type"])
                + ")"
            )

    return "\n".join(output)


# ============================================================
# DATABASE SUMMARY
# ============================================================

def get_database_summary():

    summary = {
        "database": DB_NAME,
        "host": DB_HOST,
        "port": DB_PORT,
        "tables": []
    }

    try:

        summary["tables"] = get_tables()

    except Exception as e:

        summary["error"] = str(e)

    return summary


# ============================================================
# CLOSE DATABASE ENGINE
# ============================================================

def close_engine():

    global _engine

    if _engine is not None:

        _engine.dispose()

        _engine = None


# ============================================================
# TEST WHEN FILE IS RUN DIRECTLY
# ============================================================

if __name__ == "__main__":

    print("=" * 60)
    print("COVID-19 Transcriptomics Database")
    print("PostgreSQL Database Connection Test")
    print("=" * 60)

    success, message = test_connection()

    print(message)

    if success:

        print("\nAvailable tables:")

        tables = get_tables()

        if len(tables) == 0:

            print("  No tables found.")

        else:

            for table in tables:

                print(
                    "  [OK] " + table
                )


        print("\nDatabase schema:")
        print(
            get_schema_text()
        )

    else:

        print("\nPlease check:")

        print(
            "  1. PostgreSQL is running"
        )

        print(
            "  2. Database name is correct"
        )

        print(
            "  3. Username is correct"
        )

        print(
            "  4. Password is correct"
        )

        print(
            "  5. PostgreSQL is using port 5432"
        )

        print(
            "  6. psycopg2-binary is installed"
        )
