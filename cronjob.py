from app import create_app
from app.services.scraper_service import ScraperService
from app.services.summarizer_service import SummarizerService
from app.services.mediastack_service import MediastackService
from app.services.tts_service import TTSService
from app.models.article import Article, db
from datetime import datetime

def run_daily_update():
    app = create_app()
    with app.app_context():
        print(f"--- Starting Daily Update: {datetime.now()} ---")
        
        # 1. Scrape BBC News
        print("--- Fetching BBC News ---")
        ScraperService.scrape_all_sections()
        
        # 2. Fetch Mediastack News
        print("--- Fetching Mediastack News ---")
        MediastackService.fetch_news(categories=['technology', 'business', 'politics'])
        
        # 3. Summarize (Only pending ones, Mediastack usually has summaries)
        SummarizerService.summarize_all_pending()
        
        # 4. Generate Menu Audios
        # We need to generate menus for both sets of sections
        all_sections = list(app.config['BBC_SECTIONS'].keys()) + app.config['MEDIASTACK_SECTIONS']
        # Remove duplicates
        all_sections = list(set(all_sections))
        
        for section_name in all_sections:
            # Get latest 10 headlines for this section
            latest_articles = Article.query.filter_by(section=section_name)\
                .order_by(Article.published_date.desc())\
                .limit(10).all()
            
            if latest_articles:
                # Update daily indices
                for i, art in enumerate(reversed(latest_articles)):
                     art.daily_index = i + 1
                db.session.commit()
                
                headlines = [art.headline for art in latest_articles]
                print(f"Generating Menu Audio for {section_name}")
                TTSService.create_menu_audio(section_name, headlines)
        
        print("--- Daily Update Complete ---")

if __name__ == "__main__":
    run_daily_update()
