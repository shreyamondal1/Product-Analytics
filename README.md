# Product Analytics | Personal Finance App

An end-to-end product analytics project using synthetically generated event data for a personal finance management application. The project demonstrates how user behaviour can be tracked, analysed, and translated into actionable product insights.

## Project Files

| File | Description |
|---|---|
| `01_event_spec.pdf` | Event tracking specification defining the event taxonomy, common properties, and event-specific properties across the user journey. |
| `02_data_script.py` | Python script to generate synthetic user activity to simulate product events. |
| `03_event_log.csv` | Generated event-level dataset containing 6,486 records across acquisition, onboarding, product adoption, engagement and app performance. |
| `04_analysis.xlsx` | Excel-based analysis covering acquisition, activation, adoption, engagement, retention, and conversion KPIs/metrics. |
| `05_notebook.ipynb` | SQL-based data exploration and analysis using JupySQL and DuckDB, including funnels, conversion, activation, retention, and weekly user activity. |
| `06_report.pdf` | Product analysis report highlighting key metrics, behavioural interpretations, product implications, and recommended actions. |

## Key Areas of Analysis

- **Acquisition:** Signup sources and account creation.
- **Activation:** Onboarding completion and first meaningful actions.
- **Adoption:** Jar creation and tracker usage.
- **Engagement:** Sessions, events, and user activity.
- **Conversion:** Signup-to-first-jar creation and signup-to-first-entry completion.
- **Retention:** Returning users and D1, D7, D30 retention.

## Tools & Technologies

Python · Pandas · Excel · SQL · DuckDB · JupySQL

## Data Disclaimer

All user and event data are synthetically generated for demonstration purposes. Metrics and observations are illustrative and do not represent actual application performance.