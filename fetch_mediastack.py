from app import create_app
from app.services.mediastack_service import MediastackService
from datetime import datetime

def run_mediastack_update():
    app = create_app()
    with app.app_context():
        print(f"--- Starting Mediastack Update: {datetime.now()} ---")
        
        # Fetch Mediastack News
        # Categories: Technology, Business, World (General)
        # Limit: 10 per category
        print("--- Fetching Mediastack News (Tech, Business, World) ---")
        MediastackService.fetch_news(categories=['technology', 'business', 'general'], limit=10)
        
        print("--- Mediastack Update Complete ---")

if __name__ == "__main__":
    run_mediastack_update()
