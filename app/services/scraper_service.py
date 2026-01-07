import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from app.models.mongodb_db import get_db
from flask import current_app #type: ignore
from datetime import datetime

class ScraperService:
    @staticmethod
    def scrape_all_sections():
        sections = current_app.config['BBC_SECTIONS']
        results = {}
        
        for section_name, url in sections.items():
            print(f"Scraping section: {section_name}")
            headlines = ScraperService.scrape_section(section_name, url)
            results[section_name] = headlines
            
        return results

    @staticmethod
    def scrape_section(section_name, section_url):
        db = get_db()
        try:
            response = requests.get(section_url, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find headlines within anchor-inner-wrapper
            wrappers = soup.find_all('div', {'data-testid': 'anchor-inner-wrapper'})
            
            scraped_count = 0
            headlines_found = []
            
            for wrapper in wrappers:
                # Find the anchor tag and h2 within it
                link_tag = wrapper.find('a')
                h2_tag = wrapper.find('h2')
                
                if link_tag and h2_tag and 'href' in link_tag.attrs:
                    headline_text = h2_tag.get_text(strip=True)
                    relative_url = link_tag['href']
                    full_url = urljoin('https://www.bbc.com', relative_url)
                    
                    # Avoid live/video/sport-live pages as per user request
                    if '/live/' in full_url or '/av/' in full_url:
                        continue
                        
                    # Check if already in DB
                    existing = db.articles.find_one({'url': full_url})
                    
                    # Deep scrape content
                    full_content = ScraperService.scrape_article_content(full_url)
                    
                    if not full_content:
                        continue

                    if not existing:
                        article_doc = {
                            'headline': headline_text,
                            'url': full_url,
                            'section': section_name,
                            'full_text': full_content,
                            'daily_index': scraped_count + 1,
                            'image_url': None, 
                            'source': 'BBC',
                            'published_date': datetime.utcnow(),
                            'is_read': False
                        }
                        db.articles.insert_one(article_doc)
                        scraped_count += 1
                        headlines_found.append(headline_text)
                        print(f" Saved: {headline_text[:50]}...")
                    else:
                        # Smart Update: Only update if content changed
                        if existing.get('full_text') != full_content or existing.get('headline') != headline_text:
                            db.articles.update_one(
                                {'_id': existing['_id']},
                                {'$set': {
                                    'full_text': full_content,
                                    'headline': headline_text,
                                    'last_updated': datetime.utcnow()
                                }}
                            )
                            print(f" Updated: {headline_text[:50]}...")
                        
                        headlines_found.append(existing['headline'])
                        scraped_count += 1 # Count towards the 5 limit even if updated
                        
                if scraped_count >= 5: # Limit to 5 new stories per section to avoid API rate limits
                    break
                    
            return headlines_found
        except Exception as e:
            print(f"Error scraping {section_name}: {e}")
            return []

    @staticmethod
    def scrape_article_content(url):
        try:
            response = requests.get(url, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Target: <div data-component="text-block"> all <p> tags
            text_blocks = soup.find_all('div', {'data-component': 'text-block'})
            
            paragraphs = []
            for block in text_blocks:
                p_tags = block.find_all('p')
                for p in p_tags:
                    text = p.get_text(strip=True)
                    if text:
                        paragraphs.append(text)
            
            # Fallback: search for any article p tags if text-block is missing
            if not paragraphs:
                article = soup.find('article')
                if article:
                    p_tags = article.find_all('p')
                    for p in p_tags:
                        text = p.get_text(strip=True)
                        if text:
                            paragraphs.append(text)
                            
            return "\n\n".join(paragraphs) if paragraphs else None
        except Exception as e:
            print(f"Error scraping article at {url}: {e}")
            return None
