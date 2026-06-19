"""SQLite cache helpers used when cloud Sheets access is unavailable or unnecessary."""

import sqlite3
import pandas as pd

from src.config import load_settings

ALLOWED_TABLES = {"raw_places_accounts", "processed_accounts", "scored_accounts", "pipeline", "research_notes"}


def _connection() -> sqlite3.Connection:
    """Create the database folder before opening the local SQLite file."""
    path = load_settings().sqlite_db_path
    path.parent.mkdir(exist_ok=True)
    return sqlite3.connect(path)


def init_db() -> None:
    """Initialize the SQLite file; tables appear when pipeline data is first saved."""
    with _connection():
        pass


def save_dataframe(table_name: str, df: pd.DataFrame) -> None:
    """Replace an approved cache table with the latest local pipeline output."""
    if table_name not in ALLOWED_TABLES:
        raise ValueError(f"Unsupported table '{table_name}'.")
    with _connection() as connection:
        df.to_sql(table_name, connection, if_exists="replace", index=False)


def save_pipeline_updates(pipeline_df: pd.DataFrame) -> None:
    """Persist user edits from the local dashboard pipeline table.

    Keeping this wrapper separate makes it obvious that the dashboard is updating CRM state,
    rather than overwriting discovery or scoring source data.
    """
    save_dataframe("pipeline", pipeline_df)


def load_dataframe(table_name: str) -> pd.DataFrame:
    """Return cached data or a safe empty table when the pipeline has not run yet."""
    if table_name not in ALLOWED_TABLES:
        raise ValueError(f"Unsupported table '{table_name}'.")
    with _connection() as connection:
        try:
            return pd.read_sql_query(f"SELECT * FROM {table_name}", connection)
        except Exception:
            return pd.DataFrame()
