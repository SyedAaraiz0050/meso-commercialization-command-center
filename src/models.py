"""Validated data shapes shared by API clients, scoring, and the dashboard."""

from typing import Optional
from pydantic import BaseModel, Field


class RawPlaceAccount(BaseModel):
    """One organization normalized from a Google Places Text Search result."""
    place_id: str
    display_name: str
    formatted_address: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    business_status: Optional[str] = None
    # default_factory prevents models from sharing a mutable list.
    types: list[str] = Field(default_factory=list)
    website_uri: Optional[str] = None
    national_phone_number: Optional[str] = None
    google_maps_uri: Optional[str] = None
    search_query_used: str
    region_query_used: Optional[str] = None
    segment_query_used: Optional[str] = None


class AccountIntelligence(BaseModel):
    """Evidence-aware commercial hypotheses produced by the OpenAI integration."""
    account_name: str
    segment: str
    meso_use_case: str
    business_pain: str
    technical_complexity_level: str = Field(description="Low, Medium, or High")
    decarbonization_relevance: str = Field(description="Low, Medium, or High")
    likely_buyer_titles: list[str]
    discovery_questions: list[str]
    outreach_angle: str
    recommended_next_action: str
    evidence_limitations: str
    priority_reason: str


class ScoredAccount(BaseModel):
    """A transparent, bounded MESO-fit score breakdown."""
    account_name: str
    website_uri: Optional[str] = None
    segment: str
    region: Optional[str] = None
    meso_fit_score: int = Field(ge=0, le=100)
    priority_tier: str
    energy_system_complexity_score: int = Field(ge=0, le=20)
    early_stage_planning_score: int = Field(ge=0, le=15)
    renewable_hybrid_storage_score: int = Field(ge=0, le=15)
    emissions_pressure_score: int = Field(ge=0, le=15)
    capital_planning_score: int = Field(ge=0, le=10)
    angler_fit_score: int = Field(ge=0, le=10)
    stakeholder_accessibility_score: int = Field(ge=0, le=5)
    evidence_quality_score: int = Field(ge=0, le=5)
    near_term_trigger_score: int = Field(ge=0, le=5)
    recommended_next_action: str
