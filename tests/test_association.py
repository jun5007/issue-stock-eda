import unittest
import numpy as np
import pandas as pd
from scripts.check_association import residual, associations, bootstrap

class AssociationTests(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(42)
        self.frame = pd.DataFrame({
            "date": np.repeat(pd.date_range("2025-01-01",periods=12),3),
            "종목":list("ABC")*12,
            **{c:rng.normal(size=36) for c in ("이슈강도","거래량_log","거래량_log_next","등락률_next")}
        })

    def test_constant_control_removes_intercept_only(self):
        np.testing.assert_allclose(residual([2,4,6],[1,1,1]),[-2,0,2])

    def test_bootstrap_reproducible_for_sorted_or_shuffled_dates(self):
        a = bootstrap(self.frame,repeats=20,block=3)
        b = bootstrap(self.frame.sample(frac=1,random_state=3),repeats=20,block=3)
        pd.testing.assert_frame_equal(a,b,atol=1e-12,rtol=1e-12)

    def test_invalid_block_or_duplicate_key_rejected(self):
        for kwargs in ({"block":13},{"block":0},{"repeats":0}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                bootstrap(self.frame,**kwargs)
        with self.assertRaises(ValueError):
            bootstrap(pd.concat([self.frame,self.frame.iloc[[0]]]))

    def test_nonfinite_observations_rejected(self):
        with self.assertRaises(ValueError):
            associations(self.frame.assign(이슈강도=float("inf")))
