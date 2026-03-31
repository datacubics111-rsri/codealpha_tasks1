"""
============================================================
STEP 4: STATISTICAL ANALYSIS - THE NUMBERS TELL A STORY
============================================================

WHAT ARE WE DOING HERE?
We're going beyond just looking at the data - we're using
MATH to find hidden patterns and relationships.

THINK OF IT LIKE:
Instead of just looking at a race and saying "they're fast",
we're actually timing each runner, comparing speeds, and
figuring out what factors make some runners faster.

KEY CONCEPTS (explained simply):
────────────────────────────────
• MEAN (Average): Add everything up, divide by count
  → "What's typical?"

• MEDIAN (Middle value): Line everything up, pick the middle
  → "What's the TRUE middle?" (not affected by extremes)

• STANDARD DEVIATION: How spread out the data is
  → "How much do values differ from average?"

• CORRELATION: Do two things move together?
  → "When price goes up, does rating also go up?"

• SKEWNESS: Is the data lopsided?
  → "Are there way more low-priced books than high-priced?"

============================================================
"""

import pandas as pd
import numpy as np
from scipy import stats
import os

print("=" * 70)
print(" STEP 4: STATISTICAL ANALYSIS")
print("=" * 70)

# Load cleaned data
df = pd.read_csv(os.path.join('data', 'books_cleaned.csv'))
print(f"\n Loaded cleaned data: {len(df)} rows × {len(df.columns)} columns")

# ============================================================
# 1. COMPREHENSIVE DESCRIPTIVE STATISTICS
# ============================================================

print(f"\n{'=' * 70}")
print("DESCRIPTIVE STATISTICS - Understanding Each Variable")
print(f"{'=' * 70}")
# Get numeric columns only (exclude outlier flag columns)
numeric_cols = [col for col in df.select_dtypes(include=[np.number]).columns
                if '_is_outlier' not in col]

for col in numeric_cols:
    data = df[col].dropna()
    
    if len(data) < 2:
        continue
    
    # Calculate all statistics
    mean_val = data.mean()
    median_val = data.median()
    mode_val = data.mode()[0] if len(data.mode()) > 0 else "N/A"
    std_val = data.std()
    var_val = data.var()
    min_val = data.min()
    max_val = data.max()
    range_val = max_val - min_val
    q1 = data.quantile(0.25)
    q3 = data.quantile(0.75)
    iqr = q3 - q1
    
    # Skewness
    skewness = data.skew()
    
    # Kurtosis
    kurtosis = data.kurtosis()
    
    print(f"\n   {'═' * 55}")
    print(f"    {col.upper():<53s}")
    print(f"   {'═' * 55}")
    print(f"     Count:        {len(data):>10,}                        ")
    print(f"     Mean:         {mean_val:>10.2f}                        ")
    print(f"    Median:       {median_val:>10.2f}                       ")
    print(f"    Mode:         {str(mode_val):>10s}                        ")
    print(f"    Std Dev:      {std_val:>10.2f}                        ")
    print(f"    Min:          {min_val:>10.2f}                        ")
    print(f"    Q1 (25%):     {q1:>10.2f}                        ")
    print(f"    Q3 (75%):     {q3:>10.2f}                        ")
    print(f"     Max:          {max_val:>10.2f}                        ")
    print(f"     Range:        {range_val:>10.2f}                        ")
    print(f"     IQR:          {iqr:>10.2f}                        ")
    print(f"     Skewness:     {skewness:>10.2f}", end="")
    
    if abs(skewness) < 0.5:
        print(f"  (Symmetric)      ")
    elif skewness > 0:
        print(f"  (Right-skewed →)  ")
    else:
        print(f"  (← Left-skewed)   ")
    
    print(f"   {'═' * 55}")
    
    # Human-readable interpretation
    print(f"\n    INTERPRETATION:")
    
    if abs(mean_val - median_val) / (std_val if std_val > 0 else 1) > 0.5:
        print(f"      The mean ({mean_val:.2f}) and median ({median_val:.2f}) differ significantly.")
        print(f"      This suggests the data is SKEWED (not evenly distributed).")
        print(f"      The median is more representative of a 'typical' value.")
    else:
        print(f"      The mean ({mean_val:.2f}) and median ({median_val:.2f}) are close.")
        print(f"      This suggests the data is fairly SYMMETRIC.")

# ============================================================
# 2. CORRELATION ANALYSIS
# ============================================================

print(f"\n{'=' * 70}")
print(" CORRELATION ANALYSIS - How Variables Relate To Each Other")
print(f"{'=' * 70}")

print("""
   CORRELATION EXPLAINED:
   ─────────────────────
   Correlation measures how two variables move together.
   
   Values range from -1 to +1:
   
   +1.0 = PERFECT positive correlation
          (When one goes up, the other ALWAYS goes up)
   
    0.0 = NO correlation
          (They have nothing to do with each other)
   
   -1.0 = PERFECT negative correlation
          (When one goes up, the other ALWAYS goes down)
   
   RULE OF THUMB:
   |correlation| > 0.7  → STRONG relationship
   |correlation| > 0.4  → MODERATE relationship
   |correlation| > 0.2  → WEAK relationship
   |correlation| < 0.2  → Very weak / no relationship
""")

# Calculate correlation matrix
corr_matrix = df[numeric_cols].corr()

print("\n   CORRELATION MATRIX:")
print("   " + "─" * 60)
print(corr_matrix.round(3).to_string())

# Find and report interesting correlations
print(f"\n\n   🔗 NOTABLE CORRELATIONS:")
print("   " + "─" * 60)

pairs_checked = set()
for i in range(len(numeric_cols)):
    for j in range(i + 1, len(numeric_cols)):
        col1 = numeric_cols[i]
        col2 = numeric_cols[j]
        
        pair = tuple(sorted([col1, col2]))
        if pair in pairs_checked:
            continue
        pairs_checked.add(pair)
        
        corr_value = corr_matrix.loc[col1, col2]
        
        if abs(corr_value) > 0.2:  # Only show meaningful correlations
            strength = ""
            if abs(corr_value) > 0.7:
                strength = " STRONG"
            elif abs(corr_value) > 0.4:
                strength = " MODERATE"
            else:
                strength = " WEAK"
            
            direction = "POSITIVE ↑↑" if corr_value > 0 else "NEGATIVE ↑↓"
            
            print(f"\n      {col1} ↔ {col2}")
            print(f"      Correlation: {corr_value:.3f} ({strength}, {direction})")
            
            if corr_value > 0:
                print(f"      → As {col1} increases, {col2} tends to INCREASE")
            else:
                print(f"      → As {col1} increases, {col2} tends to DECREASE")

# ============================================================
# 3. FREQUENCY ANALYSIS
# ============================================================

print(f"\n{'=' * 70}")
print("FREQUENCY ANALYSIS - What's Most Common?")
print(f"{'=' * 70}")

if 'rating' in df.columns:
    print("\n    RATING FREQUENCY:")
    print("   " + "─" * 50)
    
    rating_counts = df['rating'].value_counts().sort_index()
    
    for rating, count in rating_counts.items():
        bar_length = int((count / len(df)) * 40)
        bar = "█" * bar_length
        pct = (count / len(df)) * 100
        print(f"      {rating} stars: {bar} {count} ({pct:.1f}%)")

if 'price_category' in df.columns:
    print("\n    PRICE CATEGORY FREQUENCY:")
    print("   " + "─" * 50)
    
    price_counts = df['price_category'].value_counts()
    
    for category, count in price_counts.items():
        bar_length = int((count / len(df)) * 40)
        bar = "█" * bar_length
        pct = (count / len(df)) * 100
        print(f"      {category}: {bar} {count} ({pct:.1f}%)")

# ============================================================
# 4. GROUP ANALYSIS
# ============================================================

print(f"\n{'=' * 70}")
print("GOUP ANALYSIS - Comparing Categories")
print(f"{'=' * 70}")

if 'rating' in df.columns and 'price' in df.columns:
    print("\n   📊 AVERAGE PRICE BY RATING:")
    print("   " + "─" * 50)
    
    price_by_rating = df.groupby('rating')['price'].agg(
        ['mean', 'median', 'count']
    ).round(2)
    
    for rating, row in price_by_rating.iterrows():
        print(f"      {rating} stars: "
              f"Mean = £{row['mean']:.2f}, "
              f"Median = £{row['median']:.2f}, "
              f"Count = {int(row['count'])}")

if 'category' in df.columns and 'price' in df.columns:
    print("\n    AVERAGE PRICE BY CATEGORY (Top 10):")
    print("   " + "─" * 50)
    
    # Get categories with enough books
    cat_counts = df['category'].value_counts()
    valid_categories = cat_counts[cat_counts >= 5].index
    
    if len(valid_categories) > 0:
        df_valid_cats = df[df['category'].isin(valid_categories)]
        
        price_by_category = df_valid_cats.groupby('category')['price'].agg(
            ['mean', 'count']
        ).round(2).sort_values('mean', ascending=False).head(10)
        
        for cat, row in price_by_category.iterrows():
            print(f"      {cat:<25s}: £{row['mean']:.2f} "
                  f"(avg, n={int(row['count'])})")

# ============================================================
# 5. DISTRIBUTION ANALYSIS
# ============================================================

print(f"\n{'=' * 70}")
print(" DISTRIBUTION ANALYSIS - Shape of the Data")
print(f"{'=' * 70}")

for col in ['price', 'rating']:
    if col in df.columns:
        data = df[col].dropna()
        
        print(f"\n    {col.upper()} DISTRIBUTION:")
        print("   " + "─" * 50)
        
        # Create a simple text histogram
        if col == 'price':
            bins = np.linspace(data.min(), data.max(), 11)
        else:
            bins = np.arange(0.5, 6.5, 1)
        
        counts, bin_edges = np.histogram(data, bins=bins)
        max_count = max(counts) if max(counts) > 0 else 1
        
        for i in range(len(counts)):
            left = bin_edges[i]
            right = bin_edges[i + 1]
            bar_length = int((counts[i] / max_count) * 35)
            bar = "" * bar_length
            print(f"      [{left:>6.1f} - {right:>6.1f}]: {bar} {counts[i]}")

# ============================================================
# SAVE STATISTICS REPORT
# ============================================================

report_path = os.path.join('output', 'statistics_report.txt')
with open(report_path, 'w', encoding='utf-8') as f:
    f.write("STATISTICAL ANALYSIS REPORT\n")
    f.write("=" * 70 + "\n\n")
    f.write("DESCRIPTIVE STATISTICS:\n")
    f.write(str(df[numeric_cols].describe().round(2)) + "\n\n")
    f.write("CORRELATION MATRIX:\n")
    f.write(str(corr_matrix.round(3)) + "\n\n")

print(f"\n Statistics report saved to: {report_path}")
print(f"\n{'=' * 70}")
print(" STEP 4 COMPLETE! We now have deep statistical insights.")
print(f"{'=' * 70}")