import google.generativeai as genai
from flask import current_app
from app.models.article import Article, db

import time

class SummarizerService:
    @staticmethod
    def summarize_article(article_id):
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
            genai.configure(api_key=api_key)
            model = genai.GenerativeModel('gemini-flash-latest')
            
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
            
            response = model.generate_content(prompt)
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
        pending = Article.query.filter(Article.summary == None).all()
        for article in pending:
            print(f"Summarizing: {article.headline[:50]}")
            SummarizerService.summarize_article(article.id)
            time.sleep(5) # Rate limit protection for free tier