# Unit Root & Structural Breakpoint Tests — Info Guide

## The Big Picture: Why Do We Need These Tests?

In time series analysis (especially finance), before you build any model
(ARIMA, regression, forecasting), you MUST answer two questions:

1. **Is my data stationary?** (Unit Root Tests: ADF & KPSS)
2. **Did something fundamentally change midway?** (Breakpoint Tests: Chow & Quandt-Andrews)

These are NOT separate analyses — they form a **sequential workflow** on the SAME dataset.

---

## The Workflow (How They Fit Together)

```
Your Time Series Data (e.g., sales ratio, stock prices, revenue)
        |
        v
  STEP 1: Unit Root Tests (ADF + KPSS)
        |
        |--- Is the series stationary?
        |       YES --> proceed to modeling
        |       NO  --> difference it, or investigate WHY it's non-stationary
        |
        v
  STEP 2: Could non-stationarity be caused by a structural break?
        |
        |--- Do you know WHEN the break happened?
        |       YES --> Chow Test (e.g., "did COVID change the trend?")
        |       NO  --> Quandt-Andrews Test (scan for unknown break)
        |
        v
  STEP 3: If break found, split data at breakpoint and
          re-run unit root tests on each sub-sample
```

---

## Test 1: ADF (Augmented Dickey-Fuller)

### What does it test?
Whether a time series has a **unit root** (i.e., is non-stationary).

### Hypotheses
- **H0 (Null):** The series has a unit root → it is NON-STATIONARY
- **H1 (Alternative):** The series is STATIONARY

### How does it work?
It fits a regression of the form:

    Δyₜ = α + βt + γyₜ₋₁ + δ₁Δyₜ₋₁ + ... + δₚΔyₜ₋ₚ + εₜ

- If γ = 0 → unit root exists (non-stationary)
- If γ < 0 → series reverts to mean (stationary)
- The test statistic is compared to Dickey-Fuller critical values (not normal distribution)

### When to use it?
- Before fitting ARIMA, VAR, or any regression on time series
- To check if you need to difference your data
- On stock prices (usually non-stationary) vs returns (usually stationary)

### How to read the result?
- **p-value < 0.05** → Reject H0 → Series IS stationary
- **p-value > 0.05** → Cannot reject H0 → Series is NON-stationary

### Real-world example
- Stock **prices** → ADF p-value ~ 0.9 (non-stationary, random walk)
- Stock **returns** → ADF p-value ~ 0.0001 (stationary)

---

## Test 2: KPSS (Kwiatkowski-Phillips-Schmidt-Shin)

### What does it test?
The OPPOSITE of ADF — whether a series is stationary around a deterministic trend.

### Hypotheses (REVERSED compared to ADF!)
- **H0 (Null):** The series IS STATIONARY
- **H1 (Alternative):** The series has a unit root → NON-STATIONARY

### How does it work?
It decomposes the series into:

    yₜ = ξt + rₜ + εₜ

where rₜ is a random walk. It tests whether the variance of rₜ is zero
(stationary) or positive (unit root).

### Why use KPSS when we already have ADF?
Because they are **complementary confirmatory tests**:

| ADF Result | KPSS Result | Conclusion |
|------------|-------------|------------|
| Reject H0 (stationary) | Fail to reject H0 (stationary) | **CONFIRMED STATIONARY** |
| Fail to reject H0 (unit root) | Reject H0 (unit root) | **CONFIRMED NON-STATIONARY** |
| Reject H0 (stationary) | Reject H0 (unit root) | CONFLICTING — likely trend-stationary |
| Fail to reject H0 | Fail to reject H0 | CONFLICTING — not enough data / low power |

Using both together gives a much stronger conclusion than either alone.

### How to read the result?
- **p-value < 0.05** → Reject H0 → Series is NON-stationary
- **p-value > 0.05** → Cannot reject H0 → Series IS stationary

---

## Test 3: Chow Test (Known Breakpoint)

### What does it test?
Whether a **known event** caused a structural change in the data's behavior.

### When to use it?
When you KNOW the date of a potential break:
- COVID lockdown (March 2020)
- A policy change or regulation
- A company's management change
- A product launch or recall

### Hypotheses
- **H0:** No structural break — the regression coefficients are the SAME
  before and after the breakpoint
- **H1:** Structural break exists — coefficients DIFFER across sub-periods

### How does it work?

1. **Fit one regression on the FULL sample** → get RSS_full (residual sum of squares)
2. **Split data at the known breakpoint**
3. **Fit separate regressions on each sub-sample** → get RSS₁ and RSS₂
4. **Compare** using an F-test:

```
            (RSS_full - RSS₁ - RSS₂) / k
    F  =  ─────────────────────────────────
            (RSS₁ + RSS₂) / (n - 2k)

    where k = number of parameters, n = total observations
```

If the split regressions fit MUCH better than the full regression,
it means the relationship changed at the breakpoint.

### How to read the result?
- **p-value < 0.05** → Reject H0 → Structural break EXISTS at that date
- **p-value > 0.05** → No evidence of a break at that date

### Real-world example
Testing whether COVID (March 2020) changed the relationship between
a company's marketing spend and sales:
- Before COVID: $1 spend → $5 sales
- After COVID: $1 spend → $3 sales
- Chow test would detect this shift

---

## Test 4: Quandt-Andrews Test (Unknown Breakpoint)

### What does it test?
Whether a structural break exists ANYWHERE in the data, and WHERE it is.

### When to use it?
When you DON'T know if or when a break occurred:
- Did consumer behavior change at some point?
- Was there a regime shift in market volatility?
- Did a competitor's entry change the pricing dynamics?

### Hypotheses
- **H0:** No structural break at ANY point in the sample
- **H1:** A structural break exists at the date with the highest F-statistic

### How does it work?

1. **Trim 15% from each end** of the data (convention — need enough observations
   on both sides to fit regressions)
2. **Compute the Chow F-statistic at EVERY candidate breakpoint** in the
   remaining 70% of the sample
3. **Take the MAXIMUM F-statistic** across all candidates — this is the
   **Supremum F (sup-F)** statistic
4. **Compare to special critical values** (Andrews 1993 / Hansen 1997 tables,
   NOT regular F-distribution, because we're taking the max over many tests)

### How to read the result?
- **sup-F > critical value** → Structural break detected at the date with max F
- **sup-F < critical value** → No significant structural break found

### Critical values (approximate, for k=2 parameters)
| Significance | Critical Value |
|-------------|---------------|
| 10% | ~7.58 |
| 5% | ~9.58 |
| 1% | ~13.96 |

(These depend on the number of parameters k and the trim percentage)

### Why is this different from just running many Chow tests?
If you run 1000 Chow tests at 5% significance, you'd expect 50 false positives
by chance. The Quandt-Andrews critical values are HIGHER than regular F critical
values to account for this multiple testing problem.

---

## How They All Connect: A Complete Example

Suppose you have 5 years of daily **sales-to-assets ratio** data:

### Step 1: Visual inspection
Plot the series. Does it look like it has a trend? Any obvious jumps?

### Step 2: ADF Test
```
ADF statistic: -2.1, p-value: 0.22
→ Cannot reject H0 → Series appears non-stationary
```

### Step 3: KPSS Test
```
KPSS statistic: 1.8, p-value: 0.01
→ Reject H0 → Confirms series is non-stationary
```

Both tests agree: the series is non-stationary. But WHY?
- Is it a genuine unit root (random walk)?
- Or is it stationary with a structural break that LOOKS like non-stationarity?

### Step 4: Quandt-Andrews (we don't know if/when a break happened)
```
Sup-F: 45.2 at 2017-06-15
→ Strong evidence of a structural break!
```

### Step 5: Chow Test (now we know the approximate break date)
```
F-stat at 2017-06-15: 45.2, p-value: 0.0000
→ Confirmed: structural break at 2017-06-15
```

### Step 6: Re-run ADF on each sub-sample
```
Before break (2015-2017): ADF p-value = 0.001 → Stationary!
After break (2017-2020):  ADF p-value = 0.003 → Stationary!
```

**Conclusion:** The series is NOT a unit root — it's stationary within each
regime, but a structural break made the FULL sample appear non-stationary.
This changes how you model it entirely.

---

## Quick Reference

| Test | H0 | Reject means | When to use |
|------|-----|-------------|-------------|
| ADF | Unit root (non-stationary) | Series IS stationary | Always, as first check |
| KPSS | Stationary | Series is NON-stationary | Always, to confirm ADF |
| Chow | No break at known date | Break EXISTS there | When you know the date |
| Quandt-Andrews | No break anywhere | Break found at max-F date | When date is unknown |

## Required Libraries
```python
from statsmodels.tsa.stattools import adfuller, kpss  # ADF & KPSS
import statsmodels.api as sm                           # OLS for Chow
from scipy import stats                                # F-distribution for Chow
# Quandt-Andrews: manual implementation (loop Chow over all candidates)
```
