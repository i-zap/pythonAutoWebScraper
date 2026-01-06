from app import create_app
from app.services.scraper_service import ScraperService
from app.services.summarizer_service import SummarizerService
from app.services.mediastack_service import MediastackService
from app.services.tts_service import TTSService
from app.models.mongodb_db import get_db
from datetime import datetime

def run_daily_update():
    app = create_app()
    with app.app_context():
        db = get_db()
        print(f"--- Starting Daily Update: {datetime.now()} ---")
        
        # 1. Scrape BBC News
        print("--- Fetching BBC News ---")
        ScraperService.scrape_all_sections()
        
        # 2. Fetch Mediastack News
        print("--- Fetching Mediastack News ---")
        MediastackService.fetch_news(categories=['technology', 'business', 'politics'])
        
        # 3. Summarize (Only pending ones)
        SummarizerService.summarize_all_pending()
        
        # 4. Generate Menu Audios
        # Getting all sections present in the DB
        all_sections = db.articles.distinct('section')
        
        for section_name in all_sections:
            # Get latest 10 headlines for this section
            latest_articles = list(db.articles.find({'section': section_name})
                                 .sort('published_date', -1)
                                 .limit(10))
            
            if latest_articles:
                # Update daily indices
                # Note: We need to update them in the DB
                for i, art in enumerate(reversed(latest_articles)):
                     db.articles.update_one({'_id': art['_id']}, {'$set': {'daily_index': i + 1}})
                
                headlines = [art['headline'] for art in latest_articles]
                print(f"Generating Menu Audio for {section_name}")
                TTSService.create_menu_audio(section_name, headlines)
        
        print("--- Daily Update Complete ---")

if __name__ == "__main__":
    run_daily_update()
