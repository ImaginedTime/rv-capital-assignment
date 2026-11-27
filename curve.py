"""
Simple single-curve bootstrap from annual par swap rates.

Assumptions (also listed in SOLUTION.md):
  - fixed and floating legs both pay annually, accrual fraction = 1 per period
  - one curve is used for both projecting the floating leg and discounting
    (so the floating leg of a par swap is worth 1 - df_n)
  - no spot lag, no business day adjustment, swaps start today
  - between pillars the curve is interpolated log-linearly in the discount
    factor, i.e. the instantaneous forward rate is flat between pillars
  - time for interpolation is measured ACT/365 from the valuation date
"""

from datetime import date
import math

import numpy as np


def df_from_forwards(fwds, tau=1.0):
    """Q1: df_n = prod_{i<n} 1 / (1 + tau * f_i)."""
    dfs = []
    running = 1.0
    for f in fwds:
        running /= (1.0 + tau * f)
        dfs.append(running)
    return np.array(dfs)


def forwards_from_df(dfs, tau=1.0):
    """Inverse of the above: f_{n-1,1} = (df_{n-1} / df_n - 1) / tau."""
    prev = np.concatenate(([1.0], dfs[:-1]))
    return (prev / dfs - 1.0) / tau


def bootstrap_df(par_rates, tau=1.0):
    """
    Par condition for an n-year swap:
        s_n * tau * sum_{i<=n} df_i = 1 - df_n
    solved one tenor at a time:
        df_n = (1 - s_n * tau * A_{n-1}) / (1 + s_n * tau)
    where A_{n-1} is the annuity up to the previous tenor.
    """
    dfs = []
    annuity = 0.0
    for s in par_rates:
        df = (1.0 - s * tau * annuity) / (1.0 + s * tau)
        dfs.append(df)
        annuity += tau * df
    return np.array(dfs)


def build_M(dfs, tau=1.0):
    """
    Q2: matrix M (built only from discount factors) with f = M s.

    Floating leg = fixed leg for every par swap:
        sum_{i<=n} df_i * f_{i-1}  =  s_n * A_n,    A_n = sum_{i<=n} df_i
    Subtracting the (n-1) equation from the n-th one:
        df_n * f_{n-1} = A_n * s_n - A_{n-1} * s_{n-1}
    so M is lower bidiagonal:
        M[n, n]   =  A_n     / df_n
        M[n, n-1] = -A_{n-1} / df_n
    (tau cancels out when it is the same on both legs)
    """
    n = len(dfs)
    annuity = np.cumsum(dfs) * tau
    M = np.zeros((n, n))
    for k in range(n):
        M[k, k] = annuity[k] / (tau * dfs[k])
        if k > 0:
            M[k, k - 1] = -annuity[k - 1] / (tau * dfs[k])
    return M


def build_M_general(dfs, tau=1.0):
    """Same M written as L^-1 D, handy as a cross check of build_M."""
    n = len(dfs)
    L = np.tril(np.tile(dfs, (n, 1))) * tau
    D = np.diag(np.cumsum(dfs) * tau)
    return np.linalg.solve(L, D)


class DiscountCurve:
    def __init__(self, valuation_date, pillar_dates, dfs):
        self.valuation_date = valuation_date
        self.pillar_dates = list(pillar_dates)
        self.dfs = np.asarray(dfs, dtype=float)
        # include t=0, df=1 so the first segment interpolates too
        self._t = np.array([0.0] + [self.yf(d) for d in self.pillar_dates])
        self._log_df = np.concatenate(([0.0], np.log(self.dfs)))

    def yf(self, d):
        return (d - self.valuation_date).days / 365.0

    def df(self, d):
        t = self.yf(d)
        if t < 0:
            raise ValueError("date is before the valuation date")
        if t <= self._t[-1]:
            return math.exp(np.interp(t, self._t, self._log_df))
        # beyond last pillar: keep the last forward flat
        t1, t2 = self._t[-2], self._t[-1]
        slope = (self._log_df[-1] - self._log_df[-2]) / (t2 - t1)
        return math.exp(self._log_df[-1] + slope * (t - t2))

    def pv(self, amount, pay_date):
        return amount * self.df(pay_date)


def add_years(d, n):
    try:
        return d.replace(year=d.year + n)
    except ValueError:  # 29 Feb
        return d.replace(year=d.year + n, day=28)


def curve_from_par(valuation_date, par_rates_pct):
    rates = np.asarray(par_rates_pct, dtype=float) / 100.0
    dfs = bootstrap_df(rates)
    pillars = [add_years(valuation_date, k + 1) for k in range(len(rates))]
    return DiscountCurve(valuation_date, pillars, dfs), rates, dfs


if __name__ == "__main__":
    # quick sanity run with the numbers from the assignment
    c, s, d = curve_from_par(date(2026, 11, 20), [4.80, 4.13, 3.73, 3.50, 3.36])
    print(d)
    print(build_M(d) @ s)
