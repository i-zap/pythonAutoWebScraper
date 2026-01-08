from google import genai
from flask import current_app
from app.database import db
from app.models.sql_models import Article
import time

class SummarizerService:
    @staticmethod
    def summarize_article(article_id):
        # We assume article_id is the primary key (Integer)
        article = Article.query.get(article_id)
        if not article or not article.full_text:
            return None
            
        if article.summary:
            return article.summary
            
        api_key = current_app.config.get('GEMINI_API_KEY')
        if not api_key:
            paragraphs = article.full_text.split('\n\n')
            summary = " ".join(paragraphs[:2])
            article.summary = summary
            db.session.commit()
            return summary

        try:
            client = genai.Client(api_key=api_key)
            
            prompt = f"""
            You are 'ScrapeSpeak Agentic AI', a professional news anchor.
            Your job is to summarize the following news article for a radio broadcast.
            
            RULES:
            1. Start with a news anchor style hook if appropriate.
            2. Keep the summary between 100 and 150 words.
            3. End with a smooth transition.
            
            Article Title: {article.headline}
            Content: {article.full_text}
            """
            
            # Using the new API call format
            response = client.models.generate_content(
                model='gemini-1.5-flash',
                contents=prompt
            )
            summary = response.text.strip()
            
            article.summary = summary
            db.session.commit()
            return summary
        except Exception as e:
            print(f"Summarization error for '{article.headline[:30]}': {e}")
            
            # Fallback
            paragraphs = article.full_text.split('\n\n')
            summary = " ".join(paragraphs[:2])
            article.summary = summary
            db.session.commit()
            return summary
            
    @staticmethod
    def summarize_all_pending():
        """
        Summarizes ONLY the top 5 latest articles for each BBC section 
        to conserve API usage.
        """
        sections = current_app.config['BBC_SECTIONS'].keys()
        
        for section in sections:
            # Get top 5 latest articles for this section
            latest_articles = Article.query.filter_by(section=section, source='BBC')\
                .order_by(Article.published_date.desc())\
                .limit(5).all()
            
            for article in latest_articles:
                # Force update if it looks like a fallback summary (just paragraphs) or empty
                # Or just update all pending
                print(f"Summarizing ({section}): {article.headline[:50]}")
                SummarizerService.summarize_article(article.id)
                time.sleep(4) # 4s delay = 15 requests/min (Free Tier Limit)
