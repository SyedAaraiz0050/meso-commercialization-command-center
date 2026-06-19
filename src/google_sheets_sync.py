"""Optional Google Sheets CRM-lite integration with clear setup errors."""

from __future__ import annotations

import pandas as pd
from src.config import get_project_root, load_settings


def get_sheets_client():
    """Authenticate the configured service account after validating local setup."""
    settings = load_settings()
    credential_path = get_project_root() / settings.google_service_account_file
    if not settings.google_sheet_id:
        raise ValueError("GOOGLE_SHEET_ID is missing. Add it to .env before syncing Sheets.")
    if not credential_path.exists():
        raise FileNotFoundError(f"Service-account file not found: {credential_path}. See docs/api_setup.md.")
    import gspread
    return gspread.service_account(filename=str(credential_path))


def _worksheet(tab_name: str):
    """Open the requested user-facing CRM tab in the configured spreadsheet."""
    return get_sheets_client().open_by_key(load_settings().google_sheet_id).worksheet(tab_name)


def read_sheet(tab_name: str) -> pd.DataFrame:
    """Load all records from a tab into a DataFrame for local work."""
    return pd.DataFrame(_worksheet(tab_name).get_all_records())


def write_sheet(tab_name: str, df: pd.DataFrame) -> None:
    """Replace a tab's automated table after callers preserve needed manual values in the DataFrame."""
    sheet = _worksheet(tab_name)
    values = [df.columns.tolist()] + df.fillna("").astype(str).values.tolist()
    sheet.clear()
    sheet.update(values, "A1")


def append_rows(tab_name: str, rows: list[dict]) -> None:
    """Append records without overwriting existing manually maintained CRM rows."""
    if rows:
        sheet = _worksheet(tab_name)
        headers = sheet.row_values(1)
        sheet.append_rows([[row.get(header, "") for header in headers] for row in rows])


def update_accounts_sheet(df: pd.DataFrame) -> None:
    """Write the latest enriched account table to the Accounts tab."""
    write_sheet("Accounts", df)


def update_pipeline_sheet(df: pd.DataFrame) -> None:
    """Write the latest pipeline table to the Pipeline tab."""
    write_sheet("Pipeline", df)
