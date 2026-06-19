"""Tests for the transparent score caps and tier boundaries."""

from src.score_accounts import assign_priority_tier, score_account


def test_score_is_bounded() -> None:
    """Even extremely positive inputs cannot exceed the documented 100-point maximum."""
    result = score_account({"segment": "Hydrogen port offshore wind storage", "address": "St. John's Newfoundland Atlantic", "website_uri": "https://example.com", "google_maps_uri": "https://maps.google.com", "likely_buyer_titles": "Director", "technical_complexity_level": "High", "decarbonization_relevance": "High", "notes": "project planning development transition net zero infrastructure capital"})
    assert 0 <= result["meso_fit_score"] <= 100


def test_priority_tiers() -> None:
    """Tier boundaries exactly match the published rubric."""
    assert assign_priority_tier(80) == "A"
    assert assign_priority_tier(65) == "B"
    assert assign_priority_tier(50) == "C"
    assert assign_priority_tier(49) == "Monitor"


def test_missing_fields_stay_conservative() -> None:
    """A bare account name cannot become a high-priority opportunity."""
    assert score_account({"account_name": "Unknown"})["meso_fit_score"] < 50
