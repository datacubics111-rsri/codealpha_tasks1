"""
============================================================
STEP 4: STATISTICAL ANALYSIS - THE NUMBERS TELL A STORY
============================================================

WHAT ARE WE DOING HERE?
We are using mathematics to find hidden patterns and relationships
in the data. Instead of just looking at numbers, we calculate
averages, spreads, correlations, and distributions.

KEY CONCEPTS (explained simply):
- MEAN (Average): Add everything up, divide by count
- MEDIAN (Middle value): Line everything up, pick the middle
- STANDARD DEVIATION: How spread out the data is
- CORRELATION: Do two variables move together?
- SKEWNESS: Is the data lopsided to one side?

============================================================
"""

import pandas as pd
import numpy as np
from scipy import stats
import os

# Set console encoding to UTF-8 to prevent Windows terminal errors
import sys
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

print("=" * 70)
print("STEP 4: STATISTICAL ANALYSIS")
print("=" * 70)

# ============================================================
# LOAD DATA SAFELY
# ============================================================
file_path = os.path.join('data', 'books_cleaned.csv')
if not os.path.exists(file_path):
    print(f"ERROR: File not found at {file_path}")
    print("Please run step3_clean_data.py first.")
    exit()

df = pd.read_csv(file_path)
print(f"\nLoaded cleaned data: {len(df)} rows x {len(df.columns)} columns\n")

# Get numeric columns (exclude any outlier flag columns)
numeric_cols = [col for col in df.select_dtypes(include=[np.number]).columns
                if '_is_outlier' not in col]

if len(numeric_cols) == 0:
    print("WARNING: No numeric columns found. Skipping statistical analysis.")
    exit()

# ============================================================
# 1. DESCRIPTIVE STATISTICS
# ============================================================
print("=" * 70)
print("1. DESCRIPTIVE STATISTICS - Understanding Each Variable")
print("=" * 70)

for col in numeric_cols:
    data = df[col].dropna()
    
    if len(data) < 2:
        continue
    
    mean_val = data.mean()
    median_val = data.median()
    mode_val = data.mode()[0] if len(data.mode()) > 0 else "N/A"
    std_val = data.std()
    min_val = data.min()
    max_val = data.max()
    q1 = data.quantile(0.25)
    q3 = data.quantile(0.75)
    iqr = q3 - q1
    skewness = data.skew()
    
    # Determine skewness direction
    if abs(skewness) < 0.5:
        skew_desc = "Symmetric"
    elif skewness > 0:
        skew_desc = "Right-skewed"
    else:
        skew_desc = "Left-skewed"
    
    print(f"\n--- {col.upper()} ---")
    print(f"  Count:   {len(data):>10,}")
    print(f"  Mean:    {mean_val:>10.2f}")
    print(f"  Median:  {median_val:>10.2f}")
    print(f"  Std Dev: {std_val:>10.2f}")
    print(f"  Min:     {min_val:>10.2f}")
    print(f"  Max:     {max_val:>10.2f}")
    print(f"  IQR:     {iqr:>10.2f}")
    print(f"  Skew:    {skewness:>10.2f} ({skew_desc})")
    
    # Simple interpretation
    if std_val > 0 and abs(mean_val - median_val) / std_val > 0.5:
        print("  >> Note: Mean and median differ significantly. Data is skewed.")
    else:
        print("  >> Note: Mean and median are close. Data is fairly symmetric.")

# ============================================================
# 2. CORRELATION ANALYSIS
# ============================================================
print("\n" + "=" * 70)
print("2. CORRELATION ANALYSIS - How Variables Relate")
print("=" * 70)

print("""
CORRELATION EXPLAINED:
Values range from -1 to +1:
  +1.0 = Perfect positive relationship
   0.0 = No relationship
  -1.0 = Perfect negative relationship

Rule of Thumb:
  |r| > 0.7 = Strong
  |r| > 0.4 = Moderate
  |r| > 0.2 = Weak
""")

corr_matrix = df[numeric_cols].corr()
print("\nCorrelation Matrix:")
print(corr_matrix.round(3).to_string())

print("\n\nNotable Correlations (|r| > 0.2):")
print("-" * 60)

for i in range(len(numeric_cols)):
    for j in range(i + 1, len(numeric_cols)):
        col1 = numeric_cols[i]
        col2 = numeric_cols[j]
        corr_val = corr_matrix.loc[col1, col2]
        
        if abs(corr_val) > 0.2:
            strength = "STRONG" if abs(corr_val) > 0.7 else "MODERATE" if abs(corr_val) > 0.4 else "WEAK"
            direction = "POSITIVE" if corr_val > 0 else "NEGATIVE"
            print(f"  {col1} <-> {col2}: r = {corr_val:.3f} ({strength}, {direction})")

# ============================================================
# 3. FREQUENCY ANALYSIS
# ============================================================
print("\n" + "=" * 70)
print("3. FREQUENCY ANALYSIS - What's Most Common?")
print("=" * 70)

if 'rating' in df.columns:
    print("\nRating Frequency:")
    rating_counts = df['rating'].value_counts().sort_index()
    for rating, count in rating_counts.items():
        bar = "#" * int((count / len(df)) * 40)
        pct = (count / len(df)) * 100
        print(f"  {rating} stars: {bar} {count} ({pct:.1f}%)")

if 'price_category' in df.columns:
    print("\nPrice Category Frequency:")
    price_counts = df['price_category'].value_counts()
    for category, count in price_counts.items():
        bar = "#" * int((count / len(df)) * 40)
        pct = (count / len(df)) * 100
        print(f"  {category}: {bar} {count} ({pct:.1f}%)")

# ============================================================
# 4. GROUP ANALYSIS
# ============================================================
print("\n" + "=" * 70)
print("4. GROUP ANALYSIS - Comparing Categories")
print("=" * 70)

if 'rating' in df.columns and 'price' in df.columns:
    print("\nAverage Price by Rating:")
    price_by_rating = df.groupby('rating')['price'].agg(['mean', 'median', 'count']).round(2)
    for rating, row in price_by_rating.iterrows():
        print(f"  {rating} stars: Mean = ${row['mean']:.2f}, Median = ${row['median']:.2f}, Count = {int(row['count'])}")

if 'category' in df.columns and 'price' in df.columns:
    print("\nAverage Price by Category (Top 10):")
    cat_counts = df['category'].value_counts()
    valid_cats = cat_counts[cat_counts >= 5].index
    if len(valid_cats) > 0:
        df_valid = df[df['category'].isin(valid_cats)]
        price_by_cat = df_valid.groupby('category')['price'].agg(['mean', 'count']).round(2).sort_values('mean', ascending=False).head(10)
        for cat, row in price_by_cat.iterrows():
            print(f"  {cat:<25s}: ${row['mean']:.2f} (avg, n={int(row['count'])})")

# ============================================================
# 5. DISTRIBUTION ANALYSIS (Text Histogram)
# ============================================================
print("\n" + "=" * 70)
print("5. DISTRIBUTION ANALYSIS - Shape of the Data")
print("=" * 70)

for col in ['price', 'rating']:
    if col in df.columns:
        data = df[col].dropna()
        print(f"\n{col.upper()} Distribution:")
        
        if col == 'price':
            bins = np.linspace(data.min(), data.max(), 11)
        else:
            bins = np.arange(0.5, 6.5, 1)
            
        counts, bin_edges = np.histogram(data, bins=bins)
        max_count = max(counts) if max(counts) > 0 else 1
        
        for i in range(len(counts)):
            left = bin_edges[i]
            right = bin_edges[i + 1]
            bar_len = int((counts[i] / max_count) * 35)
            bar = "#" * bar_len
            print(f"  [{left:>6.1f} - {right:>6.1f}]: {bar} {counts[i]}")

# ============================================================
# SAVE REPORT
# ============================================================
os.makedirs('output', exist_ok=True)
report_path = os.path.join('output', 'statistics_report.txt')

with open(report_path, 'w', encoding='utf-8') as f:
    f.write("STATISTICAL ANALYSIS REPORT\n")
    f.write("=" * 70 + "\n\n")
    f.write("DESCRIPTIVE STATISTICS:\n")
    f.write(str(df[numeric_cols].describe().round(2)) + "\n\n")
    f.write("CORRELATION MATRIX:\n")
    f.write(str(corr_matrix.round(3)) + "\n")

print(f"\nReport saved to: {report_path}")
print("\n" + "=" * 70)
print("STEP 4 COMPLETE! Statistical analysis finished.")
print("=" * 70)