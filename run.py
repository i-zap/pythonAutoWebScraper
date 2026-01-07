from app import create_app
from app.services.scraper_service import ScraperService
from app.services.summarizer_service import SummarizerService
from app.services.newsdata_service import NewsDataService
from app.services.tts_service import TTSService
from app.database import db
from app.models.sql_models import Article
from datetime import datetime

def run_daily_update():
    app = create_app()
    with app.app_context():
        print(f"--- Starting Daily Update: {datetime.now()} ---")
        
        # 1. Scrape BBC News
        print("--- Fetching BBC News ---")
        ScraperService.scrape_all_sections()
        
        # 2. Fetch NewsData News
        print("--- Fetching NewsData ---")
        NewsDataService.fetch_all_categories()
        
        # 3. Summarize
        print("--- Summarizing Articles ---")
        SummarizerService.summarize_all_pending()
        
        # 4. Generate Menu Audios
        # Get distinct sections
        distinct_sections = db.session.query(Article.section).distinct().all()
        all_sections = [r[0] for r in distinct_sections]
        
        for section_name in all_sections:
            if section_name in app.config['BBC_SECTIONS']:
                # Get latest 5 headlines
                latest_articles = Article.query.filter_by(section=section_name, source='BBC')\
                    .order_by(Article.published_date.desc())\
                    .limit(5).all()
                
                if latest_articles:
                    headlines = [art.headline for art in latest_articles]
                    print(f"Generating Menu Audio for {section_name}")
                    TTSService.create_menu_audio(section_name, headlines)
        
        print("--- Daily Update Complete ---")

if __name__ == "__main__":
    run_daily_update()
