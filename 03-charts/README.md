# Tableau dashboard

Open [Board Dashboard.twbx](Board%20Dashboard.twbx) in Tableau Public or Desktop. The package contains an aggregate extract and is intended for local use. No publishing is required.

The dashboard includes visitor, purchaser and conversion KPIs, stage counts, drop-off rates and purchase conversion by channel. The reporting window is 30 Dec 2025–3 Feb 2026. The KPI cards, headline and reporting period are fixed annotations and should be reviewed when the data changes. Charts use the aggregate extract. Channel ordering is a saved sort and should be reviewed after refresh.

## Data and definitions

[funnel_metrics.csv](funnel_metrics.csv) contains aggregate SQL results. Regenerate it from the project root with `python 03-charts/export_tableau.py`. The source CSV remains unchanged and excluded from Git.

Stages count unique users in strictly increasing timestamp order. Channel attribution uses the first page view. Conversion is purchasers divided by page-view users. Drop-off is the number lost divided by the preceding stage's count. The first stage has no preceding stage.

The packaged extract is a snapshot. Refresh or reconnect to the aggregate CSV in Tableau after regenerating it. The workbook uses a relative connection path to avoid exposing a personal directory. If Tableau prompts for the source, select the `funnel_metrics.csv` beside the workbook.
