import requests
from app.models.mongodb_db import get_db
from flask import current_app
from datetime import datetime

class NewsDataService:
    BASE_URL = "https://newsdata.io/api/1/latest"
    # Using the key provided in the chat
    API_KEY = "pub_76b6d85e4a0e4b9f85ce2e400892810f" 
    
    @staticmethod
    def fetch_news(category='top'):
        """
        Fetches news from NewsData.io and stores in MongoDB.
        category: 'business', 'technology', 'sports', 'top'
        """
        db = get_db()
        
        # Map 'top' to no category param (or specific one if needed)
        params = {
            'apikey': NewsDataService.API_KEY,
            'language': 'en',
            'country': 'us,gb,in' # Broaden scope to ensure results
        }
        
        if category != 'top':
            params['category'] = category
            
        try:
            print(f"Fetching NewsData for category: {category}...")
            response = requests.get(NewsDataService.BASE_URL, params=params, timeout=20)
            data = response.json()
            
            if data.get('status') != 'success':
                print(f"NewsData API Error: {data.get('results')}")
                return []
                
            articles = data.get('results', [])
            saved_count = 0
            
            for item in articles:
                # Deduplication check
                if db.articles.find_one({'url': item.get('link')}):
                    continue
                    
                # We need images for this UI
                image_url = item.get('image_url')
                
                # Create article document
                article_doc = {
                    'headline': item.get('title'),
                    'url': item.get('link'),
                    'section': category.capitalize() if category != 'top' else 'Home',
                    'full_text': item.get('content') or item.get('description'),
                    'summary': item.get('description'),
                    'image_url': image_url,
                    'source': 'NewsData',
                    'published_date': datetime.utcnow(), # Or parse item['pubDate']
                    'author': item.get('creator', ['Unknown'])[0] if item.get('creator') else 'Unknown',
                    'is_read': False
                }
                
                db.articles.insert_one(article_doc)
                saved_count += 1
                
            print(f"NewsData: Saved {saved_count} new articles for {category}.")
            return articles
            
        except Exception as e:
            print(f"Error fetching NewsData: {e}")
            return []

    @staticmethod
    def fetch_all_categories():
        categories = ['business', 'technology', 'sports', 'top']
        for cat in categories:
            NewsDataService.fetch_news(cat)