"""Evidence-aware OpenAI account analysis and concise Markdown brief generation."""

from __future__ import annotations

import json
import pandas as pd

from src.config import load_settings
from src.models import AccountIntelligence
from src.utils import value_or_empty

SYSTEM_PROMPT = """You are a commercialization analyst supporting go-to-market for MESO-style techno-economic energy optimization software. Do not invent specific project facts, stakeholder names, dates, or partnerships. Infer only cautious commercial hypotheses from supplied data. If evidence is limited, explicitly say validation is required. Keep output concise and useful for sales pipeline prioritization."""


def analyze_account(account: dict, research_notes: str | None = None) -> AccountIntelligence:
    """Request one validated structured account analysis from OpenAI."""
    settings = load_settings()
    if not settings.openai_api_key:
        raise ValueError("OPENAI_API_KEY is missing. Add it to .env before running analysis.")
    # Local import lets Places discovery and deterministic scoring run without OpenAI installed.
    from openai import OpenAI
    prompt = f"Analyze this account for MESO commercialization fit.\n\nAccount data:\n{json.dumps(account, default=str)}\n\nManual research notes:\n{research_notes or 'No manual notes provided. Validation required.'}"
    client = OpenAI(api_key=settings.openai_api_key)
    response = client.beta.chat.completions.parse(
        model=settings.openai_model,
        messages=[{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": prompt}],
        response_format=AccountIntelligence,
    )
    result = response.choices[0].message.parsed
    if result is None:
        raise ValueError("OpenAI returned no structured account analysis. Try again.")
    return result


def analyze_accounts_batch(accounts_df: pd.DataFrame) -> pd.DataFrame:
    """Enrich up to the configured account cap without discarding unanalysed real accounts."""
    limit = load_settings().max_openai_accounts_per_run
    enriched = accounts_df.copy()
    # The cap limits API cost; rows after the cap remain in the account database for later review.
    for index, account in enriched.head(limit).to_dict("index").items():
        intelligence = analyze_account(account).model_dump()
        for field, value in intelligence.items():
            enriched.loc[index, field] = value
    return enriched


def generate_account_brief(account_row: dict) -> str:
    """Render a sales-ready brief with guarded language for incomplete evidence."""
    def get(key: str) -> str:
        return value_or_empty(account_row.get(key)) or "Validation required based on available account data."
    buyers = get("likely_buyer_titles").replace(";", "\n- ").replace(",", "\n- ")
    questions = get("discovery_questions").replace(";", "\n2. ").replace("|", "\n2. ")
    return f"""# Account Brief: {get('account_name')}

## Segment
{get('segment')}

## Priority
Score: {get('meso_fit_score')}
Tier: {get('priority_tier')}

## Why this account matters
{get('priority_reason')}

## Likely MESO fit
{get('meso_use_case')}

## Business pain
{get('business_pain')}

## Possible buying committee
- {buyers}

## Suggested discovery questions
1. {questions}

## Outreach angle
{get('outreach_angle')}

## Recommended next action
{get('recommended_next_action')}

## Evidence limitations
{get('evidence_limitations')}
"""


def generate_outreach_message(account_row: dict) -> str:
    """Draft a careful message for human review; it avoids claiming unknown account facts."""
    name = value_or_empty(account_row.get("account_name"))
    return f"""Subject: Energy scenario planning for {name}

Hi [Name],

Based on publicly available account information, {name} may operate in an energy context where cost, emissions, reliability, and infrastructure trade-offs matter. MESO supports techno-economic evaluation of renewable and hybrid energy-system options.

Would it be useful to compare how your team currently evaluates those scenarios?

Best,
[Name]"""
