"""
Database connection utilities.

All SQL access in the application should go through
this module.

Author:
Meghna Banerjee
"""

import os
import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from urllib.parse import quote_plus


# -----------------------------------------------------
# Load environment variables
# -----------------------------------------------------

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

ENV_FILE = os.path.join(PROJECT_ROOT, ".env")

load_dotenv(ENV_FILE)


# -----------------------------------------------------
# PostgreSQL connection
# -----------------------------------------------------

# Streamlit Cloud:
#     credentials come from st.secrets["database"]
#
# Local development:
#     credentials continue to come from .env

DATABASE_URL = None


# -----------------------------------------------------
# Try Streamlit Secrets first
# -----------------------------------------------------

try:

    if "database" in st.secrets:

        db_secrets = st.secrets["database"]

        DATABASE_URL = db_secrets.get("DATABASE_URL")

        if not DATABASE_URL:

            host = db_secrets.get("PGHOST")
            port = db_secrets.get("PGPORT", "5432")
            user = db_secrets.get("PGUSER", "postgres")
            password = db_secrets.get("PGPASSWORD")
            database = db_secrets.get("PGDATABASE")

            if not all([host, password, database]):
                raise RuntimeError(
                    "Database credentials in Streamlit Secrets "
                    "are incomplete."
                )

            DATABASE_URL = (
                "postgresql+psycopg2://"
                f"{quote_plus(user)}:"
                f"{quote_plus(password)}@"
                f"{host}:{port}/"
                f"{database}"
            )

except Exception:
    DATABASE_URL = None


# -----------------------------------------------------
# Fall back to local .env
# -----------------------------------------------------

if not DATABASE_URL:

    DATABASE_URL = os.getenv("DATABASE_URL")

    if not DATABASE_URL:

        host = os.getenv("PGHOST")
        port = os.getenv("PGPORT", "5432")
        user = os.getenv("PGUSER", "postgres")
        password = os.getenv("PGPASSWORD")
        database = os.getenv("PGDATABASE")

        if not all([host, password, database]):
            raise RuntimeError(
                "Layerbase database credentials were not found "
                "in Streamlit Secrets or the .env file."
            )

        DATABASE_URL = (
            "postgresql+psycopg2://"
            f"{quote_plus(user)}:"
            f"{quote_plus(password)}@"
            f"{host}:{port}/"
            f"{database}"
        )

# -----------------------------------------------------
# SQLAlchemy engine
# -----------------------------------------------------

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    future=True,
    connect_args={
        "sslmode": "require"
    }
)


# -----------------------------------------------------
# Generic dataframe query
# -----------------------------------------------------

def fetch_dataframe(query, params=None):
    """
    Executes a SELECT query and returns a pandas DataFrame.
    """

    with engine.connect() as conn:
        return pd.read_sql(
            text(query),
            conn,
            params=params
        )


# -----------------------------------------------------
# Execute INSERT / UPDATE / DELETE
# -----------------------------------------------------

def execute_query(query, params=None):
    """
    Executes INSERT, UPDATE or DELETE statements.
    """

    with engine.begin() as conn:
        conn.execute(
            text(query),
            params or {}
        )
