"""Google Places Text Search integration for discovering potential target organizations."""

from __future__ import annotations

import logging
import pandas as pd
import requests

from src.config import TARGET_REGIONS, TARGET_SEGMENTS, get_project_root, load_settings
from src.models import RawPlaceAccount
from src.utils import normalized_text, website_domain

LOGGER = logging.getLogger(__name__)
PLACES_TEXT_SEARCH_URL = "https://places.googleapis.com/v1/places:searchText"
# A narrow field mask limits both cost and collection to the fields this project needs.
FIELD_MASK = "places.id,places.displayName,places.formattedAddress,places.location,places.businessStatus,places.types,places.websiteUri,places.nationalPhoneNumber,places.googleMapsUri"
# Keeping known headers on an empty export lets later pipeline stages handle a no-result run safely.
RAW_COLUMNS = [
    "place_id", "display_name", "formatted_address", "latitude", "longitude", "business_status",
    "types", "website_uri", "national_phone_number", "google_maps_uri", "search_query_used",
    "region_query_used", "segment_query_used",
]


def build_search_queries(segments: dict, regions: list) -> list[dict]:
    """Pair keywords with regions, interleaving segments for cost-limited representative runs."""
    queries: list[dict] = []
    for region in regions:
        # Cycling one keyword per segment prevents a short run from searching only one segment.
        longest_keyword_list = max(len(keywords) for keywords in segments.values())
        for keyword_index in range(longest_keyword_list):
            for segment, keywords in segments.items():
                if keyword_index < len(keywords):
                    keyword = keywords[keyword_index]
                    queries.append({"query": f"{keyword} {region}", "segment": segment, "region": region})
    return queries


def search_places_text(query: str, api_key: str, max_results: int = 10) -> list[dict]:
    """Request a small Places API result set with timeout and standard HTTP error handling."""
    if not api_key:
        raise ValueError("GOOGLE_PLACES_API_KEY is missing. Add it to .env before running discovery.")
    response = requests.post(
        PLACES_TEXT_SEARCH_URL,
        headers={"X-Goog-Api-Key": api_key, "X-Goog-FieldMask": FIELD_MASK},
        json={"textQuery": query, "maxResultCount": max(1, min(max_results, 20))},
        timeout=30,
    )
    response.raise_for_status()
    return response.json().get("places", [])


def normalize_place_result(result: dict, query_meta: dict) -> dict:
    """Flatten Google's nested JSON into the validated raw-account schema."""
    location = result.get("location", {})
    raw = RawPlaceAccount(
        place_id=result["id"], display_name=result.get("displayName", {}).get("text", "Unknown organization"),
        formatted_address=result.get("formattedAddress"), latitude=location.get("latitude"),
        longitude=location.get("longitude"), business_status=result.get("businessStatus"),
        types=result.get("types", []), website_uri=result.get("websiteUri"),
        national_phone_number=result.get("nationalPhoneNumber"), google_maps_uri=result.get("googleMapsUri"),
        search_query_used=query_meta["query"], region_query_used=query_meta["region"],
        segment_query_used=query_meta["segment"],
    )
    return raw.model_dump()


def deduplicate_accounts(df: pd.DataFrame) -> pd.DataFrame:
    """Remove repeated place IDs, then repeat organizations identified by a domain or name."""
    if df.empty:
        return df.copy()
    cleaned = df.copy()
    cleaned["_normalized_name"] = cleaned["display_name"].map(normalized_text)
    cleaned["_website_domain"] = cleaned.get("website_uri", pd.Series("", index=cleaned.index)).map(website_domain)
    cleaned = cleaned.drop_duplicates(subset=["place_id"], keep="first")
    # A domain is strong evidence of the same organization; names are used only if no domain exists.
    with_domain = cleaned[cleaned["_website_domain"] != ""].drop_duplicates("_website_domain", keep="first")
    without_domain = cleaned[cleaned["_website_domain"] == ""].drop_duplicates("_normalized_name", keep="first")
    return pd.concat([with_domain, without_domain], ignore_index=True).drop(columns=["_normalized_name", "_website_domain"])


def run_places_discovery(max_queries: int = 25) -> pd.DataFrame:
    """Run a budget-limited discovery batch and save both raw and processed CSV exports."""
    settings = load_settings()
    cap = min(max_queries, settings.max_places_queries_per_run)
    # Query generation already interleaves segments, so a small batch remains commercially diverse.
    queries = build_search_queries(TARGET_SEGMENTS, TARGET_REGIONS)[:cap]
    raw_rows: list[dict] = []
    for meta in queries:
        try:
            results = search_places_text(meta["query"], settings.google_places_api_key, settings.max_results_per_query)
            raw_rows.extend(normalize_place_result(item, meta) for item in results)
        except requests.RequestException as error:
            # One quota or request error should not erase successful earlier queries.
            LOGGER.warning("Places query failed for '%s': %s", meta["query"], error)
    data_dir = get_project_root() / "data"
    data_dir.mkdir(exist_ok=True)
    # Supplying the columns prevents an empty CSV from becoming an unreadable blank file.
    raw_df = pd.DataFrame(raw_rows, columns=RAW_COLUMNS)
    raw_df.to_csv(data_dir / "raw_places_accounts.csv", index=False)
    processed_df = deduplicate_accounts(raw_df)
    processed_df.to_csv(data_dir / "processed_accounts.csv", index=False)
    return processed_df
