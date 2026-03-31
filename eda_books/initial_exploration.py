"""
============================================================
STEP 3: DATA CLEANING AND QUALITY CHECK
============================================================
Identifying and handling data quality issues.

THIS SCRIPT WILL:
1. Check for missing values in every column
2. Find duplicate rows
3. Validate data types
4. Detect outliers using IQR method
5. Check for invalid values
6. Examine text data quality
7. Create a cleaned dataset
8. Save a cleaning report

============================================================
"""

import pandas as pd
import numpy as np
import os
import sys

# ============================================
# SETUP: Create necessary folders FIRST
# ============================================
# This prevents "folder not found" errors

print("=" * 80)
print("STEP 3: DATA CLEANING AND QUALITY CHECK")
print("=" * 80)

# Create output folder if it does not exist
if not os.path.exists('output'):
    os.makedirs('output')
    print("\n[INFO] Created 'output' folder")

# Create data folder if it does not exist
if not os.path.exists('data'):
    os.makedirs('data')
    print("[INFO] Created 'data' folder")

# ============================================
# LOAD DATA: With proper error handling
# ============================================

# --- IMPORTANT ---
# Try multiple possible file names because your file
# might be named differently depending on which step you ran

possible_files = [
    os.path.join('data', 'books_raw.csv'),     # From scraping script
    os.path.join('data', 'books.csv'),          # From download script
    os.path.join('data', 'books_cleaned.csv'),  # Already cleaned version
]

df = None
loaded_file = None

for file_path in possible_files:
    if os.path.exists(file_path):
        try:
            df = pd.read_csv(file_path, encoding='utf-8')
            loaded_file = file_path
            print(f"\n[SUCCESS] Loaded data from: {file_path}")
            print(f"[INFO] Dataset size: {df.shape[0]} rows x {df.shape[1]} columns")
            break
        except Exception as e:
            print(f"[WARNING] Could not read {file_path}: {e}")
            continue

# If no file was found, create a sample dataset for demonstration
if df is None:
    print("\n[WARNING] No data file found in the 'data' folder!")
    print("[INFO] Creating a sample dataset for demonstration...")
    print("[INFO] You should run step1 first to get real data.")
    print("[INFO] For now, we will download sample data.\n")

    # Try to download sample data
    try:
        import requests

        url = "https://raw.githubusercontent.com/zygmuntz/goodbooks-10k/master/books.csv"
        print("[INFO] Downloading Goodreads dataset...")

        response = requests.get(url, timeout=30)

        if response.status_code == 200:
            # Save the downloaded file
            save_path = os.path.join('data', 'books.csv')
            with open(save_path, 'wb') as f:
                f.write(response.content)

            df = pd.read_csv(save_path, encoding='utf-8')
            loaded_file = save_path
            print(f"[SUCCESS] Downloaded and saved to: {save_path}")
            print(f"[INFO] Dataset size: {df.shape[0]} rows x {df.shape[1]} columns")
        else:
            print(f"[ERROR] Download failed with status: {response.status_code}")

    except ImportError:
        print("[ERROR] 'requests' library not installed.")
        print("[FIX] Run: pip install requests")

    except Exception as e:
        print(f"[ERROR] Could not download data: {e}")

# If we STILL have no data, create minimal sample data
if df is None:
    print("\n[INFO] Creating minimal sample data for demonstration...")

    sample_data = {
        'title': [
            'A Light in the Attic',
            'Tipping the Velvet',
            'Soumission',
            'Sharp Objects',
            'Sapiens',
            'The Requiem Red',
            'The Dirty Little Secrets',
            'The Coming Woman',
            'The Boys in the Boat',
            'The Black Maria',
            'Starving Hearts',
            'Shakespeares Sonnets',
            'Set Me Free',
            'Scarlett',
            'Rlongest Title Book That Ever Existed In The World',
            None,  # Intentional missing value for demonstration
            'Its Only the Himalayas',
            'In Her Wake',
            'How Music Works',
            'Foolproof Preserving',
        ],
        'price': [
            51.77, 53.74, 50.10, 47.82, 54.23,
            22.65, 33.34, 17.93, 22.60, 52.15,
            13.99, 20.66, 17.46, 23.71, 45.17,
            31.19, 45.39, 12.84, 37.32, -5.00,  # Negative price for demo
        ],
        'rating': [
            3, 1, 1, 4, 5,
            1, 4, 3, 4, 1,
            2, 4, 5, 1, 3,
            2, 2, 1, 4, 3,
        ],
        'availability': [
            'In stock', 'In stock', 'In stock', 'In stock', 'In stock',
            'In stock', 'In stock', 'In stock', 'In stock', 'In stock',
            'In stock', 'In stock', 'In stock', 'In stock', 'In stock',
            'In stock', 'In stock', 'In stock', 'In stock', None,
        ],
        'category': [
            'Poetry', 'Historical Fiction', 'Fiction', 'Mystery',
            'Nonfiction', 'Fantasy', 'Nonfiction', 'Historical Fiction',
            'Nonfiction', 'Mystery', None, 'Poetry', 'Young Adult',
            'Historical Fiction', 'Fiction', 'Nonfiction', 'Travel',
            'Mystery', 'Music', 'Nonfiction',
        ]
    }

    df = pd.DataFrame(sample_data)
    loaded_file = 'sample_data_created_in_memory'

    # Save this sample so other scripts can use it
    df.to_csv(os.path.join('data', 'books_raw.csv'), index=False)
    print(f"[SUCCESS] Sample data created: {df.shape[0]} rows x {df.shape[1]} columns")
    print("[INFO] Saved sample to data/books_raw.csv")

# ============================================
# DISPLAY CURRENT COLUMNS
# ============================================

print("\n" + "=" * 80)
print("COLUMNS IN YOUR DATASET:")
print("=" * 80)
print(f"\nColumn names: {list(df.columns)}")
print(f"\nData types:")
for col in df.columns:
    print(f"  {col}: {df[col].dtype}")

# ============================================
# 1. CHECKING FOR MISSING VALUES
# ============================================

print("\n" + "=" * 80)
print("1. MISSING VALUES ANALYSIS")
print("-" * 80)

# Count missing values in each column
missing_values = df.isnull().sum()
missing_percentage = (df.isnull().sum() / len(df)) * 100

# Create a summary dataframe
missing_summary = pd.DataFrame({
    'Column': missing_values.index,
    'Missing_Count': missing_values.values,
    'Percentage': missing_percentage.values
})

# Sort by percentage (highest missing first)
missing_summary = missing_summary.sort_values('Percentage', ascending=False)

# Filter to show only columns WITH missing values
missing_with_values = missing_summary[missing_summary['Missing_Count'] > 0].copy()

if len(missing_with_values) > 0:
    print("\n[WARNING] Columns with missing values:")
    print(missing_with_values.to_string(index=False))
else:
    print("\n[OK] No missing values found!")

# Also show columns WITHOUT missing values
missing_without = missing_summary[missing_summary['Missing_Count'] == 0]
print(f"\n[INFO] Columns with COMPLETE data: {len(missing_without)}")
for col_name in missing_without['Column'].values:
    print(f"  [OK] {col_name}")

# ============================================
# 2. CHECKING FOR DUPLICATES
# ============================================

print("\n\n" + "=" * 80)
print("2. DUPLICATE RECORDS CHECK")
print("-" * 80)

# Check for completely identical rows
duplicate_rows = df.duplicated().sum()
print(f"\nTotal exact duplicate rows: {duplicate_rows}")

if duplicate_rows > 0:
    print("\n[WARNING] Sample of duplicate rows:")
    duplicated_mask = df.duplicated(keep=False)
    print(df[duplicated_mask].head(10).to_string())
else:
    print("[OK] No exact duplicate rows found!")

# Check for duplicate titles if 'title' column exists
if 'title' in df.columns:
    # Drop NaN titles before checking for duplicates
    non_null_titles = df['title'].dropna()
    duplicate_titles = non_null_titles.duplicated().sum()
    print(f"\nDuplicate book titles: {duplicate_titles}")

    if duplicate_titles > 0:
        dup_title_mask = df['title'].duplicated(keep=False)
        dup_titles_df = df[dup_title_mask & df['title'].notna()]
        print("\n[WARNING] Books with duplicate titles:")
        print(dup_titles_df.head(10).to_string())

# Check for book_id duplicates if that column exists
if 'book_id' in df.columns:
    duplicate_ids = df['book_id'].duplicated().sum()
    print(f"\nDuplicate book IDs: {duplicate_ids}")

# ============================================
# 3. DATA TYPE VALIDATION
# ============================================

print("\n\n" + "=" * 80)
print("3. DATA TYPE VALIDATION")
print("-" * 80)

print("\nCurrent data types for each column:")
print(df.dtypes.to_string())

# Find numeric columns safely
numeric_columns = df.select_dtypes(include=[np.number]).columns.tolist()
text_columns = df.select_dtypes(include=['object']).columns.tolist()
boolean_columns = df.select_dtypes(include=['bool']).columns.tolist()

print(f"\n[INFO] Numeric columns ({len(numeric_columns)}): {numeric_columns}")
print(f"[INFO] Text columns ({len(text_columns)}): {text_columns}")
print(f"[INFO] Boolean columns ({len(boolean_columns)}): {boolean_columns}")

# ============================================
# 4. CHECKING FOR OUTLIERS IN NUMERIC COLUMNS
# ============================================

print("\n\n" + "=" * 80)
print("4. OUTLIER DETECTION (IQR METHOD)")
print("-" * 80)

print("""
HOW IQR OUTLIER DETECTION WORKS:
- Q1 = 25th percentile (value where 25% of data falls below)
- Q3 = 75th percentile (value where 75% of data falls below)
- IQR = Q3 - Q1 (the middle 50% spread)
- Lower fence = Q1 - 1.5 * IQR
- Upper fence = Q3 + 1.5 * IQR
- Anything OUTSIDE the fences is an OUTLIER
""")

outlier_report = {}

for col in numeric_columns:
    # Skip columns with all the same value
    if df[col].nunique() <= 1:
        print(f"\n{col}: Skipped (only one unique value)")
        continue

    # Drop NaN values before calculating
    col_data = df[col].dropna()

    if len(col_data) == 0:
        print(f"\n{col}: Skipped (all values are missing)")
        continue

    Q1 = col_data.quantile(0.25)
    Q3 = col_data.quantile(0.75)
    IQR = Q3 - Q1

    lower_bound = Q1 - 1.5 * IQR
    upper_bound = Q3 + 1.5 * IQR

    # Count outliers
    outlier_mask = (col_data < lower_bound) | (col_data > upper_bound)
    outlier_count = outlier_mask.sum()
    outlier_percentage = (outlier_count / len(col_data)) * 100

    outlier_report[col] = {
        'count': outlier_count,
        'percentage': outlier_percentage,
        'lower_bound': lower_bound,
        'upper_bound': upper_bound
    }

    print(f"\n{col}:")
    print(f"  Data range: {col_data.min():.2f} to {col_data.max():.2f}")
    print(f"  Q1: {Q1:.2f}, Q3: {Q3:.2f}, IQR: {IQR:.2f}")
    print(f"  Lower fence: {lower_bound:.2f}")
    print(f"  Upper fence: {upper_bound:.2f}")
    print(f"  Outliers found: {outlier_count} ({outlier_percentage:.2f}%)")

    if outlier_count > 0 and outlier_count <= 10:
        outlier_values = col_data[outlier_mask].values
        print(f"  Outlier values: {outlier_values}")

# ============================================
# 5. CHECKING FOR INVALID VALUES
# ============================================

print("\n\n" + "=" * 80)
print("5. INVALID VALUES CHECK")
print("-" * 80)

invalid_found = False

# --- Check for negative prices ---
if 'price' in df.columns:
    negative_prices = df[df['price'] < 0]
    count_neg_price = len(negative_prices)
    print(f"\nBooks with NEGATIVE prices: {count_neg_price}")
    if count_neg_price > 0:
        invalid_found = True
        print("[WARNING] These books have negative prices (invalid!):")
        print(negative_prices.to_string())

# --- Check ratings are in valid range ---
# Try both possible column names
rating_col = None
if 'average_rating' in df.columns:
    rating_col = 'average_rating'
elif 'rating' in df.columns:
    rating_col = 'rating'

if rating_col is not None:
    negative_ratings = df[df[rating_col] < 0]
    print(f"\nBooks with negative {rating_col}: {len(negative_ratings)}")
    if len(negative_ratings) > 0:
        invalid_found = True
        print("[WARNING] These have negative ratings:")
        print(negative_ratings.to_string())

    ratings_out_of_range = df[
        (df[rating_col] < 0) | (df[rating_col] > 5)
    ]
    print(f"Books with {rating_col} outside 0-5 range: {len(ratings_out_of_range)}")
    if len(ratings_out_of_range) > 0:
        invalid_found = True
        print("[WARNING] Out of range ratings found:")
        print(ratings_out_of_range.to_string())

# --- Check publication years if they exist ---
year_col = None
if 'original_publication_year' in df.columns:
    year_col = 'original_publication_year'
elif 'publication_year' in df.columns:
    year_col = 'publication_year'

if year_col is not None:
    current_year = 2025

    # Books published in the future
    future_books = df[df[year_col] > current_year]
    print(f"\nBooks 'published' in the future: {len(future_books)}")
    if len(future_books) > 0:
        invalid_found = True
        cols_to_show = [year_col]
        if 'title' in df.columns:
            cols_to_show.insert(0, 'title')
        print(future_books[cols_to_show].head().to_string())

    # Very old books
    very_old_books = df[df[year_col] < 1000]
    very_old_count = len(very_old_books.dropna(subset=[year_col]))
    print(f"Books published before year 1000: {very_old_count}")
    if very_old_count > 0:
        cols_to_show = [year_col]
        if 'title' in df.columns:
            cols_to_show.insert(0, 'title')
        print(very_old_books[cols_to_show].dropna(subset=[year_col]).head().to_string())

if not invalid_found:
    print("\n[OK] No clearly invalid values detected!")

# ============================================
# 6. TEXT DATA QUALITY
# ============================================

print("\n\n" + "=" * 80)
print("6. TEXT DATA QUALITY")
print("-" * 80)

if len(text_columns) == 0:
    print("\n[INFO] No text columns found in the dataset.")
else:
    for col in text_columns:
        print(f"\n--- {col} ---")
        print(f"  Total values: {len(df[col])}")
        print(f"  Non-null values: {df[col].notna().sum()}")
        print(f"  Null values: {df[col].isna().sum()}")
        print(f"  Unique values: {df[col].nunique()}")

        # Show top 3 most common values
        value_counts = df[col].value_counts()
        if len(value_counts) > 0:
            print(f"  Most common values:")
            for idx, (value, count) in enumerate(value_counts.head(3).items()):
                # Truncate long strings for display
                display_val = str(value)
                if len(display_val) > 50:
                    display_val = display_val[:50] + "..."
                percentage = (count / len(df)) * 100
                print(f"    {idx+1}. \"{display_val}\" -> {count} times ({percentage:.1f}%)")

        # Check for leading/trailing whitespace issues
        if df[col].notna().any():
            whitespace_issues = df[col].dropna().apply(
                lambda x: x != x.strip() if isinstance(x, str) else False
            ).sum()
            if whitespace_issues > 0:
                print(f"  [WARNING] {whitespace_issues} values have extra whitespace")

# ============================================
# 7. CREATE CLEANED DATASET
# ============================================

print("\n\n" + "=" * 80)
print("7. CREATING CLEANED DATASET")
print("-" * 80)

# Make a copy so we don't modify the original
df_clean = df.copy()
changes_made = []

# --- CLEANING STEP A: Remove exact duplicates ---
rows_before = len(df_clean)
df_clean = df_clean.drop_duplicates()
rows_after = len(df_clean)
duplicates_removed = rows_before - rows_after

if duplicates_removed > 0:
    msg = f"Removed {duplicates_removed} exact duplicate rows"
    changes_made.append(msg)
    print(f"[DONE] {msg}")
else:
    print("[INFO] No duplicate rows to remove")

# --- CLEANING STEP B: Handle missing values in NUMERIC columns ---
# Strategy: Fill with median (middle value)
# Why median instead of mean? Because median is not affected by outliers

for col in numeric_columns:
    missing_count = df_clean[col].isnull().sum()
    if missing_count > 0:
        median_value = df_clean[col].median()

        # Use this syntax to avoid the SettingWithCopyWarning
        df_clean[col] = df_clean[col].fillna(median_value)

        msg = f"Filled {missing_count} missing values in '{col}' with median ({median_value:.2f})"
        changes_made.append(msg)
        print(f"[DONE] {msg}")

# --- CLEANING STEP C: Handle missing values in TEXT columns ---
# Strategy: Fill with 'Unknown'

for col in text_columns:
    missing_count = df_clean[col].isnull().sum()
    if missing_count > 0:
        df_clean[col] = df_clean[col].fillna('Unknown')

        msg = f"Filled {missing_count} missing values in '{col}' with 'Unknown'"
        changes_made.append(msg)
        print(f"[DONE] {msg}")

# --- CLEANING STEP D: Fix negative prices ---
if 'price' in df_clean.columns:
    negative_mask = df_clean['price'] < 0
    negative_count = negative_mask.sum()

    if negative_count > 0:
        # Convert negative prices to positive (assume it was a data entry error)
        df_clean.loc[negative_mask, 'price'] = df_clean.loc[negative_mask, 'price'].abs()

        msg = f"Fixed {negative_count} negative prices (converted to positive)"
        changes_made.append(msg)
        print(f"[DONE] {msg}")

# --- CLEANING STEP E: Strip whitespace from text columns ---
for col in text_columns:
    if df_clean[col].notna().any():
        df_clean[col] = df_clean[col].astype(str).str.strip()
        # Don't print for every column, just note it
changes_made.append("Stripped leading/trailing whitespace from all text columns")
print("[DONE] Stripped whitespace from text columns")

# --- CLEANING STEP F: Standardize text (title case for categories) ---
if 'category' in df_clean.columns:
    df_clean['category'] = df_clean['category'].str.title()
    msg = "Standardized category names to Title Case"
    changes_made.append(msg)
    print(f"[DONE] {msg}")

# ============================================
# VERIFY CLEANING WORKED
# ============================================

print("\n" + "-" * 80)
print("VERIFICATION: Checking cleaned data...")
print("-" * 80)

remaining_missing = df_clean.isnull().sum().sum()
remaining_duplicates = df_clean.duplicated().sum()

print(f"\nRemaining missing values: {remaining_missing}")
print(f"Remaining duplicate rows: {remaining_duplicates}")

if remaining_missing == 0:
    print("[OK] All missing values have been handled!")
else:
    print(f"[WARNING] Still {remaining_missing} missing values remaining")
    # Show which columns still have missing values
    for col in df_clean.columns:
        col_missing = df_clean[col].isnull().sum()
        if col_missing > 0:
            print(f"  {col}: {col_missing} missing")

if remaining_duplicates == 0:
    print("[OK] No duplicate rows remaining!")

# ============================================
# SAVE CLEANED DATA
# ============================================

output_data_path = os.path.join('data', 'books_cleaned.csv')

try:
    df_clean.to_csv(output_data_path, index=False, encoding='utf-8')
    print(f"\n[SUCCESS] Cleaned dataset saved to: {output_data_path}")
except Exception as e:
    print(f"\n[ERROR] Could not save cleaned data: {e}")

# Print final comparison
print(f"\n--- BEFORE vs AFTER ---")
print(f"Original size: {len(df)} rows x {len(df.columns)} columns")
print(f"Cleaned size:  {len(df_clean)} rows x {len(df_clean.columns)} columns")
print(f"Rows removed:  {len(df) - len(df_clean)}")

# ============================================
# 8. SAVE CLEANING REPORT
# ============================================

print("\n" + "=" * 80)
print("8. SAVING CLEANING REPORT")
print("-" * 80)

report_path = os.path.join('output', '02_cleaning_report.txt')

try:
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write("DATA CLEANING REPORT\n")
        f.write("=" * 80 + "\n\n")
        f.write(f"Source file: {loaded_file}\n")
        f.write(f"Original dataset: {len(df)} rows x {len(df.columns)} columns\n")
        f.write(f"Cleaned dataset: {len(df_clean)} rows x {len(df_clean.columns)} columns\n")
        f.write(f"Rows removed: {len(df) - len(df_clean)}\n\n")

        f.write("MISSING VALUES BEFORE CLEANING:\n")
        f.write("-" * 80 + "\n")
        if len(missing_with_values) > 0:
            f.write(missing_with_values.to_string(index=False))
        else:
            f.write("No missing values found in original data.")
        f.write("\n\n")

        f.write("CHANGES MADE DURING CLEANING:\n")
        f.write("-" * 80 + "\n")
        for i, change in enumerate(changes_made, 1):
            f.write(f"{i}. {change}\n")
        f.write("\n")

        f.write("OUTLIER REPORT:\n")
        f.write("-" * 80 + "\n")
        for col, info in outlier_report.items():
            f.write(f"{col}: {info['count']} outliers ({info['percentage']:.2f}%)\n")
            f.write(f"  Normal range: {info['lower_bound']:.2f} to {info['upper_bound']:.2f}\n")
        f.write("\n")

        f.write(f"DUPLICATES REMOVED: {duplicates_removed}\n\n")

        f.write("FINAL DATA TYPES:\n")
        f.write("-" * 80 + "\n")
        f.write(df_clean.dtypes.to_string())
        f.write("\n\n")

        f.write("FINAL COLUMN SUMMARY:\n")
        f.write("-" * 80 + "\n")
        for col in df_clean.columns:
            f.write(f"  {col}: {df_clean[col].dtype}, "
                    f"{df_clean[col].notna().sum()} non-null values\n")

    print(f"[SUCCESS] Cleaning report saved to: {report_path}")

except Exception as e:
    print(f"[ERROR] Could not save report: {e}")
    print(f"[INFO] Error details: {type(e).__name__}")

# ============================================
# FINAL SUMMARY
# ============================================

print("\n" + "=" * 80)
print("STEP 3 COMPLETE - SUMMARY")
print("=" * 80)

print(f"""
What was done:
  1. Loaded data from: {loaded_file}
  2. Found {len(missing_with_values)} columns with missing values
  3. Found {duplicate_rows} duplicate rows
  4. Found {len(outlier_report)} columns with potential outliers
  5. Cleaned data saved to: {output_data_path}
  6. Report saved to: {report_path}

Total changes made: {len(changes_made)}
""")

for i, change in enumerate(changes_made, 1):
    print(f"  {i}. {change}")

print("\n" + "=" * 80)
print("STEP 3 FINISHED SUCCESSFULLY!")
print("=" * 80)