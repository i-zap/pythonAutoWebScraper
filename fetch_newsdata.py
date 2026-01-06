from app import create_app
from app.services.newsdata_service import NewsDataService
from datetime import datetime

def run_newsdata_update():
    app = create_app()
    with app.app_context():
        print(f"--- Starting NewsData Update: {datetime.now()} ---")
        
        # Fetch NewsData News
        # Categories mapping to 'Latest News', 'World News', 'Business', 'Technology', 'Crypto'
        print("--- Fetching NewsData ---")
        NewsDataService.fetch_news(categories=['top', 'world', 'business', 'technology', 'crypto'])
        
        print("--- NewsData Update Complete ---")

if __name__ == "__main__":
    run_newsdata_update()
