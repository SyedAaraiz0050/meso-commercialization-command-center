"""Reusable Streamlit display helpers that keep dashboard pages short and clear."""

import pandas as pd
import streamlit as st


def show_empty_state(message: str) -> None:
    """Explain what data is missing and point a new user toward a runnable local command."""
    st.info(f"{message} Run `python -m src.pipeline --score` to create the sample dashboard data.")


def account_card(row: pd.Series) -> None:
    """Display one prioritized account while clearly separating hypotheses from confirmed research."""
    st.subheader(f"{row.get('account_name', 'Unnamed account')} — {row.get('priority_tier', 'Monitor')}")
    st.caption(f"Score: {row.get('meso_fit_score', 'N/A')} | Segment: {row.get('segment', row.get('segment_query_used', 'Unclassified'))}")
    st.write("**Likely MESO fit:**", row.get("meso_use_case", "Validation required."))
    st.write("**Business pain hypothesis:**", row.get("business_pain", "Validation required."))
    st.write("**Outreach angle:**", row.get("outreach_angle", "Validate account context before outreach."))
    st.write("**Next action:**", row.get("recommended_next_action", "Conduct manual account research."))
    st.caption(f"Evidence limitations: {row.get('evidence_limitations', 'Only sample or discovery data is available.')}")
