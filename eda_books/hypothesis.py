"""
============================================================
STEP 6: HYPOTHESIS TESTING
============================================================

WHAT IS A HYPOTHESIS TEST?
-----------------------------------------------------------
Imagine you flip a coin 100 times and get 70 heads.
Is the coin UNFAIR? Or was it just LUCK?

Hypothesis testing tells you whether a pattern you see
in data is REAL or just happened by CHANCE.

THE PROCESS:
1. Make a claim (hypothesis)
2. Assume the null (boring) answer is true
3. Look at the data
4. Calculate probability of seeing this data if null is true
5. If probability is very low (< 5%), reject the null

KEY TERMS:
  P-VALUE   : Probability that results happened by chance
              p < 0.05 => Statistically significant
              p > 0.05 => Could be random chance

  H0 (Null) : "Nothing special is happening"
  H1 (Alt.) : "Something IS happening"

============================================================
"""

import pandas as pd
import numpy as np
from scipy import stats
import os

print("=" * 70)
print("STEP 6: HYPOTHESIS TESTING")
print("=" * 70)

# ------------------------------------------------------------------
# SETUP
# ------------------------------------------------------------------

DATA_PATH   = os.path.join('data', 'books_cleaned.csv')
OUTPUT_DIR  = 'output'
REPORT_PATH = os.path.join(OUTPUT_DIR, 'hypothesis_report.txt')

os.makedirs(OUTPUT_DIR, exist_ok=True)

df = pd.read_csv(DATA_PATH)
print(f"\nLoaded {len(df)} books for hypothesis testing.")
print(f"Columns found: {list(df.columns)}\n")

results = []

# ------------------------------------------------------------------
# DERIVE HELPER COLUMNS (if not already present)
# ------------------------------------------------------------------

# title_length: number of characters in the title
if 'title_length' not in df.columns:
    if 'title' in df.columns:
        df['title_length'] = df['title'].astype(str).str.len()
        print("INFO: 'title_length' derived from 'title' column.")
    else:
        df['title_length'] = np.nan
        print("WARNING: 'title' column not found. 'title_length' set to NaN.")

# price_category: Budget / Mid-range / Premium terciles
if 'price_category' not in df.columns:
    if 'price' in df.columns:
        df['price_category'] = pd.qcut(
            df['price'],
            q=3,
            labels=['Budget', 'Mid-range', 'Premium'],
            duplicates='drop'
        )
        print("INFO: 'price_category' derived from 'price' column (terciles).")
    else:
        df['price_category'] = np.nan
        print("WARNING: 'price' column not found. 'price_category' set to NaN.")

print()

# ==================================================================
# HYPOTHESIS TEST 1: Price vs Rating (Pearson Correlation)
# ==================================================================

print("=" * 70)
print("HYPOTHESIS TEST 1: Price vs Rating Relationship")
print("=" * 70)

print("""
QUESTION: Do more expensive books get higher ratings?

H0: There is NO relationship between price and rating.
H1: There IS a relationship between price and rating.

TEST: Pearson Correlation Test
(Measures how strongly two numeric variables are linearly related)
""")

if 'price' in df.columns and 'rating' in df.columns:
    clean = df[['price', 'rating']].dropna()

    if len(clean) >= 3:
        r, p_value = stats.pearsonr(clean['price'], clean['rating'])

        if abs(r) > 0.7:
            strength = "STRONG"
        elif abs(r) > 0.4:
            strength = "MODERATE"
        elif abs(r) > 0.2:
            strength = "WEAK"
        else:
            strength = "VERY WEAK / NONE"

        direction = (
            "positive (both rise together)"
            if r > 0
            else "negative (one rises, other falls)"
        )

        print("RESULTS:")
        print(f"  Correlation coefficient (r) : {r:.4f}")
        print(f"  P-value                     : {p_value:.6f}")
        print(f"  Sample size                 : {len(clean)}")
        print(f"  Relationship strength       : {strength}")
        print(f"  Direction                   : {direction}")
        print()

        print("CONCLUSION:")
        if p_value < 0.05:
            print(f"  Reject H0 (p = {p_value:.6f} < 0.05)")
            print(f"  There IS a statistically significant {strength} {direction}")
            print(f"  relationship between price and rating.")
            verdict = "SIGNIFICANT"
        else:
            print(f"  Fail to reject H0 (p = {p_value:.6f} > 0.05)")
            print(f"  There is NO significant relationship between price and rating.")
            print(f"  Any visible pattern could be due to random chance.")
            verdict = "NOT SIGNIFICANT"

        results.append({
            'Test'     : 'Price vs Rating Correlation',
            'Statistic': f'r = {r:.4f}',
            'P-value'  : p_value,
            'Verdict'  : verdict
        })
    else:
        print("WARNING: Not enough valid rows to run this test (need >= 3). Skipping.")
else:
    print("WARNING: 'price' or 'rating' column not found. Skipping Test 1.")


# ==================================================================
# HYPOTHESIS TEST 2: Price Differences Across Rating Groups (ANOVA)
# ==================================================================

print()
print("=" * 70)
print("HYPOTHESIS TEST 2: Price Differences Across Rating Groups")
print("=" * 70)

print("""
QUESTION: Are average prices different for books with different ratings?

H0: All rating groups have the SAME average price.
H1: At least one rating group has a DIFFERENT average price.

TEST: One-Way ANOVA (Analysis of Variance)
(Compares means across multiple independent groups)
""")

if 'price' in df.columns and 'rating' in df.columns:
    groups       = []
    group_labels = []

    for rating in sorted(df['rating'].dropna().unique()):
        grp = df[df['rating'] == rating]['price'].dropna()
        if len(grp) >= 2:
            groups.append(grp)
            group_labels.append(f"{rating} stars")

    if len(groups) >= 2:
        print("GROUP STATISTICS:")
        for label, grp in zip(group_labels, groups):
            print(
                f"  {label:<12}  n = {len(grp):<5}  "
                f"mean = {grp.mean():.2f}  median = {grp.median():.2f}"
            )

        f_stat, p_value = stats.f_oneway(*groups)

        print()
        print("ANOVA RESULTS:")
        print(f"  F-statistic : {f_stat:.4f}")
        print(f"  P-value     : {p_value:.6f}")
        print()

        print("CONCLUSION:")
        if p_value < 0.05:
            print(f"  Reject H0 (p = {p_value:.6f} < 0.05)")
            print(f"  Prices ARE significantly different across rating groups.")
            avg_prices = [(lbl, grp.mean()) for lbl, grp in zip(group_labels, groups)]
            highest = max(avg_prices, key=lambda x: x[1])
            lowest  = min(avg_prices, key=lambda x: x[1])
            print(f"  Highest average price: {highest[0]}  ({highest[1]:.2f})")
            print(f"  Lowest average price : {lowest[0]}   ({lowest[1]:.2f})")
            verdict = "SIGNIFICANT"
        else:
            print(f"  Fail to reject H0 (p = {p_value:.6f} > 0.05)")
            print(f"  Prices are NOT significantly different across rating groups.")
            verdict = "NOT SIGNIFICANT"

        results.append({
            'Test'     : 'ANOVA: Price across Rating Groups',
            'Statistic': f'F = {f_stat:.4f}',
            'P-value'  : p_value,
            'Verdict'  : verdict
        })
    else:
        print("WARNING: Need at least 2 rating groups with >= 2 observations. Skipping.")
else:
    print("WARNING: Required columns not found. Skipping Test 2.")


# ==================================================================
# HYPOTHESIS TEST 3: Is Average Rating Different from 3.0? (T-Test)
# ==================================================================

print()
print("=" * 70)
print("HYPOTHESIS TEST 3: Are Books Generally Well-Rated?")
print("=" * 70)

print("""
QUESTION: Is the average book rating significantly different
          from 3.0 (the midpoint of a 1-5 scale)?

H0: True average rating = 3.0
H1: True average rating != 3.0

TEST: One-Sample T-Test
(Tests whether a sample mean differs from a known value)
""")

if 'rating' in df.columns:
    rating_data = df['rating'].dropna()

    if len(rating_data) >= 2:
        t_stat, p_value = stats.ttest_1samp(rating_data, 3.0)
        sample_mean     = rating_data.mean()

        print("RESULTS:")
        print(f"  Sample mean        : {sample_mean:.4f}")
        print(f"  Hypothesised mean  : 3.0")
        print(f"  T-statistic        : {t_stat:.4f}")
        print(f"  P-value            : {p_value:.6f}")
        print()

        print("CONCLUSION:")
        if p_value < 0.05:
            print(f"  Reject H0 (p = {p_value:.6f} < 0.05)")
            direction_word = "HIGHER" if sample_mean > 3 else "LOWER"
            sign           = ">" if sample_mean > 3 else "<"
            print(f"  Books are rated significantly {direction_word} than 3.0.")
            print(f"  Mean rating ({sample_mean:.2f}) {sign} 3.0")
            verdict = "SIGNIFICANT"
        else:
            print(f"  Fail to reject H0 (p = {p_value:.6f} > 0.05)")
            print(f"  Average rating is not significantly different from 3.0.")
            verdict = "NOT SIGNIFICANT"

        results.append({
            'Test'     : 'One-Sample T-Test (Rating vs 3.0)',
            'Statistic': f't = {t_stat:.4f}',
            'P-value'  : p_value,
            'Verdict'  : verdict
        })
    else:
        print("WARNING: Not enough data to run this test. Skipping.")
else:
    print("WARNING: 'rating' column not found. Skipping Test 3.")


# ==================================================================
# HYPOTHESIS TEST 4: Rating vs Price Category (Chi-Square)
# ==================================================================

print()
print("=" * 70)
print("HYPOTHESIS TEST 4: Rating Independence from Price Category")
print("=" * 70)

print("""
QUESTION: Is a book's star rating independent of its price category?

H0: Rating and price category are INDEPENDENT (not related).
H1: Rating and price category are DEPENDENT (related).

TEST: Chi-Square Test of Independence
(Tests whether two categorical variables are associated)
""")

if 'rating' in df.columns and 'price_category' in df.columns:
    chi_df = df[['price_category', 'rating']].dropna()

    if len(chi_df) >= 5:
        contingency = pd.crosstab(chi_df['price_category'], chi_df['rating'])

        print("CONTINGENCY TABLE:")
        print(contingency.to_string())
        print()

        chi2, p_value, dof, _ = stats.chi2_contingency(contingency)

        print("CHI-SQUARE RESULTS:")
        print(f"  Chi-square statistic : {chi2:.4f}")
        print(f"  Degrees of freedom   : {dof}")
        print(f"  P-value              : {p_value:.6f}")
        print()

        print("CONCLUSION:")
        if p_value < 0.05:
            print(f"  Reject H0 (p = {p_value:.6f} < 0.05)")
            print(f"  Rating and price category ARE significantly related.")
            print(f"  The price bracket of a book is associated with its rating.")
            verdict = "SIGNIFICANT"
        else:
            print(f"  Fail to reject H0 (p = {p_value:.6f} > 0.05)")
            print(f"  Rating and price category are NOT significantly related.")
            print(f"  A book's price does not predict its rating.")
            verdict = "NOT SIGNIFICANT"

        results.append({
            'Test'     : 'Chi-Square: Rating vs Price Category',
            'Statistic': f'chi2 = {chi2:.4f}',
            'P-value'  : p_value,
            'Verdict'  : verdict
        })
    else:
        print("WARNING: Not enough valid rows for chi-square test. Skipping.")
else:
    print("WARNING: Required columns not found. Skipping Test 4.")


# ==================================================================
# HYPOTHESIS TEST 5: Title Length vs Rating (Spearman Correlation)
# ==================================================================

print()
print("=" * 70)
print("HYPOTHESIS TEST 5: Title Length vs Rating")
print("=" * 70)

print("""
QUESTION: Do books with longer titles tend to get better ratings?

H0: No correlation between title length and rating.
H1: There IS a correlation between title length and rating.

TEST: Spearman Rank Correlation
(Non-parametric; preferred when data is not normally distributed)
""")

if 'title_length' in df.columns and 'rating' in df.columns:
    clean_tl = df[['title_length', 'rating']].dropna()

    if len(clean_tl) >= 3:
        rho, p_value = stats.spearmanr(clean_tl['title_length'], clean_tl['rating'])

        print("RESULTS:")
        print(f"  Spearman rho (rank correlation) : {rho:.4f}")
        print(f"  P-value                         : {p_value:.6f}")
        print(f"  Average title length            : {df['title_length'].mean():.1f} characters")
        print()

        print("CONCLUSION:")
        if p_value < 0.05:
            print(f"  Reject H0 (p = {p_value:.6f} < 0.05)")
            direction_word = "higher" if rho > 0 else "lower"
            print(f"  Longer titles DO tend to get {direction_word} ratings.")
            verdict = "SIGNIFICANT"
        else:
            print(f"  Fail to reject H0 (p = {p_value:.6f} > 0.05)")
            print(f"  Title length has NO significant effect on rating.")
            verdict = "NOT SIGNIFICANT"

        results.append({
            'Test'     : 'Spearman: Title Length vs Rating',
            'Statistic': f'rho = {rho:.4f}',
            'P-value'  : p_value,
            'Verdict'  : verdict
        })
    else:
        print("WARNING: Not enough valid rows. Skipping Test 5.")
else:
    print("WARNING: Required columns not found. Skipping Test 5.")


# ==================================================================
# SUMMARY TABLE + REPORT
# ==================================================================

print()
print("=" * 70)
print("SUMMARY OF ALL HYPOTHESIS TESTS")
print("=" * 70)
print(f"  Significance level : alpha = 0.05")
print(f"  Decision rule      : Reject H0 if p-value < 0.05")
print()

if results:
    results_df = pd.DataFrame(results)

    for i, row in results_df.iterrows():
        status = "REJECT H0" if row['Verdict'] == 'SIGNIFICANT' else "FAIL TO REJECT H0"
        print(f"  Test {i + 1}: {row['Test']}")
        print(f"    Statistic : {row['Statistic']}")
        print(f"    P-value   : {row['P-value']:.6f}")
        print(f"    Decision  : {status}")
        print(f"    Verdict   : {row['Verdict']}")
        print()

    sig_count = (results_df['Verdict'] == 'SIGNIFICANT').sum()
    print(
        f"  {sig_count} out of {len(results_df)} tests were statistically significant."
    )

    # Save report to file
    with open(REPORT_PATH, 'w', encoding='utf-8') as f:
        f.write("HYPOTHESIS TESTING REPORT\n")
        f.write("=" * 70 + "\n\n")
        f.write("Significance Level : alpha = 0.05\n")
        f.write("Decision Rule      : Reject H0 if p-value < 0.05\n\n")

        for i, row in results_df.iterrows():
            status = "REJECT H0" if row['Verdict'] == 'SIGNIFICANT' else "FAIL TO REJECT H0"
            f.write(f"\nTest {i + 1}: {row['Test']}\n")
            f.write(f"  Statistic : {row['Statistic']}\n")
            f.write(f"  P-value   : {row['P-value']:.6f}\n")
            f.write(f"  Decision  : {status}\n")
            f.write(f"  Verdict   : {row['Verdict']}\n")

    print(f"\n  Report saved to: {REPORT_PATH}")

else:
    print("  No tests were completed.")
    print("  Check that your CSV contains the required columns:")
    print("  'price', 'rating', 'title' (or 'title_length'), 'price_category'")

print()
print("=" * 70)
print("STEP 6 COMPLETE.")
print("=" * 70)