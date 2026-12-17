# Risk and control matrix and acceptance test plan

Tests use the entire synthetic population plus isolated variations. Automated results are reproducible with `python3 -m unittest -v`. User acceptance testing (UAT) is a separate business-owner activity. The scenarios below are ready for review and have no claimed sign-off.

| Story | Risk and control owner | Test and expected evidence | Automated coverage |
|---|---|---|---|
| B1 | Duplicate liabilities · AP | Compare CP-101 with cp 101. I09 goes to review, I11 from V4 passes. Changing I09's reference still triggers the second-claim check. | test_duplicate, test_second_reference |
| B2 | Unsupported charge · Receiving | I03 has 32 of 40 units. I04 bills $31 against $30. I08 has no June receipt. All three stay out of AP. | test_receipts |
| B3 | Unauthorized payment · Controller | I02 exceeds Bea's limit. I05, I06 and I10 show blocked vendor, self-approval and missing approval. All remain payable. | test_limit, test_approval, test_conflict |
| B4 | Repeat payment or conflicting duties · Treasury | T02 repeats T01. T06 uses the approver. Reject both. T07 pays I12 once. Test late receipt, late approval and unauthorized user separately. | test_release, test_conflict, test_fix, test_approval |
| B5 | Understated expenses · Controller | Accrue P03, P04 and P09. Remove an aging row in memory and confirm the ledger check fails. | test_receipts, test_ledger |
| B6 | Overdue invoices · AP lead | Filter Ready, then inspect aging. Confirm I07 is $1,000 and 50 days late. | test_ledger checks overdue dollars. Verify display manually. |

Evidence files include [invoice checks](../outputs/invoices.csv), [request log](../outputs/payments.csv), [aging](../outputs/aging.csv), [accruals](../outputs/accruals.csv) and [journal](../outputs/journal.csv). For UAT, record the actor, run date, observed result, evidence link, issue ID and retest decision for each row.

## Exception memo for the controller

- **High priority · I06.** Ari entered and approved the $1,200 invoice. The release check stopped T05. AP should revoke the approval and request an independent review. Retest with a qualified approver and verify a distinct releaser. The attempted conflict illustrates a working control.
- **Cutoff · P09.** Receiving logged 25 units at $60 on June 29 without an invoice. The close included $1,500 in accrued receipts. AP should request the invoice and clear or reverse the accrual before recording the subsequent expense.
- **Overdue · I07.** A matched, approved invoice has no request. Ask Treasury to confirm outstanding status against bank records before scheduling payment. Eligibility alone does not ensure timeliness.

## Open design issues and proposed retests

| ID | Limitation and impact | Owner and acceptance test for next iteration |
|---|---|---|
| D1 | Earliest invoice date and ID reserve the PO. A bad first entry may block a legitimate correction. | AP systems team to add a void and replacement link. Void the original and verify only the replacement posts. |
| D2 | One line and one invoice per PO prevent progress billing. | Purchasing to support line allocations. Accept two documented partial bills and reject cumulative overbilling. |
| D3 | Snapshot roles and vendor flags cannot prove historical permissions. | IT to add effective dates and immutable logs. Change a role after release and verify its original decision is preserved. |
| D4 | Both ledger and aging come from the same engine. An omitted input can evade reconciliation. | Controller to compare against an independent source register. Drop a source invoice and require a completeness exception. |

Reference normalization can flag unrelated invoices. A human should inspect source documents before a duplicate is discarded. The prototype reports the first failed match rule and the first failed authorization rule. Recheck after each correction.
