import unittest
import pandas as pd
from src.day2 import rates, recovery_length, episodes
from src.national import moments


class Analysis(unittest.TestCase):
    def test_population(self):
        result = rates(pd.DataFrame(dict(scheduled=[10,1],cancelled=[2,1],observed=[8,0],delayed=[1,0])))
        self.assertEqual(result.cancel_pct.iloc[0],20)
        self.assertEqual(result.delay_pct.iloc[0],12.5)
        self.assertTrue(pd.isna(result.delay_pct.iloc[1]))

    def test_signed_median(self):
        self.assertEqual(moments(pd.Series([2,1,1],index=[-5,1,21])),(3,-2))
        self.assertEqual(moments(pd.Series([2,1],index=[-3,9])),(1,-3))

    def test_two_days(self):
        frame = pd.DataFrame(dict(delay_pct=[22,23,21,22],cancel_pct=[1,1,2,3],
                                  normal_delay=20,normal_cancel=1),index=pd.date_range('2023-02-01',periods=4))
        self.assertEqual(recovery_length(frame,2),3)
        self.assertIsNone(recovery_length(frame.iloc[[0,2]],2))
        self.assertIsNone(recovery_length(frame,1))

    def test_episodes(self):
        w = pd.DataFrame(dict(snow_mm=[20,5,0,24]),index=pd.date_range('2023-02-01',periods=4))
        self.assertEqual(list(episodes(w)),[(w.index[0],w.index[1],25)])
