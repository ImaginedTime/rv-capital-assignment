# Interest Rate Curve Construction – Solution

Notation: f_i stands for f_{i1}, the 1y forward rate from year i to year i+1. τ is the
accrual fraction of one period (τ = 1 for annual periods).

## Assumptions

1. Both legs pay annually. Every period has accrual fraction τ = 1. (30/360 on 20 Nov
   to 20 Nov dates gives exactly this.)
2. Single-curve setup. The same curve projects the floating rate and discounts the
   cash flows. The floating rate fixed at the start of a period equals the 1y forward rate.
3. Swaps start today (20 Nov 2026). There is no spot lag, no business-day adjustment
   and no holiday calendar. Pillar dates are 20 Nov 2027, 2028, …, 2031.
4. Par rates are quoted in percent and get used as decimals (4.80 → 0.0480).
5. Notional is exchanged at neither start nor end. The fixed leg is
   s_n · Σ df_i and the floating leg is Σ f_{i-1} · df_i.
6. To get a discount factor between pillars I interpolate **log-linearly in df**. This
   means the instantaneous forward rate is flat between pillars, and it is the standard
   simple choice. Time for interpolation is ACT/365 from the valuation date.
7. No credit or counterparty risk. The FIC 1m is a certain payment, so it is discounted on
   the swap curve.
8. The payment is made on the birthday itself, even if that is a holiday.

---

## Q1. Discount factors in terms of forward rates

Investing 1 for one year at the forward rate gives 1 + τ f. So

df_{n-1} / df_n = 1 + τ f_{n-1}

which gives

- df_1 = 1 / (1 + f_0)
- df_2 = 1 / [(1 + f_0)(1 + f_1)]
- df_3 = 1 / [(1 + f_0)(1 + f_1)(1 + f_2)]
- df_4 = 1 / [(1 + f_0)(1 + f_1)(1 + f_2)(1 + f_3)]
- df_5 = 1 / [(1 + f_0)(1 + f_1)(1 + f_2)(1 + f_3)(1 + f_4)]

In general **df_n = Π_{i=0}^{n-1} 1/(1 + τ f_i)**.

The reverse direction is f_{n-1} = (df_{n-1}/df_n − 1)/τ, with df_0 = 1.

---

## Q2. Matrix M with f = M s

A par swap has zero value, so for each n:

Floating PV = Fixed PV
Σ_{i=1}^{n} τ f_{i-1} df_i = s_n Σ_{i=1}^{n} τ df_i = s_n A_n

where A_n = τ(df_1 + … + df_n) is the annuity.

(Check: by Q1, τ f_{i-1} df_i = df_{i-1} − df_i. So the floating leg telescopes to
1 − df_n, which gives the usual s_n = (1 − df_n)/A_n.)

In matrix form this is **L f = D s**, where

```
      | df1   0    0    0    0  |           | A1  0   0   0   0  |
      | df1  df2   0    0    0  |           | 0   A2  0   0   0  |
L = τ | df1  df2  df3   0    0  |       D = | 0   0   A3  0   0  |
      | df1  df2  df3  df4   0  |           | 0   0   0   A4  0  |
      | df1  df2  df3  df4  df5 |           | 0   0   0   0   A5 |
```

so **M = L⁻¹ D**.

L is lower triangular, so M can be written out by hand. Subtracting equation (n−1) from
equation n gives

τ df_n f_{n-1} = A_n s_n − A_{n-1} s_{n-1}

so M is lower **bidiagonal**:

```
    | A1/(τdf1)       0              0              0              0          |
    | -A1/(τdf2)   A2/(τdf2)         0              0              0          |
M = |    0        -A2/(τdf3)     A3/(τdf3)          0              0          |
    |    0            0         -A3/(τdf4)      A4/(τdf4)          0          |
    |    0            0              0         -A4/(τdf5)      A5/(τdf5)      |
```

With τ = 1 and A_n = df_1 + … + df_n:
M_{nn} = A_n/df_n and M_{n,n-1} = −A_{n-1}/df_n. All other entries are zero.

(The first row reads f_0 = s_1, which is right because the 1y swap is a single FRA.)

---

## Q3. PV of FIC 1,000,000 paid on my birthday in 2028

### Step 1 – bootstrap the discount factors

Rearranging the par condition s_n A_n = 1 − df_n:

**df_n = (1 − s_n A_{n-1}) / (1 + s_n)**, with A_0 = 0

| n | date | s_n | df_n | A_n | f_{n-1} = df_{n-1}/df_n − 1 |
|---|------|-----|------|-----|-----------------------------|
| 1 | 20-Nov-2027 | 4.80% | 1/1.048 = **0.954198** | 0.954198 | 4.8000% |
| 2 | 20-Nov-2028 | 4.13% | (1 − 0.0413·0.954198)/1.0413 = **0.922493** | 1.876691 | 3.4370% |
| 3 | 20-Nov-2029 | 3.73% | (1 − 0.0373·1.876691)/1.0373 = **0.896558** | 2.773249 | 2.8927% |
| 4 | 20-Nov-2030 | 3.50% | (1 − 0.0350·2.773249)/1.0350 = **0.872402** | 3.645651 | 2.7689% |
| 5 | 20-Nov-2031 | 3.36% | (1 − 0.0336·3.645651)/1.0336 = **0.848980** | 4.494632 | 2.7588% |

Check with M from Q2: M·s = (4.8000, 3.4370, 2.8927, 2.7689, 2.7588)%, which matches the
last column.

The curve is inverted. The 1y rate is high and forwards fall from 4.8% to about 2.76%.

### Step 2 – discount factor on the birthday

Any birthday in 2028 before 20 Nov falls between the 1y and 2y pillars. Log-linear
interpolation gives

df(T) = df_1 · (df_2 / df_1)^w,   w = (T − 20 Nov 2027) / (20 Nov 2028 − 20 Nov 2027)

The denominator is 366 days because 2028 is a leap year. This is the same as earning the
flat forward 3.437% (annual compounding) over the fraction w of the second year:
df(T) = df_1 / (1.03437)^w.

(If the birthday is on or after 20 Nov 2028, interpolate between df_2 and df_3 in the same
way, using the 2y–3y forward of 2.8927%.)

### Step 3 – worked example (replace with your own birthday)

Birthday: **15 July 2028** *(placeholder, put in your real date)*

- Days from 20 Nov 2027 to 15 Jul 2028 = 238, so w = 238/366 = 0.650273
- df = 0.954198 × (0.922493 / 0.954198)^0.650273
     = 0.954198 / 1.03437^0.650273
     = 0.954198 × 0.978265 = **0.933459**
- **PV = 1,000,000 × 0.933459 ≈ FIC 933,459**

To get your own number:

```
python3 main.py --birthday 2028-MM-DD
```

Reference values (FIC 1m):

| Payment date | df | PV (FIC) |
|---|---|---|
| 01-Jan-2028 | 0.950505 | 950,505 |
| 01-Mar-2028 | 0.945254 | 945,254 |
| 01-May-2028 | 0.939946 | 939,946 |
| 01-Jul-2028 | 0.934667 | 934,667 |
| 01-Sep-2028 | 0.929332 | 929,332 |
| 01-Nov-2028 | 0.924112 | 924,112 |
| 01-Dec-2028 | 0.921700 | 921,700 |

So for any birthday in 2028 the answer is between about FIC 919.5k (31 Dec) and FIC 950.5k (1 Jan).

### Note on the interpolation choice

The answer depends on the interpolation method. For 15 Jul 2028:

- log-linear on df: 933,459
- linear on df: 933,581 (+122)
- linear on continuously compounded zero rates: 932,055 (−1,404)

The gap is small next to the notional, but it is real, so the method has to be stated as
an assumption. I use log-linear on df because it keeps forwards positive and piecewise
flat, and it needs nothing beyond the given pillars.
