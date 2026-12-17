# Accounts Payable Process Improvement & ERP Implementation Simulation

**Bayou Supply · June 2026 close · Business analysis, accounting and IT audit**

A supplier bills for 40 units. Receiving records 32. Should AP pay $600, record $480, or do nothing? This case walks one small purchasing cycle from purchase order to payment and month-end close. All companies, actors, transactions and scenarios are fictional.

[Walk through the case](docs/learn.md) · [Business requirements and rollout](docs/design.md) · [Control tests and findings](docs/controls.md) · [Review the journal](outputs/journal.csv)

![Invoice decisions and reconciled June balances](docs/dashboard.png)

## Reproduce the case

Download the repository as a ZIP and extract it. Open **outputs/review.html** in a browser to explore the saved results offline. GitHub displays the HTML source. To rebuild, run these commands from the extracted folder with Python 3.10+ and SQLite 3.25+.

```sh
python3 run.py
python3 -m unittest -v
```

No packages, server, credentials or live ERP connection are needed. The script reads seven CSV files into an in-memory SQLite database, applies [matching and approval rules](controls.sql), then rebuilds [the output files](outputs) from scratch. Input and output money fields use integer cents. The dashboard displays US dollars. Use synthetic data only.

## What happened

| June 30 close, cumulative from April | USD |
|---|---:|
| Eight matched invoices posted to AP | 11,070 |
| Less two released payments | (4,400) |
| Six open invoices in both the ledger and aging | 6,670 |
| Additional received supplies awaiting matching | 4,980 |
| Total unpaid obligations in the simulation | 11,650 |

Four invoices need review before posting. Four more have posted but cannot be paid. Two are ready, including one 50 days overdue. Two have been paid. Five of seven payment attempts were blocked. Repeated attempts make the requested amount unsuitable as a measure of savings.

**Decision for the controller.** Review overdue I07 first, route I02 to a higher authorized approver, and obtain receiving evidence for P03. Keep the payment restrictions in place while resolving the exceptions.

## Boundaries

This is an executable prototype and proposed implementation plan. It models one expense line and one invoice per PO, full payments, approved orders, net 30 terms, zero opening balances, immediate consumption of supplies, and no taxes, returns or FX. Bank settlement, production access, live stakeholder sign-off and actual ERP deployment are outside the exercise. The input files are trusted case fixtures. See [control limitations](docs/controls.md) before adapting the logic.
