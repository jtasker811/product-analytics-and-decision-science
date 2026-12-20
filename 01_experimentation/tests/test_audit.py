import sqlite3
import sys
import unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from audit import audit


class Allocation(unittest.TestCase):
    @patch('audit.BLOCKS', [1, 1])
    def test_roster(self):
        with sqlite3.connect(':memory:') as db:
            db.execute('CREATE TABLE assignment(customer_id, stratum, arm)')
            db.execute('INSERT INTO assignment VALUES (1,0,0),(2,0,1),(3,1,0),(4,1,1)')
            self.assertEqual(len(audit(db)), 2)
            for change in ['UPDATE assignment SET arm=stratum',
                           'UPDATE assignment SET customer_id=1 WHERE customer_id=2',
                           'DELETE FROM assignment WHERE customer_id=4',
                           'UPDATE assignment SET stratum=1-stratum',
                           'INSERT INTO assignment VALUES (5,1,0)']:
                db.execute('SAVEPOINT clean')
                db.execute(change)
                with self.assertRaises(ValueError):
                    audit(db)
                db.execute('ROLLBACK TO clean')
        db.close()
