import sqlite3
import requests
import os
import json

# Configuration
SQLITE_DB_PATH = 'data/news_reader.db'
# REPLACE WITH YOUR ACTUAL RENDER URL
RENDER_API_URL = "https://pythonautowebscraper.onrender.com/api/sync"
SYNC_KEY = "my-secret-sync-key" # Must match the one in app/routes/main.py or Env Var

def fetch_local_data():
    print(f"Reading from local SQLite: {SQLITE_DB_PATH}...")
    if not os.path.exists(SQLITE_DB_PATH):
        print("Error: Local database not found.")
        return None, None

    conn = sqlite3.connect(SQLITE_DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    # Fetch Articles
    cursor.execute("SELECT * FROM articles")
    articles = [dict(row) for row in cursor.fetchall()]
    
    # Fetch Audio
    cursor.execute("SELECT * FROM audio_cache")
    audio = [dict(row) for row in cursor.fetchall()]
    
    conn.close()
    return articles, audio

def upload_via_api(articles, audio_items):
    print(f"Syncing to Render App: {RENDER_API_URL}...")
    
    payload = {
        "articles": articles,
        "audio": audio_items
    }
    
    try:
        response = requests.post(
            RENDER_API_URL, 
            json=payload,
            headers={'X-Sync-Key': SYNC_KEY},
            timeout=60 # Uploading audio can take time
        )
        
        if response.status_code == 200:
            print("Success:", response.json())
        else:
            print(f"Failed ({response.status_code}):", response.text)
            
    except Exception as e:
        print(f"Connection Error: {e}")

if __name__ == "__main__":
    articles, audio = fetch_local_data()
    if articles or audio:
        print(f"Found {len(articles)} articles and {len(audio)} audio files.")
        upload_via_api(articles, audio)
    else:
        print("No data to upload.")