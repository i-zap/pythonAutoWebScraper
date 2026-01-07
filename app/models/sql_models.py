from app.database import db
from datetime import datetime

class Article(db.Model):
    __tablename__ = 'articles'
    
    id = db.Column(db.Integer, primary_key=True)
    headline = db.Column(db.String(500), nullable=False)
    url = db.Column(db.String(1000), unique=True, nullable=False)
    section = db.Column(db.String(100), nullable=False)
    source = db.Column(db.String(50), nullable=False) # 'BBC' or 'NewsData'
    
    full_text = db.Column(db.Text)
    summary = db.Column(db.Text)
    image_url = db.Column(db.String(1000))
    author = db.Column(db.String(200))
    
    published_date = db.Column(db.DateTime, default=datetime.utcnow)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_updated = db.Column(db.DateTime, default=datetime.utcnow)
    
    daily_index = db.Column(db.Integer, nullable=True) # For identifying top 1-5 articles
    is_read = db.Column(db.Boolean, default=False)

    def to_dict(self):
        return {
            'headline': self.headline,
            'url': self.url,
            'section': self.section,
            'source': self.source,
            'full_text': self.full_text,
            'summary': self.summary,
            'image_url': self.image_url,
            'published_date': self.published_date
        }

class AudioCache(db.Model):
    __tablename__ = 'audio_cache'
    
    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(255), unique=True, nullable=False)
    base64_data = db.Column(db.Text, nullable=False) # Large text field for base64
    section = db.Column(db.String(100))
    type = db.Column(db.String(50)) # 'menu_business', 'compiled', etc.
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Subscriber(db.Model):
    __tablename__ = 'subscribers'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False)
    is_verified = db.Column(db.Boolean, default=True)
    subscribed_at = db.Column(db.DateTime, default=datetime.utcnow)
