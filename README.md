# JamAI Base Multi-Project Streamlit App

This repository hosts one Streamlit web app with 3 auditor projects:

- Acoustic Guard PdM Auditor
- TalentStream AI: Multi-Stage Resume Auditor
- SmartLedger AI Auditor

Each project has its own action-table outputs and can map output columns to different JamAI models:

- `ELLM Qwen3 VL (30B-A3B)` for vision/multimodal-required outputs
- `ELLM Qwen3 (30B-A3B, 2507)` for text-based outputs

## Project Structure

- `app.py`: main app shell and routing
- `config/projects.py`: all project/action-table definitions
- `services/jamai_client.py`: JamAI API client wrapper
- `components/`: reusable sidebar and action-table UI
- `app_pages/`: page renderer per auditor
- `tests/`: smoke tests for config/client

## Setup

1. Create virtual environment and install dependencies:
   - `pip install -r requirements.txt`
2. Configure environment:
   - copy `.env.example` to `.env`
   - set at least one API key:
     - `JAMAI_API_KEY=...` (global fallback), or
     - per-project keys:
       - `JAMAI_API_KEY_ACOUSTIC=...`
       - `JAMAI_API_KEY_TALENTSTREAM=...`
       - `JAMAI_API_KEY_SMARTLEDGER=...`
   - set project IDs:
     - `JAMAI_PROJECT_ID_ACOUSTIC=...`
     - `JAMAI_PROJECT_ID_TALENTSTREAM=...`
     - `JAMAI_PROJECT_ID_SMARTLEDGER=...`
3. Run Streamlit:
   - `streamlit run app.py`

## Notes on Secrets and GitHub

- Never commit `.env`.
- PAT should live only in local `.env` or deployment secrets.
- If key is exposed, revoke and regenerate immediately.

## Testing

- Run tests with:
  - `pytest`

