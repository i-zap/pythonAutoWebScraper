import requests
from app.database import db
from app.models.sql_models import Article
from datetime import datetime, timedelta

class NewsDataService:
    BASE_URL = "https://newsdata.io/api/1/latest"
    
    @staticmethod
    def fetch_news(category='top'):
        """
        Fetches news from NewsData.io and Smart-Updates SQL.
        """
        from flask import current_app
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

                # 1. Smart Check
                existing = Article.query.filter_by(url=url).first()
                
                new_headline = item.get('title')
                new_image = item.get('image_url')
                new_summary = item.get('description')
                new_full_text = item.get('content') or new_summary
                
                # Normalize data
                author_list = item.get('creator')
                author = author_list[0] if author_list and isinstance(author_list, list) else 'Unknown'
                section_name = category.capitalize() if category != 'top' else 'Home'
                # Truncate to fit column size if needed
                if author and len(author) > 200: author = author[:200]

                if existing:
                    # 2. Update ONLY if something changed
                    needs_update = False

                    if existing.headline != new_headline:
                        existing.headline = new_headline
                        needs_update = True
                    
                    if existing.image_url != new_image and new_image:
                        existing.image_url = new_image
                        needs_update = True
                        
                    if existing.summary != new_summary and new_summary:
                        existing.summary = new_summary
                        existing.full_text = new_full_text
                        needs_update = True

                    if needs_update:
                        existing.last_updated = datetime.utcnow()
                        db.session.commit()
                        print(f"Updated: {new_headline[:30]}...")
                        ops_count += 1
                else:
                    # 3. Insert New Article
                    new_article = Article(
                        headline=new_headline,
                        url=url,
                        section=section_name,
                        full_text=new_full_text,
                        summary=new_summary,
                        image_url=new_image,
                        source='NewsData',
                        published_date=datetime.utcnow(),
                        author=author,
                        is_read=False
                    )
                    db.session.add(new_article)
                    db.session.commit()
                    print(f"Saved: {new_headline[:30]}...")
                    ops_count += 1
            
            print(f"NewsData ({category}): Processed {len(articles)} items, performed {ops_count} DB writes.")
            return articles
            
        except Exception as e:
            print(f"Error fetching NewsData: {e}")
            db.session.rollback()
            return []

    @staticmethod
    def cleanup_old_articles(days=30):
        """
        Deletes articles older than 'days' to save space.
        """
        try:
            cutoff = datetime.utcnow() - timedelta(days=days)
            deleted_count = Article.query.filter(Article.published_date < cutoff).delete()
            db.session.commit()
            if deleted_count > 0:
                print(f"Cleanup: Deleted {deleted_count} articles older than {days} days.")
        except Exception as e:
            print(f"Cleanup Error: {e}")
            db.session.rollback()

    @staticmethod
    def fetch_all_categories():
        categories = ['business', 'technology', 'sports', 'top']
        for cat in categories:
            NewsDataService.fetch_news(cat)
        
        NewsDataService.cleanup_old_articles(days=14)