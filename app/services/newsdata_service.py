import requests
from flask import current_app
from app.models.mongodb_db import get_db
from datetime import datetime
import dateutil.parser
import time

class NewsDataService:
    BASE_URL = "https://newsdata.io/api/1/news"
    
    @staticmethod
    def fetch_news(categories=['top', 'world', 'business', 'technology', 'crypto']):
        api_key = current_app.config.get('NEWSDATA_API_KEY')
        if not api_key:
            print("NewsData API Key not found.")
            return

        for category in categories:
            print(f"Fetching NewsData category: {category}")
            
            # Default params
            params = {
                'apikey': api_key,
                'language': 'en',
                'image': 1,
                'size': 10 
            }
            
            section_name = category.capitalize()

            if category == 'top':
                section_name = 'Latest News'
                params['category'] = 'top'
            elif category == 'world':
                section_name = 'World News'
                params['category'] = 'world'
            elif category == 'business':
                section_name = 'Business'
                params['category'] = 'business'
            elif category == 'technology':
                section_name = 'Technology'
                params['category'] = 'technology'
            elif category == 'crypto':
                section_name = 'Crypto'
                params['q'] = 'crypto' 
                if 'category' in params: del params['category'] # Ensure category is removed for query search
            
            try:
                response = requests.get(NewsDataService.BASE_URL, params=params, timeout=20)
                data = response.json()
                
                if data.get('status') == 'success':
                    results = data.get('results', [])
                    NewsDataService.process_articles(results, section_name)
                    print(f"Saved {len(results)} articles for {section_name}")
                else:
                    print(f"Error fetching {category}: {data}")
                    
            except Exception as e:
                print(f"Exception fetching {category}: {e}")
            
            # Rate limit protection (Free tier 200/day)
            time.sleep(2)

    @staticmethod
    def process_articles(articles_data, section_name):
        db = get_db()
        for item in articles_data:
            url = item.get('link')
            title = item.get('title')
            
            if not url or not title:
                continue
                
            # Check if exists
            existing = db.articles.find_one({'headline': title, 'source': 'NewsData'})
            if existing:
                continue
                
            # Parse date
            published_at = datetime.utcnow()
            if item.get('pubDate'):
                try:
                    published_at = dateutil.parser.parse(item.get('pubDate'))
                    if published_at.tzinfo:
                         published_at = published_at.replace(tzinfo=None)
                except:
                    pass

            description = item.get('description') or item.get('content') or "No summary available."
            image_url = item.get('image_url')

            article_doc = {
                'headline': title,
                'url': url,
                'section': section_name,
                'full_text': description, 
                'summary': description,
                'image_url': image_url,
                'source': 'NewsData',
                'published_date': published_at,
                'daily_index': 0,
                'is_read': False
            }
            
            db.articles.insert_one(article_doc)
