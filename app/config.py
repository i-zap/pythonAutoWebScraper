# Flask Configuration
import os
from dotenv import load_dotenv

load_dotenv(override=True)

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-key-change-this-later'
    SQLALCHEMY_DATABASE_URI = 'sqlite:///' + os.path.join(os.path.abspath(os.path.dirname(__file__)), '../data/news_reader.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Audio config
    AUDIO_FOLDER = os.path.join(os.path.abspath(os.path.dirname(__file__)), 'static/audio')
    MAX_AUDIO_FILES = 20  # FIFO Limit
    
    # BBC Sections
    BBC_SECTIONS = {
        'News': 'https://www.bbc.com/news',
        'Business': 'https://www.bbc.com/business',
        'Innovation': 'https://www.bbc.com/innovation',
        'Culture': 'https://www.bbc.com/culture'
    }
    
    # NewsData.io Categories
    # Mapping 'category' param for the API
    NEWSDATA_CATEGORIES = {
        'Latest': 'top', 
        'World': 'world',
        'Business': 'business',
        'Technology': 'technology',
        'Crypto': 'technology', # Reuse tech for crypto if specific category unavailable, or use query
        'Archives': 'top'
    }

    # API Keys
    GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY')
    OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY')
    NEWSDATA_API_KEY = os.environ.get('NEWSDATA_API_KEY')
    
    # Database Config (PostgreSQL)
    # Default to the provided Supabase URL if not in env (for testing) but prefer env
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or "postgresql://postgres:Cw_qpM&2h/4-XQn@db.ombitbvsvbblgphzefay.supabase.co:5432/postgres"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Newsletter Keys
    ABSTRACT_API_KEY = os.environ.get('ABSTRACT_API_KEY')
    
    # Universal SMTP Settings
    MAIL_SERVER = os.environ.get('MAIL_SERVER')
    MAIL_PORT = int(os.environ.get('MAIL_PORT') or 587)
    MAIL_USE_TLS = os.environ.get('MAIL_USE_TLS') is not None
    MAIL_USERNAME = os.environ.get('MAIL_USERNAME')
    MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD')
    ADMIN_EMAIL = os.environ.get('ADMIN_EMAIL')