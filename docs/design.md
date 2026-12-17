# From an email queue to an ERP workflow

## Business requirements

Bayou Supply receives emailed invoices. An AP clerk copies them into a spreadsheet, asks a manager for approval and sends a payment list to Treasury. A reply can be mistaken for proof of delivery. At close, unmatched receipts may stay in a warehouse file. The controller wants a complete liability balance and a defensible release decision for each request.

| Stakeholder | Decision | Question to validate before rollout |
|---|---|---|
| Purchasing | Contracted quantity and price | Can suppliers bill in installments? |
| Receiving | Accepted units and receipt date | How are damaged items and reversals captured? |
| AP clerk | Invoice capture and exception follow-up | How are corrected invoice numbers linked? |
| Controller | Approval limits, posting and accruals | Which differences are acceptable? |
| Treasury | Independent payment release | Who provides backup coverage? |

These are discovery questions and proposed rules, with no interviews assumed.

### Current process

```mermaid
flowchart LR
  Mail[Email invoice] --> Key[Copy to spreadsheet] --> Ask[Request approval] --> Pay[Send payment list]
  Dock[Receiving log] --> Close[Manual close review]
  Key --> Close
```

### Proposed process

```mermaid
flowchart TD
  Capture[Capture invoice] --> Match{Unique and matched to PO and receipt?}
  Match -->|No| Queue[AP exception queue]
  Queue --> Evidence[Obtain correction and retest]
  Evidence --> Capture
  Match -->|Yes| Post[Post expense and AP]
  Post --> Gate{Vendor active and valid independent approval?}
  Gate -->|No| Hold[Hold payment and retain AP]
  Gate -->|Yes| Treasury{Independent release and unpaid?}
  Treasury -->|Yes| Pay[Debit AP and credit cash]
  Treasury -->|No| Reject[Record rejected attempt]
  Dock[All received orders at close] --> Unmatched[Identify receipts without matched postings]
  Unmatched --> Accrue[Accrue delivered units at PO price]
```

### Gaps and acceptance criteria

Each story is a proposed backlog item. IDs link to [control tests](controls.md). The correction loop is a manual change to fixture data followed by a replay.

| ID | User story | Acceptance criterion | Priority |
|---|---|---|---|
| B1 | As AP I need a vendor-specific duplicate check to avoid repeat bills. | Ignore case, spaces and punctuation. Flag a repeat within one vendor and allow the same reference for a different vendor. | Must |
| B2 | As receiving lead I need exact matching so unsupported units cannot be paid. | Match vendor, PO quantity, cumulative receipts and price. Route differences to review. | Must |
| B3 | As controller I need to recognize valid obligations while withholding cash. | Retain matched AP when approval is missing, self-approved, above limit or the vendor is blocked. An amount equal to the limit passes. | Must |
| B4 | As Treasury I need a release decision per request. | Require a distinct authorized releaser after receipt and approval and allow one successful release. | Must |
| B5 | As accountant I need cutoff and reconciliation checks. | Exclude July receipts, accrue unmatched June receipts once and flag any AP difference. | Must |
| B6 | As AP supervisor I need to prioritize open items. | Show overdue invoices by net 30 due date and distinguish holds from ready items. | Should |

## Configuration and data migration

- Vendor ID links orders and invoices. PO links receipts and invoices. Invoice ID links approvals and payment requests. Person identifies the approval ceiling and release permission. See [source files](../data).
- Load master data before transactions. Reconcile source counts to 4 vendors, 4 people, 12 orders, 12 receipt rows including July, 12 invoices, 11 approvals and 7 requests. Compare gross submitted invoices to $16,470. Resolve orphan keys and inconsistent dates before loading production data.
- Configure zero tolerance in this pilot. A $1 price change on 100 units routes the full bill for review. A tolerance could reduce workload but needs a cap and monitoring for recurring differences.
- Role limits come from the fixture. Ari can approve another person's bill up to $2,000, Bea up to $2,000 and Chen up to $10,000. Drew can release payments. No person may release a bill they entered or approved.

## Proposed pilot and go-live decision

1. AP and receiving confirm field definitions and exceptions. Obtain owner approval for the one-invoice rule.
2. Load a sandbox copy and validate counts and totals. AP, Treasury and the controller run the acceptance scenarios independently.
3. Compare a parallel close to the existing ledger. Require zero unexplained variance, zero unauthorized releases and owner sign-off on critical cases.
4. If checks fail, freeze releases, preserve request IDs, reconcile already released items, and resume the prior approved workflow without resending payments.
5. Monitor overdue ready invoices and review holds daily. Track first-pass match rate from capture events once event history exists. The current snapshot shows 8 of 12 matched at close and cannot establish improvement over time.

**Recommendation:** continue sandbox testing. Resolve the [open design issues](controls.md) before any production rollout.
