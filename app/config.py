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
    
    MEDIASTACK_SECTIONS = ['Technology', 'Business', 'World News']
    
    # API Keys (Users should set these in environment variables)
    GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY')
    OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY')
    MEDIASTACK_API_KEY = os.environ.get('MEDIASTACK_API_KEY')
