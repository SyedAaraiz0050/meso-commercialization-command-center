"""Command-line orchestration for discovery, analysis, scoring, and Sheets sync."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import pandas as pd

from src.config import get_project_root
from src.database import init_db, load_dataframe, save_dataframe
from src.google_sheets_sync import update_accounts_sheet
from src.openai_account_analyzer import analyze_accounts_batch, generate_account_brief
from src.places_account_search import run_places_discovery
from src.score_accounts import score_accounts_batch


PIPELINE_COLUMNS = [
    "pipeline_id", "account_id", "account_name", "segment", "priority_tier", "pipeline_stage",
    "stakeholder_name", "stakeholder_title", "stakeholder_source", "last_touch_date", "next_action",
    "next_action_date", "response_status", "notes", "source_api", "website_uri", "updated_at",
]


def _real_processed_accounts() -> pd.DataFrame:
    """Load real Google Places records only; the app never falls back to demonstration data."""
    root = get_project_root()
    processed_path = root / "data" / "processed_accounts.csv"
    if processed_path.exists():
        processed = pd.read_csv(processed_path)
        if not processed.empty:
            # Places uses `display_name`, while the CRM, scorer, and dashboard use `account_name`.
            # Copying rather than renaming preserves the raw API field for traceability.
            if "account_name" not in processed and "display_name" in processed:
                processed["account_name"] = processed["display_name"]
            if "segment" not in processed and "segment_query_used" in processed:
                processed["segment"] = processed["segment_query_used"]
            if "address" not in processed and "formatted_address" in processed:
                processed["address"] = processed["formatted_address"]
            if "city_region" not in processed and "region_query_used" in processed:
                processed["city_region"] = processed["region_query_used"]
            return processed
    cached = load_dataframe("processed_accounts")
    if not cached.empty:
        return cached
    raise FileNotFoundError("No real Places accounts are available. Run --discover after configuring Google Places API (New).")


def build_new_pipeline_records(scored_df: pd.DataFrame, existing_pipeline: pd.DataFrame) -> pd.DataFrame:
    """Create one `Identified` CRM record for each newly discovered real organization.

    Existing records are never recreated, so a later scoring run cannot erase a user's stage,
    notes, dates, or outreach history.
    """
    existing_ids = set(existing_pipeline.get("account_id", pd.Series(dtype=str)).fillna("").astype(str))
    timestamp = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    rows: list[dict] = []
    for account in scored_df.to_dict("records"):
        account_id = str(account.get("place_id") or account["account_name"].lower().replace(" ", "-"))
        if account_id in existing_ids:
            continue
        rows.append({
            "pipeline_id": f"pipeline-{account_id}", "account_id": account_id,
            "account_name": account["account_name"], "segment": account.get("segment", "Unclassified"),
            "priority_tier": account.get("priority_tier", "Monitor"), "pipeline_stage": "Identified",
            "stakeholder_name": "", "stakeholder_title": "", "stakeholder_source": "",
            "last_touch_date": "", "next_action": account.get("recommended_next_action") or "Validate public evidence and identify a relevant buyer.",
            "next_action_date": "", "response_status": "Not contacted",
            "notes": "Automatically created from a Google Places discovery record. Validate commercial relevance before outreach.",
            "source_api": "Google Places API", "website_uri": account.get("website_uri", ""), "updated_at": timestamp,
        })
    return pd.DataFrame(rows, columns=PIPELINE_COLUMNS)


def seed_pipeline_from_scored_accounts(scored_df: pd.DataFrame) -> pd.DataFrame:
    """Add new account records to the local CRM table while preserving prior manual updates."""
    existing = load_dataframe("pipeline")
    new_records = build_new_pipeline_records(scored_df, existing)
    combined = pd.concat([existing, new_records], ignore_index=True) if not existing.empty else new_records
    # Align old tables with the current CRM schema before saving a durable, predictable table.
    combined = combined.reindex(columns=PIPELINE_COLUMNS, fill_value="")
    save_dataframe("pipeline", combined)
    return combined


def run_discovery() -> pd.DataFrame:
    """Discover and cache deduplicated Places candidates locally."""
    result = run_places_discovery()
    root = get_project_root()
    save_dataframe("raw_places_accounts", pd.read_csv(root / "data" / "raw_places_accounts.csv"))
    save_dataframe("processed_accounts", result)
    return result


def run_analysis() -> pd.DataFrame:
    """Add OpenAI structured intelligence and persist it for later scoring and dashboard use."""
    result = analyze_accounts_batch(_real_processed_accounts())
    save_dataframe("processed_accounts", result)
    # Persist the enriched rows to the same processed export used by the scoring command.
    result.to_csv(get_project_root() / "data" / "processed_accounts.csv", index=False)
    return result


def run_scoring() -> pd.DataFrame:
    """Score real accounts, export results, create briefs, and seed the local CRM pipeline."""
    result = score_accounts_batch(_real_processed_accounts())
    root = get_project_root()
    result.to_csv(root / "data" / "scored_accounts.csv", index=False)
    save_dataframe("scored_accounts", result)
    seed_pipeline_from_scored_accounts(result)
    briefs = "\n---\n".join(generate_account_brief(row) for row in result.to_dict("records"))
    (root / "briefs" / "generated_account_briefs.md").write_text(briefs, encoding="utf-8")
    return result


def sync_to_sheets() -> None:
    """Write only the scored table to cloud Sheets as an explicit user-controlled action."""
    accounts = load_dataframe("scored_accounts")
    update_accounts_sheet(accounts if not accounts.empty else run_scoring())


def run_full_pipeline() -> pd.DataFrame:
    """Run all API stages in order; it requires the user's configured credentials."""
    run_discovery()
    run_analysis()
    scored = run_scoring()
    sync_to_sheets()
    return scored


def main() -> None:
    """Expose small explicit commands so API usage and cost remain in the user's control."""
    parser = argparse.ArgumentParser(description="MESO Commercialization Command Center pipeline")
    stage = parser.add_mutually_exclusive_group(required=True)
    stage.add_argument("--discover", action="store_true", help="Run Google Places discovery.")
    stage.add_argument("--analyze", action="store_true", help="Run OpenAI structured analysis.")
    stage.add_argument("--score", action="store_true", help="Score current real Places accounts without API calls.")
    stage.add_argument("--sync-sheets", action="store_true", help="Write scored accounts to Google Sheets.")
    stage.add_argument("--all", action="store_true", help="Run all stages, including API calls and Sheets sync.")
    args = parser.parse_args()
    init_db()
    if args.discover:
        print(f"Saved {len(run_discovery())} unique Places accounts.")
    elif args.analyze:
        print(f"Analyzed {len(run_analysis())} accounts.")
    elif args.score:
        print(f"Scored {len(run_scoring())} accounts.")
    elif args.sync_sheets:
        sync_to_sheets()
        print("Synced scored accounts to Google Sheets.")
    else:
        print(f"Completed full pipeline for {len(run_full_pipeline())} accounts.")


if __name__ == "__main__":
    main()
