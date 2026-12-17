# Learn the case by tracing one invoice

**Start with a prediction.** A vendor bills for 40 units at $15 each. The warehouse signed for 32. A manager approved the bill. How much should Treasury release, how much expense belongs in June, and what evidence would change your answer?

## 1. Follow the documents

Open the CSV files as text or import them into Excel. Money is stored in cents, so 1500 represents $15.00.

| Document | Record | Question it answers |
|---|---|---|
| [Purchase order](../data/orders.csv) | P03 | What did the buyer authorize? 40 units at $15. |
| [Receipt](../data/receipts.csv) | R03 | What arrived? 32 units by June 30. |
| [Invoice](../data/invoices.csv) | I03 | What does the vendor claim? $600. |
| [Approval](../data/approvals.csv) | I03 | Did a manager approve? Bea did on June 7. |
| [Payment request](../outputs/payments.csv) | T04 | Did cash move? No. The June 8 request failed the receipt check. |

Comparing order, receipt and invoice is a **three-way match**. This pilot requires an exact match. The supervisor's approval cannot replace receiving evidence. Ask receiving for the remaining eight units or request a corrected bill. Other systems may allow partial settlement.

## 2. Explain the accounting

The case expenses supplies when received. At close, debit supplies expense $480 and credit accrued receipts $480 for P03. The unsupported $120 is still under investigation. I03 is absent from AP aging because it has no posted invoice.

Compare I02. All 50 units arrived at $50. The $2,500 bill matches, so debit supplies expense and credit AP for $2,500. Bea's $2,000 limit holds the payment. No cash entry occurs. A valid release would debit AP and credit cash.

Rebuild the closing balance yourself from [the journal](../outputs/journal.csv). Sum AP credits, subtract AP debits, and compare with [open items](../outputs/aging.csv). Then total [the accruals](../outputs/accruals.csv) separately. The $1,000 overdue invoice is already in AP.

<details><summary>Check your totals</summary>

$11,070 − $4,400 = $6,670. Receipt accruals are $480 + $3,000 + $1,500 = $4,980. Total obligations are $11,650. The period's supplies expense of $16,050 equals cash paid plus unpaid obligations in this simplified model.

</details>

## 3. Experiment without changing source files

Run `python3 -i run.py` from the project root. At the Python prompt, enter the following lines. Predict what changes before reading the answer.

```python
db = load()
db.execute("INSERT INTO receipts VALUES ('extra','P03','2026-06-28',8)")
trial = simulate(db)
print(reconcile(trial) / 100)
print(trial['accruals'])
print(next(t for t in trial['payments'] if t['request']=='T04'))
```

<details><summary>Why did the balance move?</summary>

AP rises $600 to $7,270. Accruals fall $480 to $4,500. The net change is $120, the value of eight newly received units. T04 still fails because June 8 came before June 28. Submit a fresh request after receipt. This experiment replays the same period from zero, so no prior accrual reversal is required.

</details>

Try this independently in the same Python session.

```python
db = load()
db.execute("UPDATE approvals SET approver='Chen' WHERE id='I02'")
trial = simulate(db)
print(reconcile(trial) / 100)
print(next(t for t in trial['payments'] if t['request']=='T03'))
```

<details><summary>Check your prediction</summary>

Chen's approval covers $2,500. Drew's subsequent request succeeds, so AP falls to $4,170. Expense does not change. This edits a hypothetical scenario. In practice retain the original approval and record a new one with its actual timestamp.

</details>

Use `exit()` to discard the in-memory changes.

## 4. Present it in an interview

- **Business analyst.** Draw the current and proposed workflows. Explain the strict matching tradeoff. Write an acceptance test for a partially delivered order and link it to B2.
- **Accountant.** Compare I03 and I02 and explain why the credit accounts differ. Reconcile aging and explain why accruals are excluded.
- **IT auditor.** Trace T06 and T07 to the approver and releaser. Explain why the rejection demonstrates a control and why one passing example cannot prove sustained effectiveness.

**Your own contribution to practice:** Choose D1 or D2 in the [issue register](controls.md). Write the expected behavior, add a failing test, then change the rule and rerun all tests. Save the before and after results. Describe this as an AI-assisted simulation and distinguish your own testing and decisions from generated work and live client experience.
