"""
STEP 1: DATA COLLECTION
=======================
In this step, we'll download a books dataset from the internet.
We'll use the Goodreads dataset available on GitHub.
"""

import pandas as pd
import requests
import os

# Create a data folder to store our dataset
if not os.path.exists('data'):
    os.makedirs('data')
    print(" Created 'data' folder")

# URL to a popular books dataset (Goodreads)
# This dataset contains information about 10,000 books
url = "https://raw.githubusercontent.com/zygmuntz/goodbooks-10k/master/books.csv"

print(" Downloading dataset...")

try:
    # Download the data
    response = requests.get(url)
    
    # Save it to our data folder
    with open('data/books.csv', 'wb') as f:
        f.write(response.content)
    
    print(" Dataset downloaded successfully!")
  
    
    # Load the data to verify it worked
    df = pd.read_csv('data/books.csv')
    print(f"\n Dataset shape: {df.shape[0]} rows × {df.shape[1]} columns")
    print("\n Data collection complete!")
    
except Exception as e:
    print(f"Error downloading data: {e}")