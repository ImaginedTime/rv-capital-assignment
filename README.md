# RV Capital – Risk Analyst assignment

Curve construction from annual par swap rates (FIC curve). The full worked answers are in
`SOLUTION.md`. The code is only there to check the hand calculations.

Files

- `curve.py`: bootstrap, df ↔ forward conversions, the M matrix and a small discount curve
  with log-linear interpolation. It works for any number of annual tenors, not only these 5.
- `main.py`: runs Q1–Q3 on the numbers from the assignment
- `test_curve.py`: a few sanity tests (par swaps reprice, M·s = f, flat curve, etc.)

Only needs numpy.

```
pip install -r requirements.txt
python3 main.py                        # curve, M, and a PV table across 2028
python3 main.py --birthday 2028-07-15  # PV for a specific date
python3 -m unittest test_curve
```
