import unittest
from datetime import date

import numpy as np

from curve import (bootstrap_df, build_M, build_M_general, curve_from_par,
                   df_from_forwards, forwards_from_df)

RATES = np.array([4.80, 4.13, 3.73, 3.50, 3.36]) / 100


class CurveTests(unittest.TestCase):

    def test_par_swaps_reprice(self):
        dfs = bootstrap_df(RATES)
        for n in range(1, 6):
            fixed = RATES[n - 1] * dfs[:n].sum()
            floating = 1 - dfs[n - 1]
            self.assertAlmostEqual(fixed, floating, places=12)

    def test_forward_round_trip(self):
        dfs = bootstrap_df(RATES)
        self.assertTrue(np.allclose(df_from_forwards(forwards_from_df(dfs)), dfs))

    def test_M_gives_forwards(self):
        dfs = bootstrap_df(RATES)
        M = build_M(dfs)
        self.assertTrue(np.allclose(M, build_M_general(dfs)))
        self.assertTrue(np.allclose(M @ RATES, forwards_from_df(dfs)))

    def test_flat_curve(self):
        # flat 3% par curve -> every forward is 3%
        dfs = bootstrap_df(np.full(5, 0.03))
        self.assertTrue(np.allclose(forwards_from_df(dfs), 0.03))

    def test_interpolation_hits_pillars(self):
        curve, _, dfs = curve_from_par(date(2026, 11, 20), RATES * 100)
        self.assertAlmostEqual(curve.df(date(2026, 11, 20)), 1.0)
        for d, df in zip(curve.pillar_dates, dfs):
            self.assertAlmostEqual(curve.df(d), df, places=12)
        # in between it has to sit between the neighbours
        mid = curve.df(date(2028, 5, 20))
        self.assertTrue(dfs[1] < mid < dfs[0])


if __name__ == "__main__":
    unittest.main()
