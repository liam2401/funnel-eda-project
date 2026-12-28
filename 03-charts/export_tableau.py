"""Export validated SQL aggregates for Tableau without user-level data."""
import argparse
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / '02-funnel-development'))
from funnel import STAGES, load_events
from run_sql import run_sql


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, default=ROOT / 'user_events.csv')
    parser.add_argument('--output', type=Path, default=Path(__file__).with_name('funnel_metrics.csv'))
    args = parser.parse_args()
    rows = run_sql(load_events(args.input))
    fields = ['scope', 'traffic_source', 'stage', 'stage_order', 'users',
              'share_of_first', 'progression', 'dropped_from_previous']
    with args.output.open('w', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            source = row.pop('source')
            writer.writerow(dict(scope='Overall' if source is None else 'Channel',
                                 traffic_source=source or '',
                                 stage_order=STAGES.index(row['stage']) + 1, **row))
    print(f'Wrote {len(rows)} aggregate rows to {args.output}')


if __name__ == '__main__':
    main()
