# Funnel development

Python 3.9+ with no third-party dependencies. From the project root, run

```powershell
python 02-funnel-development/funnel.py
python -m unittest discover -s 02-funnel-development -v
```

Pass a different CSV path as the first argument to the script. JSON is printed to stdout. The default reads the root `user_events.csv` without modifying it. Redirect output to a local file only if needed.

## Definitions

Stages are page view, add to cart, checkout start, payment information and purchase. Each user counts once per stage, after completing all preceding stages at strictly earlier timestamps. Events can span products. Equal timestamps cannot advance the funnel. For tied first page views, event ID in lexical order breaks the attribution tie. Source is taken from the first page view. Users without a page view are excluded.

Share of first divides stage users by page-view users. Progression divides stage users by previous-stage users. Drop-off subtracts stage users from previous-stage users. Undefined rates are null. Source breakdowns use the same definitions within each source.

The loader rejects missing required fields, duplicate event IDs, unknown stages and invalid or timezone-aware timestamps. Amount and product fields are unused. The source CSV is excluded by the root .gitignore. Avoid committing user-level exports.

## Validation

The local dataset yields 5,000, 1,553, 1,103, 899 and 826 users respectively, matching the root board briefing. Tests use synthetic events to cover ordering, repeat events, attribution, invalid input and empty denominators.

## SQL implementation

The funnel calculations are also implemented in [funnel.sql](funnel.sql) using separate SQLite temporary tables and window functions. Run from the project root

```powershell
python 02-funnel-development/run_sql.py
```

The runner validates the CSV, loads events into an in-memory SQLite table and prints aggregate JSON. Pass a CSV path as the first argument to use another file. No database server is required.

The query expects an `events` table with unique text `event_id`, text `user_id`, `event_type`, `traffic_source` and fixed-width ISO `event_time` (YYYY-MM-DDTHH:MM:SS.ffffff). A null source in the result denotes the overall funnel. The query follows the definitions above. Tests compare SQL results with the Python reference for synthetic events and the local dataset when available.

