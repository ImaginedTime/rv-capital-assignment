"""
Runs all three parts of the assignment and prints the numbers.

    python3 main.py --birthday 2028-07-15
"""

import argparse
from datetime import date

import numpy as np

from curve import build_M, build_M_general, curve_from_par, forwards_from_df, df_from_forwards

VAL_DATE = date(2026, 11, 20)
PAR_RATES = [4.80, 4.13, 3.73, 3.50, 3.36]  # in %
NOTIONAL = 1_000_000


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--birthday", help="birthday in 2028, YYYY-MM-DD", default=None)
    p.add_argument("--amount", type=float, default=NOTIONAL)
    args = p.parse_args()

    np.set_printoptions(precision=6, suppress=True, linewidth=120)

    curve, s, dfs = curve_from_par(VAL_DATE, PAR_RATES)
    fwds = forwards_from_df(dfs)

    print("Bootstrapped curve (valuation date %s)" % VAL_DATE)
    print(f"{'tenor':>5} {'date':>12} {'par %':>7} {'df':>10} {'fwd %':>8} {'zero % (ann.)':>14}")
    for k in range(len(s)):
        zero = dfs[k] ** (-1.0 / (k + 1)) - 1
        print(f"{k+1:>4}y {str(curve.pillar_dates[k]):>12} {100*s[k]:7.2f} {dfs[k]:10.6f} "
              f"{100*fwds[k]:8.4f} {100*zero:14.4f}")

    # Q1 check: rebuilding df from the forwards gives the same numbers
    assert np.allclose(df_from_forwards(fwds), dfs)

    # Q2
    M = build_M(dfs)
    assert np.allclose(M, build_M_general(dfs))
    print("\nM (f = M s):")
    print(M)
    print("M @ s =", M @ s)
    print("fwds  =", fwds)

    # Q3
    if args.birthday:
        bday = date.fromisoformat(args.birthday)
        dates = [bday]
    else:
        # birthday not given -> show a table for the 1st and 15th of every month in 2028
        dates = [date(2028, m, d) for m in range(1, 13) for d in (1, 15)]

    print("\nPV of FIC %s received on:" % f"{args.amount:,.0f}")
    for d in dates:
        df = curve.df(d)
        print(f"  {d}  t={curve.yf(d):.4f}y  df={df:.6f}  PV = FIC {args.amount * df:,.2f}")


if __name__ == "__main__":
    main()
