from flask_sqlalchemy import SQLAlchemy #type: ignore
from datetime import datetime

db = SQLAlchemy()

class Article(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    headline = db.Column(db.String(500), nullable=False)
    url = db.Column(db.String(1000), unique=True, nullable=False)
    section = db.Column(db.String(100), nullable=False)  # e.g., 'Business', 'Culture'
    daily_index = db.Column(db.Integer, nullable=True)  # No. 1, 2, 3... for the day
    full_text = db.Column(db.Text, nullable=True)
    summary = db.Column(db.Text, nullable=True)
    published_date = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Tracking
    is_read = db.Column(db.Boolean, default=False)
    
    # New fields for Mediastack / UI
    image_url = db.Column(db.String(1000), nullable=True)
    source = db.Column(db.String(50), default='BBC') # 'BBC' or 'Mediastack'

    def __repr__(self):
        return f'<Article {self.section} - {self.headline[:30]}...>'
