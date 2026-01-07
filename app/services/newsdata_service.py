import requests
from app.models.mongodb_db import get_db
from datetime import datetime, timedelta

class NewsDataService:
    BASE_URL = "https://newsdata.io/api/1/latest"
    
    @staticmethod
    def fetch_news(category='top'):
        """
        Fetches news from NewsData.io and Smart-Updates MongoDB.
        """
        from flask import current_app
        db = get_db()
        api_key = current_app.config.get('NEWSDATA_API_KEY')
        
        if not api_key:
            print("Error: No NEWSDATA_API_KEY found in config.")
            return []

        params = {
            'apikey': api_key,
            'language': 'en',
            'country': 'us,gb,in'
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
            ops_count = 0
            
            for item in articles:
                url = item.get('link')
                if not url: 
                    continue

                # 1. Smart Check: Get only the fields we need to compare (saves bandwidth)
                existing = db.articles.find_one({'url': url}, {'headline': 1, 'image_url': 1, 'summary': 1})
                
                new_headline = item.get('title')
                new_image = item.get('image_url')
                new_summary = item.get('description')
                new_full_text = item.get('content') or new_summary
                
                # Normalize data
                author_list = item.get('creator')
                author = author_list[0] if author_list and isinstance(author_list, list) else 'Unknown'
                section_name = category.capitalize() if category != 'top' else 'Home'

                if existing:
                    # 2. Update ONLY if something changed (Headline, Image, or Summary)
                    # We check existing values against new values to avoid unnecessary writes
                    needs_update = False
                    update_fields = {}

                    if existing.get('headline') != new_headline:
                        update_fields['headline'] = new_headline
                        needs_update = True
                    
                    if existing.get('image_url') != new_image and new_image:
                        update_fields['image_url'] = new_image
                        needs_update = True
                        
                    if existing.get('summary') != new_summary and new_summary:
                        update_fields['summary'] = new_summary
                        update_fields['full_text'] = new_full_text
                        needs_update = True

                    if needs_update:
                        # Add metadata for the update
                        update_fields['last_updated'] = datetime.utcnow()
                        
                        db.articles.update_one({'_id': existing['_id']}, {'$set': update_fields})
                        print(f"Updated: {new_headline[:30]}...")
                        ops_count += 1
                else:
                    # 3. Insert New Article
                    article_doc = {
                        'headline': new_headline,
                        'url': url,
                        'section': section_name,
                        'full_text': new_full_text,
                        'summary': new_summary,
                        'image_url': new_image,
                        'source': 'NewsData',
                        'published_date': datetime.utcnow(),
                        'author': author,
                        'is_read': False,
                        'created_at': datetime.utcnow()
                    }
                    db.articles.insert_one(article_doc)
                    print(f"Saved: {new_headline[:30]}...")
                    ops_count += 1
            
            print(f"NewsData ({category}): Processed {len(articles)} items, performed {ops_count} DB writes.")
            return articles
            
        except Exception as e:
            print(f"Error fetching NewsData: {e}")
            return []

    @staticmethod
    def cleanup_old_articles(days=30):
        """
        Deletes articles older than 'days' to save MongoDB Free Tier space.
        """
        db = get_db()
        cutoff = datetime.utcnow() - timedelta(days=days)
        result = db.articles.delete_many({'published_date': {'$lt': cutoff}})
        if result.deleted_count > 0:
            print(f"Cleanup: Deleted {result.deleted_count} articles older than {days} days.")

    @staticmethod
    def fetch_all_categories():
        categories = ['business', 'technology', 'sports', 'top']
        for cat in categories:
            NewsDataService.fetch_news(cat)
        
        # Auto-cleanup after fetch to keep DB healthy
        NewsDataService.cleanup_old_articles(days=14) # Aggressive cleanup (14 days) for free tier
