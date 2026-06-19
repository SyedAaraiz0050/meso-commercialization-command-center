"""Streamlit dashboard for viewing the local MESO commercialization account pipeline."""

from pathlib import Path
import sys

# Add the repository root so Streamlit can import `src` when launched from dashboard/.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd
import plotly.express as px
import streamlit as st

from dashboard.components import account_card, show_empty_state
from src.config import get_project_root
from src.database import load_dataframe, save_pipeline_updates
from src.openai_account_analyzer import generate_account_brief
from src.pipeline import seed_pipeline_from_scored_accounts

st.set_page_config(page_title="MESO Commercialization Command Center", page_icon="⚡", layout="wide")


def load_accounts() -> pd.DataFrame:
    """Load the newest real scored accounts, with CSV as a fallback before SQLite exists.

    This intentionally does not use Streamlit caching: the local pipeline can refresh discovery
    data while the dashboard is open, and a commercialization user should see the new records
    on the next page refresh rather than an earlier sample-data snapshot.
    """
    cached = load_dataframe("scored_accounts")
    if not cached.empty:
        return cached
    csv_path = get_project_root() / "data" / "scored_accounts.csv"
    return pd.read_csv(csv_path) if csv_path.exists() else pd.DataFrame()


def load_or_seed_pipeline(accounts: pd.DataFrame) -> pd.DataFrame:
    """Return CRM records, creating `Identified` entries for real accounts when needed."""
    pipeline = load_dataframe("pipeline")
    # This repairs databases created before automatic pipeline seeding without touching user edits.
    return seed_pipeline_from_scored_accounts(accounts) if pipeline.empty else pipeline


def show_overview(df: pd.DataFrame) -> None:
    """Summarize the account population and show the three headline decision charts."""
    st.header("Executive Overview")
    a_count = int((df["priority_tier"] == "A").sum()) if "priority_tier" in df else 0
    b_count = int((df["priority_tier"] == "B").sum()) if "priority_tier" in df else 0
    segment = df.get("segment", df.get("segment_query_used", pd.Series(dtype=str)))
    top_segment = segment.value_counts().index[0] if not segment.empty else "Not yet classified"
    for column, label, value in zip(st.columns(4), ["Accounts", "Priority A", "Priority B", "Top segment"], [len(df), a_count, b_count, top_segment]):
        column.metric(label, value)
    left, right = st.columns(2)
    with left:
        st.plotly_chart(px.histogram(df, x="priority_tier", title="Priority tier distribution"), use_container_width=True)
    with right:
        st.plotly_chart(px.bar(df.assign(_segment=segment).groupby("_segment", as_index=False).size(), x="_segment", y="size", title="Accounts by segment"), use_container_width=True)
    if "meso_fit_score" in df:
        averages = df.assign(_segment=segment).groupby("_segment", as_index=False)["meso_fit_score"].mean()
        st.plotly_chart(px.bar(averages, x="_segment", y="meso_fit_score", title="Average score by segment"), use_container_width=True)


def main() -> None:
    """Route the selected page while retaining a useful no-data experience for new users."""
    st.title("MESO Commercialization Command Center")
    st.caption("Live Google Places account discovery, fit scoring, research briefs, and CRM-style pipeline visibility — not an energy simulation tool.")
    accounts = load_accounts()
    if accounts.empty:
        show_empty_state("No scored accounts are available yet.")
        return
    page = st.sidebar.radio("Navigate", ["Executive Overview", "Account Explorer", "Priority A Accounts", "Segment Analysis", "Pipeline Tracker", "Account Brief Viewer"])
    if page == "Executive Overview":
        show_overview(accounts)
    elif page == "Account Explorer":
        st.header("Account Explorer")
        segment_col = "segment" if "segment" in accounts else "segment_query_used"
        selected_segment = st.selectbox("Segment", ["All"] + sorted(accounts[segment_col].dropna().astype(str).unique().tolist()))
        selected_tier = st.selectbox("Priority tier", ["All"] + sorted(accounts["priority_tier"].dropna().astype(str).unique().tolist()))
        search = st.text_input("Search account name")
        view = accounts.copy()
        if selected_segment != "All": view = view[view[segment_col] == selected_segment]
        if selected_tier != "All": view = view[view["priority_tier"] == selected_tier]
        if search: view = view[view["account_name"].str.contains(search, case=False, na=False)]
        columns = [c for c in ["account_name", "website_uri", segment_col, "meso_fit_score", "priority_tier", "recommended_next_action", "outreach_angle"] if c in view]
        st.caption("Source: live Google Places discovery. A record is a prospect candidate, not a confirmed opportunity.")
        st.dataframe(
            view[columns], use_container_width=True, hide_index=True,
            column_config={"website_uri": st.column_config.LinkColumn("Website", display_text="Open website")},
        )
    elif page == "Priority A Accounts":
        st.header("Priority A Accounts")
        priority = accounts[accounts["priority_tier"] == "A"]
        if priority.empty: st.info("No Priority A accounts yet. Review scoring inputs before promoting a prospect.")
        for _, row in priority.sort_values("meso_fit_score", ascending=False).iterrows():
            account_card(row)
            st.divider()
    elif page == "Segment Analysis":
        st.header("Segment Analysis")
        segment_col = "segment" if "segment" in accounts else "segment_query_used"
        st.dataframe(accounts.groupby(segment_col)["meso_fit_score"].agg(["count", "mean", "max"]).round(1), use_container_width=True)
    elif page == "Pipeline Tracker":
        st.header("Pipeline Tracker")
        pipeline = load_or_seed_pipeline(accounts)
        st.caption("Every live discovery account starts as `Identified`. Edit the commercial fields below, then save changes locally.")
        stage_counts = pipeline["pipeline_stage"].value_counts().reset_index(name="accounts")
        st.plotly_chart(px.bar(stage_counts, x="pipeline_stage", y="accounts", title="Pipeline stage distribution"), use_container_width=True)
        editable_columns = [
            "pipeline_stage", "stakeholder_name", "stakeholder_title", "stakeholder_source", "last_touch_date",
            "next_action", "next_action_date", "response_status", "notes",
        ]
        edited = st.data_editor(
            pipeline, use_container_width=True, hide_index=True, key="pipeline_editor",
            disabled=[column for column in pipeline.columns if column not in editable_columns],
            column_config={
                "pipeline_stage": st.column_config.SelectboxColumn(
                    "Pipeline stage",
                    options=["Identified", "Researching", "Brief Complete", "Outreach Drafted", "Contacted", "Responded", "Discovery Scheduled", "Qualified Opportunity", "Monitor", "Not Fit"],
                    required=True,
                ),
                "website_uri": st.column_config.LinkColumn("Website", display_text="Open website"),
            },
        )
        if st.button("Save pipeline changes", type="primary"):
            # Save a timestamp with every dashboard edit so the local CRM has an audit trail.
            edited["updated_at"] = pd.Timestamp.now(tz="UTC").isoformat()
            save_pipeline_updates(edited)
            st.success("Pipeline changes saved locally.")
    else:
        st.header("Account Brief Viewer")
        name = st.selectbox("Choose an account", accounts["account_name"].tolist())
        row = accounts.loc[accounts["account_name"] == name].iloc[0].to_dict()
        st.markdown(generate_account_brief(row))


if __name__ == "__main__":
    main()
