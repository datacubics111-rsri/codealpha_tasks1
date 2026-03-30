"""
ADVANCED BOOK SCRAPER
=====================
Scrapes multiple pages from books.toscrape.com
Includes error handling, progress tracking, and multiple export formats

Created by: [YOUR NAME]
Date: [TODAY'S DATE]
"""

import requests
from bs4 import BeautifulSoup
import pandas as pd
import json
import time
from datetime import datetime
import os

class BookScraper:
    """
    A scraper class to extract book data from books.toscrape.com
    """
    
    def __init__(self, base_url="https://books.toscrape.com/"):
        self.base_url = base_url
        self.books_data = []
        
    def get_page(self, url):
        """Fetch a webpage"""
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            return BeautifulSoup(response.content, 'html.parser')
        except Exception as e:
            print(f" Error: {e}")
            return None
    
    def extract_book_data(self, book):
        """Extract data from a single book element"""
        try:
            # Title
            title = book.find('h3').find('a').get('title')
            
            # Price
            price_text = book.find('p', class_='price_color').text
            price = float(price_text.replace('£', '').strip())
            
            # Rating
            rating_map = {'One': 1, 'Two': 2, 'Three': 3, 'Four': 4, 'Five': 5}
            rating_class = book.find('p', class_='star-rating').get('class')[1]
            rating = rating_map.get(rating_class, 0)
            
            # Availability
            avail = book.find('p', class_='instock availability').text.strip()
            in_stock = 'In stock' in avail
            
            return {
                'title': title,
                'price_gbp': price,
                'rating': rating,
                'in_stock': in_stock,
                'availability': avail,
                'scraped_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
        except Exception as e:
            print(f" Error extracting book: {e}")
            return None
    def scrape_page(self, page_num):
        """Scrape a single page"""
        if page_num == 1:
            url = self.base_url
        else:
            url = f"{self.base_url}catalogue/page-{page_num}.html"
        
        print(f" Scraping page {page_num}...", end=" ")
        
        soup = self.get_page(url)
        if not soup:
            return 0
        
        books = soup.find_all('article', class_='product_pod')
        
        for book in books:
            book_data = self.extract_book_data(book)
            if book_data:
                self.books_data.append(book_data)
        
        print(f"✓ Got {len(books)} books")
        return len(books)
    
    def scrape_multiple_pages(self, num_pages=5):
        """Scrape multiple pages"""
        print("-"*60)
        print(f" ADVANCED SCRAPER - Scraping  pages")
        print("-"*60)
        
        for page in range(1, num_pages + 1):
            count = self.scrape_page(page)
            if count == 0:
                break
            time.sleep(1)  # Be polite!
        
        print(f"\n Total books scraped: {len(self.books_data)}")
    
    def save_data(self):
        """Save data in multiple formats"""
        if not self.books_data:
            print(" No data to save!")
            return
        
        os.makedirs('data', exist_ok=True)
        df = pd.DataFrame(self.books_data)
        
        # CSV
        csv_file = 'data/books_advanced.csv'
        df.to_csv(csv_file, index=False)
        print(f" Saved: {csv_file}")
        
        # JSON
        json_file = 'data/books_advanced.json'
        with open(json_file, 'w') as f:
            json.dump(self.books_data, f, indent=2)
        print(f" Saved: {json_file}")
        
        # Excel
        excel_file = 'data/books_advanced.xlsx'
        df.to_excel(excel_file, index=False, engine='openpyxl')
        print(f"Saved: {excel_file}")
    
    def show_statistics(self):
        """Display statistics"""
        df = pd.DataFrame(self.books_data)
        
        print("\n" + "-"*60)
        print(" STATISTICS")
        print("-"*60)
        print(f"Total books: {len(df)}")
        print(f"Average price: £{df['price_gbp'].mean():.2f}")
        print(f"Price range: £{df['price_gbp'].min():.2f} - £{df['price_gbp'].max():.2f}")
        print(f"Average rating: {df['rating'].mean():.2f} stars")
        print(f"\nRating distribution:")
        print(df['rating'].value_counts().sort_index())
        print(f"\nIn stock: {df['in_stock'].sum()} books")
        print("-"*60)

# Run the scraper
if __name__ == "__main__":
    scraper = BookScraper()
    scraper.scrape_multiple_pages(num_pages=5)
    scraper.show_statistics()
    scraper.save_data()
    print("\n Done! Check the 'data' folder for your files.")