-- Cutoff is inclusive. All currency arithmetic uses integer US cents.
CREATE VIEW received AS
SELECT po, sum(qty) AS units, max(received) AS last_receipt FROM receipts
WHERE received <= '2026-06-30' GROUP BY po;

CREATE VIEW checks AS
SELECT i.*, v.name, i.qty*i.unit_cents AS cents, p.qty AS ordered,
       coalesce(r.units,0) AS delivered, p.unit_cents AS agreed,
       a.approver, a.approved, max(i.issued,r.last_receipt) AS match_day, date(i.issued,'+30 days') AS due,
       CASE
         WHEN row_number() OVER (PARTITION BY i.vendor, norm(i.ref)
                                 ORDER BY i.issued,i.id) > 1 THEN 'Duplicate reference'
         WHEN p.po IS NULL OR p.vendor <> i.vendor THEN 'Invalid order'
         WHEN row_number() OVER (PARTITION BY i.po ORDER BY i.issued,i.id) > 1
              THEN 'Order already claimed'
         WHEN i.qty <> p.qty THEN 'Order quantity'
         WHEN i.qty <> coalesce(r.units,0) THEN 'Receipt quantity'
         WHEN i.unit_cents <> p.unit_cents THEN 'Price variance'
         ELSE 'Matched' END AS match_result,
       CASE
         WHEN v.status IS NOT 'active' THEN 'Vendor blocked'
         WHEN a.approved IS NULL OR a.approved > '2026-06-30'
              OR a.approved < i.issued THEN 'Missing valid approval'
         WHEN a.approver = i.entered_by THEN 'Self approval'
         WHEN coalesce(s.limit_cents,0) < i.qty*i.unit_cents THEN 'Over limit'
         ELSE 'Authorized' END AS authorization
FROM invoices i LEFT JOIN orders p USING(po)
LEFT JOIN vendors v ON v.vendor=i.vendor
LEFT JOIN received r USING(po)
LEFT JOIN approvals a USING(id)
LEFT JOIN roles s ON s.person=a.approver
WHERE i.issued <= '2026-06-30';

CREATE VIEW accruals AS
SELECT p.po, r.units, p.unit_cents, r.units*p.unit_cents AS cents
FROM orders p JOIN received r USING(po)
WHERE NOT EXISTS (SELECT 1 FROM checks c
                  WHERE c.po=p.po AND c.match_result='Matched');
