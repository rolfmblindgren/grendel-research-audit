from unittest import TestCase
from src.followup import participant_balance,pairwise_lower_bound
from scipy.stats import f,t

class FollowupTests(TestCase):
    def test_balance(self):
        self.assertTrue(participant_balance(100,90,[4,6])["consistent"])
        self.assertEqual(participant_balance(100,100,[4,6])["difference"],10)
        with self.assertRaises(ValueError):participant_balance(100,90,[-1])
    def test_bound_synthetic(self):
        bound=pairwise_lower_bound("0.700",3,87)
        self.assertGreater(bound,.39)
        self.assertLess(bound,.41)
    def test_rounding_conservative(self):
        p=0.6999;df=78
        exact=2*t.sf(((3-1)*f.isf(p,2,df))**.5,df)
        self.assertLessEqual(pairwise_lower_bound("0.700",3,87),exact)
        self.assertEqual(pairwise_lower_bound("0.000001",3,1)>0,True)
