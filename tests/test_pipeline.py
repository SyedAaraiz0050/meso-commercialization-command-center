"""Tests for creating durable CRM records from real discovered accounts."""

import pandas as pd

from src.pipeline import build_new_pipeline_records


def test_new_scored_account_creates_identified_pipeline_record() -> None:
    """A newly scored Places account should appear in the CRM with a safe starting stage."""
    scored = pd.DataFrame([{
        "place_id": "real-place-123", "account_name": "Harbour Energy Organization",
        "segment": "Ports / Offshore Wind", "priority_tier": "B",
        "website_uri": "https://harbour-energy.invalid",
    }])
    records = build_new_pipeline_records(scored, pd.DataFrame())
    assert len(records) == 1
    assert records.loc[0, "pipeline_stage"] == "Identified"
    assert records.loc[0, "source_api"] == "Google Places API"


def test_existing_pipeline_record_is_not_recreated() -> None:
    """Repeated scoring must preserve user-owned pipeline history and not duplicate its account."""
    scored = pd.DataFrame([{
        "place_id": "real-place-123", "account_name": "Harbour Energy Organization",
        "segment": "Ports / Offshore Wind", "priority_tier": "B",
    }])
    existing = pd.DataFrame([{"account_id": "real-place-123", "pipeline_stage": "Contacted"}])
    assert build_new_pipeline_records(scored, existing).empty
