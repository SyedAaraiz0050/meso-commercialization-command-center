# Methodology

## Discovery

Google Places Text Search is used only to discover organizations by commercial segment and geography. It is appropriate for finding account candidates, not for proving a project, buyer, or procurement opportunity. Raw API results are preserved separately from deduplicated account records.

## CRM-lite workflow

Google Sheets is the editable working database for a non-technical commercialization team. SQLite mirrors pipeline output locally so the Streamlit dashboard can run without a cloud connection after data has been produced.

## Structured analysis

OpenAI receives only available account fields and optional manually entered notes. Pydantic structured output requires concise fields such as use case, buyer titles, questions, and evidence limitations. Prompts prohibit invented facts; weak evidence must result in a validation warning.

## Scoring

The score combines deterministic signals and conservative classifications. Each category is capped, totals never exceed 100, and missing evidence limits evidence-quality points. Priority A is intentionally difficult to reach.

## Manual validation and ethics

Before outreach, validate organization relevance, project context, and public evidence. Do not scrape restricted sources, collect private contact data, or represent hypotheses as facts. Humans approve all outreach.
