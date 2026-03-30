"""
DATA ANALYZER - CORRECTED VERSION
==================================
Analyzes the scraped book data and creates visualizations
Fixed all errors and added comprehensive error handling
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

# Set style for better-looking plots
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 6)

print("="*60)
print(" BOOK DATA ANALYSIS")
print("="*60)

# ========================================
# STEP 1: LOAD AND VALIDATE DATA
# ========================================
print("\n Step 1: Loading data...")

# Check if file exists
csv_file = 'data/books_advanced.csv'

if not os.path.exists(csv_file):
    print(f" ERROR: File '{csv_file}' not found!")
    print(" Please run 'advanced_scraper.py' first to create the data file.")
    exit()

try:
    # Load the data
    df = pd.read_csv(csv_file)
    print(f" Successfully loaded {len(df)} records")
except Exception as e:
    print(f" Error loading file: {e}")
    exit()

# ========================================
# STEP 2: DATA INSPECTION
# ========================================
print("\n Step 2: Inspecting data structure...")

print(f"\nColumns in dataset: {list(df.columns)}")
print(f"Data types:\n{df.dtypes}")
print(f"\nFirst few rows:")
print(df.head(3))

# Check for required columns
required_columns = ['title', 'price_gbp', 'rating']
missing_columns = [col for col in required_columns if col not in df.columns]

if missing_columns:
    print(f" Missing required columns: {missing_columns}")
    exit()

# ========================================
# STEP 3: BASIC STATISTICS
# ========================================
print("\n" + "-"*60)
print(" BASIC STATISTICS")
print("-"*60)

print(f"\n1️ DATASET INFO:")
print(f"   Total books: {len(df)}")
print(f"   Columns: {', '.join(df.columns)}")
print(f"   Missing values: {df.isnull().sum().sum()}")

print(f"\n2️ PRICE ANALYSIS:")
print(f"   Average price: £{df['price_gbp'].mean():.2f}")
print(f"   Median price: £{df['price_gbp'].median():.2f}")
print(f"   Standard deviation: £{df['price_gbp'].std():.2f}")
print(f"   Most expensive: £{df['price_gbp'].max():.2f}")
print(f"   Cheapest: £{df['price_gbp'].min():.2f}")

print(f"\n3 RATING ANALYSIS:")
rating_counts = df['rating'].value_counts().sort_index()
for rating, count in rating_counts.items():
    percentage = (count / len(df)) * 100
    print(f"   {rating} stars: {count} books ({percentage:.1f}%)")

# Check if 'in_stock' column exists
if 'in_stock' in df.columns:
    print(f"\n4️ AVAILABILITY:")
    stock_counts = df['in_stock'].value_counts()
    if True in stock_counts.index:
        print(f"   In stock: {stock_counts.get(True, 0)} books")
    if False in stock_counts.index:
        print(f"   Out of stock: {stock_counts.get(False, 0)} books")
else:
    print(f"\n4️ AVAILABILITY: Column 'in_stock' not found")

# ========================================
# STEP 4: CREATE VISUALIZATIONS
# ========================================
print("\n" + "-"*60)
print(" CREATING VISUALIZATIONS")
print("-"*60)

# Create output directory if it doesn't exist
os.makedirs('data', exist_ok=True)

# Create a figure with multiple subplots
fig, axes = plt.subplots(2, 2, figsize=(16, 12))
fig.suptitle(' Book Data Analysis Dashboard', fontsize=18, fontweight='bold', y=0.995)

# ========================================
# PLOT 1: PRICE DISTRIBUTION
# ========================================
print("\n Creating Plot 1: Price Distribution...")

ax1 = axes[0, 0]
n, bins, patches = ax1.hist(df['price_gbp'], bins=20, color='skyblue', 
                             edgecolor='black', alpha=0.7)

# Add mean line
mean_price = df['price_gbp'].mean()
ax1.axvline(mean_price, color='red', linestyle='--', linewidth=2, 
            label=f'Mean: £{mean_price:.2f}')

# Add median line
median_price = df['price_gbp'].median()
ax1.axvline(median_price, color='green', linestyle='--', linewidth=2,
            label=f'Median: £{median_price:.2f}')

ax1.set_title('Price Distribution', fontsize=14, fontweight='bold', pad=10)
ax1.set_xlabel('Price (£)', fontsize=12)
ax1.set_ylabel('Number of Books', fontsize=12)
ax1.legend(fontsize=10)
ax1.grid(True, alpha=0.3)

print("    Plot 1 complete")

# ========================================
# PLOT 2: RATING DISTRIBUTION
# ========================================
print(" Creating Plot 2: Rating Distribution...")

ax2 = axes[0, 1]
rating_counts = df['rating'].value_counts().sort_index()

bars = ax2.bar(rating_counts.index, rating_counts.values, 
               color='coral', edgecolor='black', alpha=0.7)

# Add value labels on bars
for i, (rating, count) in enumerate(rating_counts.items()):
    ax2.text(rating, count, str(count), ha='center', va='bottom', 
             fontsize=10, fontweight='bold')

ax2.set_title('Rating Distribution', fontsize=14, fontweight='bold', pad=10)
ax2.set_xlabel('Rating (Stars)', fontsize=12)
ax2.set_ylabel('Number of Books', fontsize=12)
ax2.set_xticks(range(1, 6))
ax2.grid(True, alpha=0.3, axis='y')

print("    Plot 2 complete")

# ========================================
# PLOT 3: PRICE VS RATING (SCATTER PLOT)
# ========================================
print(" Creating Plot 3: Price vs Rating...")

ax3 = axes[1, 0]

# Create scatter plot with jitter to see overlapping points
import numpy as np
np.random.seed(42)
jitter_x = np.random.normal(0, 0.05, len(df))
jitter_y = np.random.normal(0, 0.5, len(df))

scatter = ax3.scatter(df['rating'] + jitter_x, df['price_gbp'] + jitter_y, 
                      alpha=0.5, c=df['rating'], cmap='viridis', 
                      s=50, edgecolors='black', linewidth=0.5)

# Add trend line
z = np.polyfit(df['rating'], df['price_gbp'], 1)
p = np.poly1d(z)
ax3.plot(range(1, 6), p(range(1, 6)), "r--", alpha=0.8, linewidth=2,
         label=f'Trend: y={z[0]:.2f}x+{z[1]:.2f}')

ax3.set_title('Price vs Rating Analysis', fontsize=14, fontweight='bold', pad=10)
ax3.set_xlabel('Rating (Stars)', fontsize=12)
ax3.set_ylabel('Price (£)', fontsize=12)
ax3.set_xticks(range(1, 6))
ax3.grid(True, alpha=0.3)
ax3.legend(fontsize=10)

# Add colorbar
cbar = plt.colorbar(scatter, ax=ax3)
cbar.set_label('Rating', fontsize=10)

print("    Plot 3 complete")

# ========================================
# PLOT 4: AVAILABILITY PIE CHART (FIXED!)
# ========================================
print(" Creating Plot 4: Stock Availability...")

ax4 = axes[1, 1]

# FIX: Properly handle the availability data
if 'in_stock' in df.columns:
    # Count True and False values
    availability_counts = df['in_stock'].value_counts()
    
    # Create labels and values lists that match
    labels = []
    values = []
    colors = []
    
    # Check what values exist in the data
    if True in availability_counts.index:
        labels.append('In Stock')
        values.append(availability_counts[True])
        colors.append('lightgreen')
    
    if False in availability_counts.index:
        labels.append('Out of Stock')
        values.append(availability_counts[False])
        colors.append('salmon')
    
    # Only create pie chart if we have data
    if values:
        wedges, texts, autotexts = ax4.pie(values, labels=labels, autopct='%1.1f%%',
                                            colors=colors, startangle=90,
                                            explode=[0.05] * len(values))
        
        # Make percentage text bold and larger
        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontweight('bold')
            autotext.set_fontsize(12)
        
        # Add title
        ax4.set_title('Stock Availability', fontsize=14, fontweight='bold', pad=10)
        
        # Add total count in center
        total = sum(values)
        ax4.text(0, 0, f'Total\n{total}', ha='center', va='center',
                fontsize=14, fontweight='bold')
        
        print("    Plot 4 complete")
    else:
        ax4.text(0.5, 0.5, 'No availability data', ha='center', va='center',
                transform=ax4.transAxes, fontsize=14)
        ax4.set_title('Stock Availability - No Data', fontsize=14, fontweight='bold')
        print("    Plot 4: No availability data found")
else:
    # If column doesn't exist, show alternative visualization
    print("   'in_stock' column not found, creating price category chart instead...")
    
    # Create price categories
    price_bins = [0, 20, 40, 60, 100]
    price_labels = ['Budget\n(<£20)', 'Mid-range\n(£20-40)', 
                    'Premium\n(£40-60)', 'Luxury\n(>£60)']
    df['price_category'] = pd.cut(df['price_gbp'], bins=price_bins, 
                                   labels=price_labels, include_lowest=True)
    
    category_counts = df['price_category'].value_counts()
    
    # Only include categories that have books
    labels = []
    values = []
    for label in price_labels:
        if label in category_counts.index and category_counts[label] > 0:
            labels.append(label)
            values.append(category_counts[label])
    
    colors = ['lightblue', 'lightgreen', 'lightyellow', 'lightcoral'][:len(values)]
    
    wedges, texts, autotexts = ax4.pie(values, labels=labels, autopct='%1.1f%%',
                                        colors=colors, startangle=90)
    
    for autotext in autotexts:
        autotext.set_color('white')
        autotext.set_fontweight('bold')
        autotext.set_fontsize(12)
    
    ax4.set_title('Books by Price Category', fontsize=14, fontweight='bold', pad=10)
    print("    Plot 4 complete (price categories)")

# ========================================
# SAVE THE FIGURE
# ========================================
plt.tight_layout()

output_file = 'data/book_analysis_dashboard.png'
plt.savefig(output_file, dpi=300, bbox_inches='tight', facecolor='white')
print(f"\n Dashboard saved to: {output_file}")

# ========================================
# STEP 5: ADDITIONAL ANALYSIS
# ========================================
print("\n" + "-"*60)
print(" ADDITIONAL ANALYSIS")
print("-"*60)

# Top 5 most expensive books
print("\n TOP 5 MOST EXPENSIVE BOOKS:")
top_expensive = df.nlargest(5, 'price_gbp')[['title', 'price_gbp', 'rating']]
for idx, (i, row) in enumerate(top_expensive.iterrows(), 1):
    print(f"   {idx}. {row['title'][:50]}... - £{row['price_gbp']:.2f} ({row['rating']} stars)")

# Top 5 cheapest books
print("\n TOP 5 CHEAPEST BOOKS:")
top_cheap = df.nsmallest(5, 'price_gbp')[['title', 'price_gbp', 'rating']]
for idx, (i, row) in enumerate(top_cheap.iterrows(), 1):
    print(f"   {idx}. {row['title'][:50]}... - £{row['price_gbp']:.2f} ({row['rating']} stars)")

# Best rated books
print("\n TOP 5-STAR BOOKS:")
five_star = df[df['rating'] == 5].head(5)[['title', 'price_gbp']]
if len(five_star) > 0:
    for idx, (i, row) in enumerate(five_star.iterrows(), 1):
        print(f"   {idx}. {row['title'][:50]}... - £{row['price_gbp']:.2f}")
else:
    print("   No 5-star books found")

# ========================================
# STEP 6: EXPORT SUMMARY REPORT
# ========================================
print("\n" + "="*60)
print("📝 GENERATING SUMMARY REPORT")
print("="*60)

report_file = 'data/analysis_report.txt'

with open(report_file, 'w', encoding='utf-8') as f:
    f.write("-"*60 + "\n")
    f.write("BOOK DATA ANALYSIS REPORT\n")
    f.write("-"*60 + "\n\n")
    
    f.write(f"Generated: {pd.Timestamp.now()}\n")
    f.write(f"Total books analyzed: {len(df)}\n\n")
    
    f.write("PRICE STATISTICS:\n")
    f.write(f"  Mean: £{df['price_gbp'].mean():.2f}\n")
    f.write(f"  Median: £{df['price_gbp'].median():.2f}\n")
    f.write(f"  Std Dev: £{df['price_gbp'].std():.2f}\n")
    f.write(f"  Min: £{df['price_gbp'].min():.2f}\n")
    f.write(f"  Max: £{df['price_gbp'].max():.2f}\n\n")
    
    f.write("RATING DISTRIBUTION:\n")
    for rating, count in rating_counts.items():
        f.write(f"  {rating} stars: {count} books\n")
    
    if 'in_stock' in df.columns:
        f.write("\nAVAILABILITY:\n")
        stock_counts = df['in_stock'].value_counts()
        f.write(f"  In stock: {stock_counts.get(True, 0)}\n")
        f.write(f"  Out of stock: {stock_counts.get(False, 0)}\n")

print(f" Report saved to: {report_file}")

# ========================================
# SHOW THE PLOT
# ========================================
print("\n" + "-"*60)
print(" ANALYSIS COMPLETE!")
print("-"*60)
print("\n Displaying dashboard...")
print("   Close the plot window to exit.\n")

plt.show()

