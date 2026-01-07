from app import create_app
from app.services.scraper_service import ScraperService
from app.services.summarizer_service import SummarizerService
from app.services.newsdata_service import NewsDataService
from app.services.tts_service import TTSService
from app.models.mongodb_db import get_db
from datetime import datetime

def run_daily_update():
    app = create_app()
    with app.app_context():
        db = get_db()
        print(f"--- Starting Daily Update: {datetime.now()} ---")
        
        # 1. Scrape BBC News (Smart Update - Top 5)
        print("--- Fetching BBC News ---")
        ScraperService.scrape_all_sections()
        
        # 2. Fetch NewsData News (Smart Update)
        print("--- Fetching NewsData ---")
        NewsDataService.fetch_all_categories()
        
        # 3. Summarize (Only Top 5 Pending BBC Articles)
        print("--- Summarizing Articles ---")
        SummarizerService.summarize_all_pending()
        
        # 4. Generate Menu Audios (For BBC Sections)
        # Getting all sections present in the DB
        all_sections = db.articles.distinct('section')
        
        for section_name in all_sections:
            # Skip if not BBC section (optional check, or generate audio for all)
            # For now, let's generate menus for BBC sections primarily
            if section_name in app.config['BBC_SECTIONS']:
                # Get latest 5 headlines for this section
                latest_articles = list(db.articles.find({'section': section_name, 'source': 'BBC'})
                                     .sort('published_date', -1)
                                     .limit(5))
                
                if latest_articles:
                    # Update daily indices
                    for i, art in enumerate(reversed(latest_articles)):
                         db.articles.update_one({'_id': art['_id']}, {'$set': {'daily_index': i + 1}})
                    
                    headlines = [art['headline'] for art in latest_articles]
                    print(f"Generating Menu Audio for {section_name}")
                    TTSService.create_menu_audio(section_name, headlines)
        
        print("--- Daily Update Complete ---")

if __name__ == "__main__":
    run_daily_update()
