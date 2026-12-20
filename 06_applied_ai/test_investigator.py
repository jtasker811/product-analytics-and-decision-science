import unittest
from unittest.mock import patch
import numpy as np
from engine import warehouse, explain, anomaly, series, DATES
from guide import route


class Investigation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = warehouse()

    def test_all_views_reconcile(self):
        for m in range(3):
            for d in range(4):
                for w in range(len(DATES)-20,len(DATES)):
                    for lag in (1,4):
                        y,parts,total=explain(self.data,m,d,w,lag)
                        self.assertAlmostEqual(sum(p['mix']+p['within'] for p in parts),y[w]-y[w-lag])
                        self.assertEqual(sum(p['n'][1] for p in parts),total[1])

    def test_pure_mix(self):
        rows=[(w,i,None,None,None,n,n*i,0,0) for w in range(len(DATES))
              for i,n in enumerate((50,50) if w==0 else (75,25))]
        _,parts,_=explain(rows,0,0,1)
        self.assertAlmostEqual(sum(p['mix'] for p in parts),-25)
        self.assertAlmostEqual(sum(p['within'] for p in parts),0)

    def test_pure_rate(self):
        rows=[(w,i,None,None,None,100,10 if w==0 else 20,0,0)
              for w in range(len(DATES)) for i in range(2)]
        _,parts,_=explain(rows,0,0,1)
        self.assertAlmostEqual(sum(p['mix'] for p in parts),0)
        self.assertAlmostEqual(sum(p['within'] for p in parts),10)

    def test_no_future_leakage(self):
        y=series(self.data,0)[0]
        result=anomaly(y,107)
        y[108:]=1000
        self.assertEqual(result,anomaly(y,107))

    def test_known_shocks(self):
        for metric,week in [(0,112),(2,109)]:
            self.assertTrue(anomaly(series(self.data,metric)[0],week)[0])

    def test_empty_group(self):
        with self.assertRaises(ValueError):
            series([],0)

    def test_followup(self):
        self.assertEqual(route('What if customer mix stayed constant?')[0],'mix')
        self.assertEqual(route('Compare iOS and Android')[0],'device')
        self.assertIsNone(route('Forecast next year')[0])
        self.assertIsNone(route('Partner and device')[0])
        with patch('guide.urlopen',side_effect=TimeoutError):
            self.assertIsNone(route('mix','demo')[0])
