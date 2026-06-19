"""Transparent MESO-fit scoring using observable fields and cautious AI classifications."""

from __future__ import annotations

import pandas as pd

from src.utils import normalized_text, value_or_empty, website_domain


def assign_priority_tier(score: int) -> str:
    """Convert the documented 0–100 score into the pipeline's priority label."""
    if score >= 80:
        return "A"
    if score >= 65:
        return "B"
    if score >= 50:
        return "C"
    return "Monitor"


def _level_score(value: object, high: int, medium: int) -> int:
    """Turn an evidence-aware Low/Medium/High classification into bounded points."""
    return high if normalized_text(value) == "high" else medium if normalized_text(value) == "medium" else 0


def score_account(row: dict) -> dict:
    """Score one account conservatively; missing evidence earns few or no points."""
    text = " ".join(value_or_empty(value) for value in row.values()).lower()
    segment = value_or_empty(row.get("segment") or row.get("segment_query_used"))
    region = value_or_empty(row.get("city_region") or row.get("region_query_used") or row.get("address"))
    renewable_terms = ("renewable", "wind", "hydrogen", "battery", "storage", "microgrid", "hybrid", "fuels")
    complex_terms = ("port", "offshore", "marine", "energy", "hydrogen", "microgrid", "storage", "oil and gas")
    trigger_terms = ("project", "planning", "development", "transition", "expansion", "net zero")
    renewable = any(term in text for term in renewable_terms)
    complex_system = any(term in text for term in complex_terms)
    trigger = any(term in text for term in trigger_terms)
    atlantic = any(term in text for term in ("newfoundland", "labrador", "st john", "atlantic", "nova scotia", "new brunswick", "prince edward"))
    website, maps_url = value_or_empty(row.get("website_uri")), value_or_empty(row.get("google_maps_uri"))
    buyers = value_or_empty(row.get("likely_buyer_titles"))
    scores = {
        "energy_system_complexity_score": min(20, (10 if complex_system else 2) + _level_score(row.get("technical_complexity_level"), 10, 5)),
        "early_stage_planning_score": 12 if trigger else 4,
        "renewable_hybrid_storage_score": 15 if renewable else 2,
        "emissions_pressure_score": min(15, (8 if any(term in text for term in ("decarbon", "emissions", "net zero", "transition")) else 2) + _level_score(row.get("decarbonization_relevance"), 7, 3)),
        "capital_planning_score": 9 if any(term in text for term in ("infrastructure", "capital", "port", "project", "development")) else 2,
        "angler_fit_score": 10 if atlantic and complex_system else 6 if atlantic or complex_system else 1,
        "stakeholder_accessibility_score": 5 if buyers else 2 if website else 0,
        "evidence_quality_score": 5 if website and maps_url else 3 if website_domain(website) else 1,
        "near_term_trigger_score": 5 if trigger else 1,
    }
    total = min(100, sum(scores.values()))
    return {**scores, "meso_fit_score": total, "priority_tier": assign_priority_tier(total), "segment": segment, "region": region}


def score_accounts_batch(df: pd.DataFrame) -> pd.DataFrame:
    """Append a score breakdown to each input account without losing its source fields."""
    if df.empty:
        return df.copy()
    calculations = pd.DataFrame([score_account(row) for row in df.to_dict("records")]).drop(columns=["segment", "region"])
    return pd.concat([df.reset_index(drop=True), calculations.reset_index(drop=True)], axis=1)
