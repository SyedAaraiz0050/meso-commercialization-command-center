"""Tests for duplicate removal rules used after Places discovery."""

import pandas as pd
from src.places_account_search import deduplicate_accounts


def test_duplicate_place_ids_are_removed() -> None:
    """The same Places record returned by multiple queries should appear once."""
    df = pd.DataFrame([{"place_id": "1", "display_name": "Example Port", "website_uri": ""}, {"place_id": "1", "display_name": "Example Port Authority", "website_uri": ""}])
    assert len(deduplicate_accounts(df)) == 1


def test_matching_website_domains_are_removed() -> None:
    """Two IDs pointing to the same organization website should be treated as one account."""
    df = pd.DataFrame([{"place_id": "1", "display_name": "Example Port", "website_uri": "https://example.com"}, {"place_id": "2", "display_name": "Example Port Authority", "website_uri": "https://www.example.com/about"}])
    assert len(deduplicate_accounts(df)) == 1


def test_distinct_accounts_are_preserved() -> None:
    """Different IDs and sites must remain available for commercial review."""
    df = pd.DataFrame([{"place_id": "1", "display_name": "Example Port", "website_uri": "https://port.example"}, {"place_id": "2", "display_name": "Example Wind", "website_uri": "https://wind.example"}])
    assert len(deduplicate_accounts(df)) == 2
