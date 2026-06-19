# API Setup

## OpenAI

1. Create an API key in your OpenAI project.
2. Add it as `OPENAI_API_KEY` in `.env`.
3. Keep the default model or set `OPENAI_MODEL` to a structured-output capable model available to your account.

## Google Places

1. Create a Google Cloud project and enable Places API (New).
2. Create a restricted API key that permits Places API requests.
3. Add it as `GOOGLE_PLACES_API_KEY` in `.env`.
4. Start with a small `MAX_PLACES_QUERIES_PER_RUN` value to control costs.

## Google Sheets

1. Enable Google Sheets API in the same or another Google Cloud project.
2. Create a service account and download its JSON key into `credentials/google_service_account.json`.
3. Create a Sheet with tabs named `Accounts`, `Pipeline`, `Scoring_Rubric`, `Research_Notes`, `Outreach_Tracker`, and `Dashboard_View`.
4. Share that Sheet with the service-account email as an editor.
5. Put the Sheet ID and relative credential path in `.env`.

Never commit the service-account JSON, `.env`, or any API key.
