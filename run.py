"""Replay a fictional April–June purchasing cycle. Python 3.10+, no packages."""
import csv
import json
import re
import sqlite3
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLOSE = '2026-06-30'
SCHEMA = {
    'vendors': 'vendor PRIMARY KEY,name,status',
    'orders': 'po PRIMARY KEY,vendor,qty INTEGER,unit_cents INTEGER',
    'receipts': 'receipt PRIMARY KEY,po,received,qty INTEGER',
    'roles': 'person PRIMARY KEY,limit_cents INTEGER,can_release INTEGER',
    'invoices': 'id PRIMARY KEY,vendor,ref,po,issued,qty INTEGER,unit_cents INTEGER,entered_by',
    'approvals': 'id PRIMARY KEY,approver,approved',
    'payment_requests': 'request PRIMARY KEY,id,requested,releaser'
}


def load():
    db = sqlite3.connect(':memory:')
    db.row_factory = sqlite3.Row
    db.create_function('norm', 1, lambda s: re.sub('[^A-Z0-9]', '', s.upper()))
    for table, fields in SCHEMA.items():
        db.execute(f'CREATE TABLE {table} ({fields})')
        with (ROOT / 'data' / (table + '.csv')).open() as f:
            reader = csv.DictReader(f)
            assert reader.fieldnames == [col.split()[0] for col in fields.split(',')]
            for row in reader:
                for k, v in row.items():
                    if k in ('qty', 'unit_cents') and int(v) <= 0:
                        raise ValueError(f'Invalid {k} in {table}')
                    if k in ('received', 'issued', 'approved', 'requested'):
                        date.fromisoformat(v)
                marks = ','.join('?' for _ in row)
                db.execute(f'INSERT INTO {table} VALUES ({marks})', tuple(row.values()))
    db.executescript((ROOT / 'controls.sql').read_text())
    return db


def simulate(db):
    invoices = {r['id']: dict(r) for r in db.execute('SELECT * FROM checks ORDER BY id')}
    accruals = [dict(r) for r in db.execute('SELECT * FROM accruals ORDER BY po')]
    journal, payments, aging = [], [], []

    def entry(day, source, debit, credit, cents):
        journal.append(dict(day=day, source=source, debit=debit, credit=credit, cents=cents))

    for i in invoices.values():
        if i['match_result'] != 'Matched':
            i['state'] = 'Review'
            continue
        entry(i['match_day'], i['id'], 'Supplies expense', 'AP', i['cents'])
        i['state'] = 'Ready' if i['authorization'] == 'Authorized' else 'Payment hold'

    for r in db.execute("""SELECT t.*,s.can_release FROM payment_requests t
                        LEFT JOIN roles s ON t.releaser=s.person
                        WHERE requested<=? ORDER BY requested,request""", (CLOSE,)):
        i = invoices.get(r['id'])
        if not i or i['issued'] > r['requested']:
            result = 'Invoice unavailable'
        elif i['state'] == 'Paid':
            result = 'Already paid'
        elif i['state'] == 'Review':
            result = i['match_result']
        elif r['requested'] < i['match_day']:
            result = 'Before receipt'
        elif i['state'] == 'Payment hold':
            result = i['authorization']
        elif r['requested'] < i['approved']:
            result = 'Before approval'
        elif r['releaser'] in (i['entered_by'], i['approver']):
            result = 'Conflicting duties'
        elif not r['can_release']:
            result = 'Unauthorized releaser'
        else:
            result = 'Released'
            i['state'] = 'Paid'
            entry(r['requested'], r['request'], 'AP', 'Cash', i['cents'])
        payments.append(dict(r, result=result, cents=i['cents'] if i else 0))

    for a in accruals:
        entry(CLOSE, a['po'], 'Supplies expense', 'Accrued receipts', a['cents'])
    for i in invoices.values():
        if i['state'] in ('Ready', 'Payment hold'):
            days = (date.fromisoformat(CLOSE) - date.fromisoformat(i['due'])).days
            bucket = 'Current' if days <= 0 else '1-30' if days <= 30 else '31-60' if days <= 60 else '61+'
            aging.append(dict(id=i['id'], vendor=i['vendor'], due=i['due'],
                              days_late=max(days, 0), bucket=bucket, cents=i['cents'], state=i['state']))
    journal.sort(key=lambda j: j['day'])
    return dict(invoices=list(invoices.values()), payments=payments,
                accruals=accruals, journal=journal, aging=aging)


def reconcile(out):
    gl = sum(j['cents']*((j['credit']=='AP') - (j['debit']=='AP')) for j in out['journal'])
    sub = sum(a['cents'] for a in out['aging'])
    if gl != sub:
        raise ValueError(f'AP difference in cents: {gl-sub}')
    return gl


if __name__ == '__main__':
    out = simulate(load())
    gl = reconcile(out)
    dest = ROOT / 'outputs'
    dest.mkdir(exist_ok=True)
    for name, rows in out.items():
        with (dest / (name + '.csv')).open('w', newline='') as f:
            if rows:
                w = csv.DictWriter(f, rows[0].keys(), lineterminator='\n')
                w.writeheader()
                w.writerows(rows)
    template = (ROOT / 'dashboard.html').read_text()
    payload = json.dumps(out).replace('<', r'\u003c')
    (dest / 'review.html').write_text(template.replace('/*DATA*/null', payload))
    print(f'AP ledger = aging = ${gl/100:,.2f}. Open outputs/review.html')
