import unittest
from run import load, simulate, reconcile


class Controls(unittest.TestCase):
    def setUp(self):
        self.db = load()
        self.addCleanup(self.db.close)
        self.out = simulate(self.db)
        self.inv = {i['id']: i for i in self.out['invoices']}

    def payment(self, key):
        return next(p['result'] for p in simulate(self.db)['payments'] if p['request'] == key)

    def test_duplicate(self):
        self.assertEqual(self.inv['I09']['match_result'], 'Duplicate reference')
        self.assertEqual(self.inv['I11']['state'], 'Ready')

    def test_second_reference(self):
        self.db.execute("UPDATE invoices SET ref='other' WHERE id='I09'")
        self.assertEqual(simulate(self.db)['invoices'][8]['match_result'], 'Order already claimed')

    def test_receipts(self):
        self.assertEqual(self.payment('T04'), 'Receipt quantity')
        self.assertEqual(self.inv['I08']['delivered'], 0)
        self.assertEqual(self.inv['I04']['match_result'], 'Price variance')
        self.assertEqual({a['po']:a['cents'] for a in self.out['accruals']},
                         {'P03':48000,'P04':300000,'P09':150000})

    def test_fix(self):
        self.db.execute("INSERT INTO receipts VALUES ('extra','P03','2026-06-28',8)")
        out = simulate(self.db)
        self.assertEqual(self.payment('T04'), 'Before receipt')
        self.assertEqual(reconcile(out), 727000)
        self.assertEqual(sum(a['cents'] for a in out['accruals']),450000)

    def test_conflict(self):
        self.assertEqual(self.payment('T05'), 'Self approval')
        self.assertEqual(self.payment('T06'), 'Conflicting duties')
        self.assertEqual(self.payment('T07'), 'Released')

    def test_limit(self):
        self.assertEqual(self.payment('T03'), 'Over limit')
        self.db.execute("UPDATE roles SET limit_cents=250000 WHERE person='Bea'")
        self.assertEqual(self.payment('T03'), 'Released')

    def test_approval(self):
        self.assertEqual(self.inv['I05']['authorization'], 'Vendor blocked')
        self.assertEqual(self.inv['I10']['authorization'], 'Missing valid approval')
        self.db.execute("UPDATE approvals SET approved='2026-06-28' WHERE id='I12'")
        self.assertEqual(self.payment('T07'), 'Before approval')

    def test_release(self):
        self.assertEqual(self.payment('T02'), 'Already paid')
        self.db.execute("UPDATE payment_requests SET releaser='Bea' WHERE request='T07'")
        self.assertEqual(self.payment('T07'), 'Unauthorized releaser')

    def test_ledger(self):
        self.assertEqual(reconcile(self.out), 667000)
        self.assertEqual(sum(a['cents'] for a in self.out['aging'] if a['days_late']>0),100000)
        self.assertEqual(sum(j['cents'] for j in self.out['journal'] if j['credit']=='Cash'),440000)
        self.out['aging'].pop()
        with self.assertRaises(ValueError):
            reconcile(self.out)
