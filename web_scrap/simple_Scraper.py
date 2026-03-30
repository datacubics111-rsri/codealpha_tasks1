"""
SIMPLE BOOK SCRAPER
===================
Scrapes book data from books.toscrape.com
Created by: [YOUR NAME]
Date: [TODAY'S DATE]
"""

# Import libraries
import requests
from bs4 import BeautifulSoup
import pandas as pd
import time

print("-"*60)
print("SIMPLE BOOK SCRAPER")
print("-"*60)

# The website we're scraping
url = "https://books.toscrape.com/"
print(f"\n Connecting to: {url}")

# Send request to website
try:
    response = requests.get(url, timeout=10)
    print(f" Connection successful! (Status: {response.status_code})")
except Exception as e:
    print(f"Error connecting: {e}")
    exit()

# Parse HTML
soup = BeautifulSoup(response.content, 'html.parser')
print("HTML parsed successfully!")

# Find all books
books = soup.find_all('article', class_='product_pod')
print(f" Found {len(books)} books on the page\n")

# Lists to store data
titles = []
prices = []
ratings = []
availability = []

# Extract data from each book
print(" Extracting book information...\n")

for i, book in enumerate(books, 1):
    # Get title
    title = book.find('h3').find('a').get('title')
    
    # Get price
    price = book.find('p', class_='price_color').text.strip()
    
    # Get rating
    rating_class = book.find('p', class_='star-rating').get('class')[1]
    
    # Get availability
    avail = book.find('p', class_='instock availability').text.strip()
    
    # Add to lists
    titles.append(title)
    prices.append(price)
    ratings.append(rating_class)
    availability.append(avail)
    
   

print(f"\n Extracted {len(titles)} books successfully!")

# Create DataFrame
df = pd.DataFrame({
    'Title': titles,
    'Price': prices,
    'Rating': ratings,
    'Availability': availability
})

# Display first 10 books
print("\n" + "="*60)
print(" FIRST 10 BOOKS:")
print("-"*60)
print(df.head(10).to_string(index=False))

# Save to CSV
filename = 'data/books_simple.csv'
df.to_csv(filename, index=False)
print(f"\n Data saved to: {filename}")

# Show statistics
print("\n" + "-"*60)
print(" STATISTICS:")
print("-"*60)
print(f"Total books: {len(df)}")
print(f"Rating distribution:\n{df['Rating'].value_counts()}")

print("\n Scraping completed successfully!")
print("-"*60)