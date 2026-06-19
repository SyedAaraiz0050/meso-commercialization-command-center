"""Tests that important structured output fields are validated by Pydantic."""

import pytest
from pydantic import ValidationError
from src.models import AccountIntelligence, RawPlaceAccount


def test_valid_account_intelligence() -> None:
    """A complete analysis payload creates a trusted structured model."""
    result = AccountIntelligence(account_name="Example", segment="Port", meso_use_case="Compare options", business_pain="Uncertain trade-offs", technical_complexity_level="High", decarbonization_relevance="High", likely_buyer_titles=["Director"], discovery_questions=["What is planned?"], outreach_angle="Discuss scenarios", recommended_next_action="Validate evidence", evidence_limitations="No project evidence", priority_reason="Potential fit")
    assert result.account_name == "Example"


def test_required_place_fields_are_enforced() -> None:
    """Places records without an ID cannot enter the account pipeline."""
    with pytest.raises(ValidationError):
        RawPlaceAccount(display_name="Missing ID", search_query_used="test")
