"""Central configuration keeps secrets and operational limits out of application code."""

from dataclasses import dataclass
from pathlib import Path
import os

from dotenv import load_dotenv

# Each search keyword is combined with a region by the Places integration.
TARGET_SEGMENTS = {
    "Ports / Offshore Wind": ["port authority", "marine terminal", "offshore wind port", "ocean technology company"],
    "Green Hydrogen / Fuels": ["hydrogen company", "green fuels company", "ammonia project company", "renewable fuels company"],
    "Energy Consulting / Engineering": ["energy consulting firm", "renewable energy consultant", "engineering consulting energy", "environmental consulting energy"],
    "Remote / Hybrid Energy": ["microgrid company", "remote energy systems", "battery energy storage company", "renewable energy developer"],
    "Offshore / Upstream Energy": ["offshore energy company", "oil and gas engineering", "offshore electrification", "energy transition company"],
}

TARGET_REGIONS = ["St. John's NL", "Newfoundland and Labrador", "Nova Scotia", "New Brunswick", "Prince Edward Island", "Atlantic Canada", "Canada"]

# Category caps deliberately total 100 so scoring stays easy to audit.
SCORING_MAXIMUMS = {
    "energy_system_complexity_score": 20, "early_stage_planning_score": 15,
    "renewable_hybrid_storage_score": 15, "emissions_pressure_score": 15,
    "capital_planning_score": 10, "angler_fit_score": 10,
    "stakeholder_accessibility_score": 5, "evidence_quality_score": 5,
    "near_term_trigger_score": 5,
}


def get_project_root() -> Path:
    """Find the repository folder even when the command is run from another directory."""
    return Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class Settings:
    """Values loaded from `.env`; blank keys make API stages fail clearly and safely."""
    openai_api_key: str
    openai_model: str
    google_places_api_key: str
    google_sheet_id: str
    google_service_account_file: str
    sqlite_db_path: Path
    max_places_queries_per_run: int
    max_results_per_query: int
    max_openai_accounts_per_run: int


def load_settings() -> Settings:
    """Read local environment values and convert limits and paths to usable types."""
    load_dotenv(get_project_root() / ".env")
    root = get_project_root()
    return Settings(
        openai_api_key=os.getenv("OPENAI_API_KEY", ""),
        openai_model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
        google_places_api_key=os.getenv("GOOGLE_PLACES_API_KEY", ""),
        google_sheet_id=os.getenv("GOOGLE_SHEET_ID", ""),
        google_service_account_file=os.getenv("GOOGLE_SERVICE_ACCOUNT_FILE", "credentials/google_service_account.json"),
        sqlite_db_path=root / os.getenv("SQLITE_DB_PATH", "data/meso_command_center.db"),
        max_places_queries_per_run=int(os.getenv("MAX_PLACES_QUERIES_PER_RUN", "25")),
        max_results_per_query=int(os.getenv("MAX_RESULTS_PER_QUERY", "10")),
        max_openai_accounts_per_run=int(os.getenv("MAX_OPENAI_ACCOUNTS_PER_RUN", "25")),
    )
