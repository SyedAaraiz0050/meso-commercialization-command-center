# MESO Commercialization Command Center

**A working commercialization intelligence workflow for discovering, prioritizing, briefing, and tracking target accounts for MESO-style energy optimization software.**

This project demonstrates the commercial operating system around a technical product: finding relevant organizations, turning discovery data into structured account records, prioritizing accounts with a transparent rubric, and managing outreach in a lightweight pipeline.

> This project does **not** replicate MESO's proprietary modelling engine. It supports commercialization work around energy-system planning software; it does not perform energy dispatch, simulation, or optimization.

## Live project snapshot

The repository includes a small, working snapshot of publicly discoverable organizations retrieved through Google Places API. After installation, the dashboard opens with real account records, score results, and seeded `Identified` pipeline entries; no API key is required just to view the snapshot.

The records are **commercial discovery candidates**, not verified customers, active projects, or confirmed opportunities. Scores and commercial hypotheses are deliberately conservative and require human validation before outreach.

## What it demonstrates

- Account discovery by target segment and region with Google Places API (New).
- Normalization and deduplication of organization records.
- Evidence-aware commercial analysis through OpenAI structured output.
- A transparent 100-point MESO-fit scoring rubric.
- A local CRM-style pipeline that preserves stage, stakeholder, activity, and notes.
- A Streamlit dashboard for account exploration, prioritization, segment analysis, pipeline management, and account briefs.

## Dashboard

| View | Purpose |
| --- | --- |
| Executive Overview | Account totals, priority distribution, and segment performance |
| Account Explorer | Filter and inspect discovered organizations and source websites |
| Priority Accounts | Focus commercial research on the strongest current candidates |
| Segment Analysis | Compare volume and average score across target segments |
| Pipeline Tracker | Update stages, stakeholders, next actions, and notes locally |
| Account Brief Viewer | Review a concise, evidence-limited account brief |

## Quick start

### 1. Clone and enter the project

```bash
git clone https://github.com/SyedAaraiz0050/meso-commercialization-command-center.git
cd meso-commercialization-command-center
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

macOS/Linux:

```bash
source .venv/bin/activate
```

### 3. Install dependencies and run the dashboard

```bash
pip install -r requirements.txt
streamlit run dashboard/app.py
```

The included local database opens the dashboard with the public discovery snapshot. No configuration is needed for this viewing mode.

## Run the workflow with your own API credentials

Copy the environment template and add only the keys required for the step you want to run:

```bash
cp .env.example .env
```

On Windows PowerShell, use:

```powershell
Copy-Item .env.example .env
```

Then use the explicit pipeline commands below. Each command makes its scope clear so API costs remain controlled.

```bash
python -m src.pipeline --discover      # Google Places discovery
python -m src.pipeline --analyze       # OpenAI account enrichment
python -m src.pipeline --score         # Deterministic scoring and pipeline seeding
python -m src.pipeline --sync-sheets   # Optional Google Sheets sync
python -m src.pipeline --all           # Full configured workflow
```

See [API setup](docs/api_setup.md) for Google Places, OpenAI, and Google Sheets configuration. Never commit `.env`, service-account credentials, or API files.

## How the system works

```text
Google Places API
    -> discover public organizations by segment and region
Python + Pandas
    -> normalize, deduplicate, and preserve source fields
OpenAI API (optional)
    -> generate cautious, structured commercial intelligence
Transparent scoring engine
    -> assign score, tier, and a defensible reason for priority
SQLite / Google Sheets
    -> maintain a CRM-style account and activity pipeline
Streamlit
    -> make commercial decisions visible and editable
```

## Scoring approach

The MESO-fit score totals 100 points across energy-system complexity, planning need, renewable or storage relevance, emissions pressure, infrastructure risk, regional and sector fit, stakeholder accessibility, evidence quality, and near-term triggers.

| Tier | Score | Meaning |
| --- | ---: | --- |
| A | 80-100 | Strong apparent fit; prioritize manual validation |
| B | 65-79 | Promising candidate; research and qualify |
| C | 50-64 | Possible fit; monitor or validate selectively |
| Monitor | Below 50 | Limited current evidence or weak apparent fit |

The scorer does not treat missing information as positive evidence. Full detail is available in the [scoring rubric](docs/scoring_rubric.md).

## Repository structure

```text
src/          API clients, scoring engine, database helpers, and pipeline CLI
dashboard/    Streamlit application and reusable display components
data/         Public discovery snapshot and local dashboard database
briefs/       Account brief template and generated brief output
outreach/     Discovery questions and editable outreach templates
docs/         Methodology, scoring rubric, and API setup guide
tests/        Automated tests for models, deduplication, scoring, and pipeline seeding
```

## Quality checks

```bash
python -m pytest
```

The project includes coverage for duplicate removal, data models, score boundaries, and automatic CRM pipeline seeding.

## Data and ethical-use notes

- Account records in the included snapshot originate from public Google Places discovery results.
- Inclusion does not imply an organization is a customer, partner, or active MESO opportunity.
- OpenAI output must be reviewed as commercial hypothesis, not accepted as factual research.
- The workflow does not scrape LinkedIn, websites, or private contact information.
- API keys, service-account files, local `.env` settings, and private exports are excluded from version control.

## Documentation

- [Methodology](docs/methodology.md)
- [Scoring rubric](docs/scoring_rubric.md)
- [API setup](docs/api_setup.md)
- [Outreach templates](outreach/outreach_templates.md)

## Future improvements

- Add a review queue for validating discovery candidates before outreach.
- Preserve and merge manually maintained Google Sheets fields during synchronization.
- Add pipeline performance reporting by stage and next-action date.
- Add controlled screenshots or a short walkthrough video for portfolio viewers.
