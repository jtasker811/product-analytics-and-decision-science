import sqlite3
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from run_case import ROOT, analyze, simulate


class Case(unittest.TestCase):
    def test_full_run(self):
        db = sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        simulate(db)
        results = analyze(db)
        self.assertAlmostEqual(results['paid'][2], 0.002008)
        self.assertLess(results['margin'][4], -0.20)
        self.assertLess(results['closed'][3], 0.0005)
        self.assertGreater(results['closed'][4], 0.0005)

    def test_join_and_coverage(self):
        db = sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        db.executescript("""
            CREATE TABLE assignment(customer_id, stratum, arm, signup, refund, closed, margin);
            INSERT INTO assignment VALUES (1,0,1,1,1,0,0),(2,0,0,0,0,0,0);
            CREATE TABLE billing(customer_id, start_day, end_day, status);
            INSERT INTO billing VALUES (1,60,90,'settled'),(1,90,120,'refunded');
            CREATE TABLE support(customer_id, case_id, day);
            INSERT INTO support VALUES (1,1,10),(1,2,20),(1,2,20),(1,3,91);
        """)
        rows = sorted(db.execute((ROOT / 'sql/customer_outcomes.sql').read_text()))
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0][4:7], (0, 0, 0))
        self.assertEqual(rows[1][4:7], (0, 0, 2))
