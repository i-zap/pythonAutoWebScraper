import requests
from flask import current_app
from app.models.mongodb_db import get_db
from datetime import datetime
import dateutil.parser
import time

class MediastackService:
    BASE_URL = "http://api.mediastack.com/v1/news"
    
    @staticmethod
    def fetch_news(categories=['technology', 'business', 'general'], limit=10):
        api_key = current_app.config.get('MEDIASTACK_API_KEY')
        if not api_key:
            print("Mediastack API Key not found.")
            return

        for category in categories:
            print(f"Fetching Mediastack category: {category}")
            params = {
                'access_key': api_key,
                'categories': category,
                'languages': 'en',
                'limit': limit,
                'sort': 'published_desc'
            }
            
            try:
                response = requests.get(MediastackService.BASE_URL, params=params, timeout=10)
                data = response.json()
                
                if 'data' in data:
                    MediastackService.process_articles(data['data'], category)
                else:
                    print(f"Error fetching {category}: {data}")
                    
            except Exception as e:
                print(f"Exception fetching {category}: {e}")
            
            # Prevent Rate Limiting
            print("Sleeping for 2 seconds to respect API limits...")
            time.sleep(2)

    @staticmethod
    def process_articles(articles_data, category):
        db = get_db()
        # Map category names to display names
        if category == 'general':
            section_name = 'World News'
        else:
            section_name = category.capitalize()
        
        count = 0
        for item in articles_data:
            url = item.get('url')
            title = item.get('title')
            
            if not url or not title:
                continue
                
            # Check if exists
            existing = db.articles.find_one({'url': url})
            if existing:
                continue
                
            # Parse date
            published_at = datetime.utcnow()
            if item.get('published_at'):
                try:
                    published_at = dateutil.parser.parse(item.get('published_at'))
                    if published_at.tzinfo:
                         published_at = published_at.replace(tzinfo=None)
                except:
                    pass

            description = item.get('description') or "No summary available."
            
            article_doc = {
                'headline': title,
                'url': url,
                'section': section_name,
                'full_text': description, 
                'summary': description,
                'image_url': item.get('image'),
                'source': 'Mediastack',
                'published_date': published_at,
                'daily_index': 0,
                'is_read': False
            }
            
            db.articles.insert_one(article_doc)
            count += 1
            
        print(f"Saved {count} articles for {section_name}")

