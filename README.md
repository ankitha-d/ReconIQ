# ReconIQ

[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://reconiq-4atzqhjgnyuhfxse8nc7lv.streamlit.app/)

**[Live interactive demo](https://reconiq-4atzqhjgnyuhfxse8nc7lv.streamlit.app/)**

Financial reconciliation and risk analytics MVP. Built for portfolio demonstration and customer discovery.

## Run locally
Python 3.11 recommended.
```bash
python -m venv .venv
# Activate .venv for your operating system
pip install -r requirements.txt
streamlit run app.py
```
## Features
CSV/XLSX ingestion, schema validation, one-to-one invoice/payment matching, duplicate candidates, Isolation Forest anomaly flags, dashboard, session-based exception review and CSV exports. Synthetic demo included.

## Data contract
Invoices: invoice_id, vendor, date, amount. Payments: payment_id, vendor, date, amount, optional reference (invoice ID). Positive amounts in one currency only. Dates ISO YYYY-MM-DD. Matching uses normalized vendor, rounded cents and a configurable date window. Duplicate candidates are held for review; explicit references take priority. Ambiguous matches are not automatically resolved.

## Limitations
Prototype, not accounting or fraud determination software. No authentication, persistent review storage, bank integration, partial payments, currency conversion or multi-tenancy. Anomaly flags are statistical indicators, not proof of fraud. Use synthetic or anonymized data only; do not upload confidential records to a public deployment. Review decisions do not change matching results. No customer or performance claims.

## Tests
```bash
pip install pytest
python -m pytest -q
```
## Deploy
Select app.py in Streamlit Community Cloud. Keep real financial data out of the repository.
