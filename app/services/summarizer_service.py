import google.generativeai as genai
from flask import current_app
from app.models.mongodb_db import get_db
from bson.objectid import ObjectId
import time

class SummarizerService:
    @staticmethod
    def summarize_article(article_doc_id):
        db = get_db()
        article = db.articles.find_one({'_id': ObjectId(article_doc_id)})
        if not article or not article.get('full_text'):
            return None
            
        if article.get('summary'):
            return article['summary']
            
        api_key = current_app.config.get('GEMINI_API_KEY')
        if not api_key:
            paragraphs = article['full_text'].split('\n\n')
            summary = " ".join(paragraphs[:2])
            db.articles.update_one({'_id': ObjectId(article_doc_id)}, {'$set': {'summary': summary}})
            return summary

        try:
            genai.configure(api_key=api_key)
            # Switch to 'gemini-pro' as it is the stable standard model
            model = genai.GenerativeModel('gemini-pro')
            
            prompt = f"""
            You are 'ScrapeSpeak Agentic AI', a professional news anchor.
            Your job is to summarize the following news article for a radio broadcast.
            
            RULES:
            1. Start with a news anchor style hook if appropriate.
            2. Keep the summary between 100 and 150 words.
            3. End with a smooth transition.
            
            Article Title: {article['headline']}
            Content: {article['full_text']}
            """
            
            response = model.generate_content(prompt)
            summary = response.text.strip()
            
            db.articles.update_one({'_id': ObjectId(article_doc_id)}, {'$set': {'summary': summary}})
            return summary
        except Exception as e:
            print(f"Summarization error for '{article['headline'][:30]}': {e}")
            
            # Fallback
            paragraphs = article['full_text'].split('\n\n')
            summary = " ".join(paragraphs[:2])
            db.articles.update_one({'_id': ObjectId(article_doc_id)}, {'$set': {'summary': summary}})
            return summary
            
    @staticmethod
    def summarize_all_pending():
        """
        Summarizes ONLY the top 5 latest articles for each BBC section 
        to conserve API usage.
        """
        db = get_db()
        sections = current_app.config['BBC_SECTIONS'].keys()
        
        for section in sections:
            # Get top 5 latest articles for this section
            latest_articles = list(db.articles.find(
                {'section': section, 'source': 'BBC'}
            ).sort('published_date', -1).limit(5))
            
            for article in latest_articles:
                if not article.get('summary'):
                    print(f"Summarizing ({section}): {article['headline'][:50]}")
                    SummarizerService.summarize_article(article['_id'])
                    time.sleep(5) # Rate limit protection
                else:
                    # Skip if already summarized
                    pass