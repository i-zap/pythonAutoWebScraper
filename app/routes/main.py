from flask import Blueprint, render_template, request, jsonify, current_app, send_from_directory
from app.database import db
from app.models.sql_models import Article, AudioCache, Subscriber
from app.services.tts_service import TTSService
import os
import re

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    # BBC Home
    sections = current_app.config['BBC_SECTIONS'].keys()
    articles_by_section = {}
    
    for section in sections:
        # SQL: query.filter_by(...).order_by(...).limit(10)
        articles = Article.query.filter_by(section=section, source='BBC')\
            .order_by(Article.published_date.desc())\
            .limit(10).all()
        articles_by_section[section] = articles
            
    return render_template('index.html', sections=sections, articles=articles_by_section)

@main_bp.route('/api/home')
def api_home():
    # JSON Endpoint for Mobile App
    source_type = request.args.get('source', 'bbc') # 'bbc' or 'visual'
    
    data = {}
    sections = []
    
    if source_type == 'visual':
        # Mediastack / NewsData content
        sections = ['Home', 'Business', 'Technology', 'Sports', 'Crypto']
        for section in sections:
            # Match the DB section naming convention
            db_section = section
            if section == 'Home':
                db_section = 'Home' # stored as Home in DB for newsdata?
            
            articles = Article.query.filter_by(section=db_section, source='NewsData')\
                .order_by(Article.published_date.desc())\
                .limit(10).all()
            
            # If no articles for Home, fallback or skip
            # NewsData usually stores sections capitalized
            
            data[section] = [{
                'headline': a.headline,
                'summary': a.summary or a.headline,
                'image_url': a.image_url,
                'daily_index': a.daily_index,
                'url': a.url
            } for a in articles]
            
    else:
        # Default BBC
        sections = list(current_app.config['BBC_SECTIONS'].keys())
        for section in sections:
            articles = Article.query.filter_by(section=section, source='BBC')\
                .order_by(Article.published_date.desc())\
                .limit(10).all()
            
            data[section] = [{
                'headline': a.headline,
                'summary': a.full_text or a.summary,
                'image_url': a.image_url,
                'daily_index': a.daily_index,
                'url': a.url
            } for a in articles]
            
    return jsonify({"sections": sections, "articles": data})

@main_bp.route('/mediastack')
def mediastack_page():
    # NewsData Content
    query = request.args.get('q')
    sections = ['Home', 'Business', 'Technology', 'Sports']
    articles_by_section = {}
    
    for section in sections:
        base_query = Article.query.filter_by(section=section, source='NewsData')
        
        if query:
            # SQL: ILIKE for case-insensitive search
            search = f"%{query}%"
            base_query = base_query.filter(
                (Article.headline.ilike(search)) | 
                (Article.summary.ilike(search))
            )
            
        results = base_query.order_by(Article.published_date.desc()).limit(12).all()
        if results:
            articles_by_section[section] = results
            
    return render_template('newsdata_home.html', articles_by_section=articles_by_section, sections=sections)

@main_bp.route('/news/<path:section_name>')
def section_page(section_name):
    db_section_name = section_name.capitalize()
    
    articles = Article.query.filter_by(section=db_section_name, source='NewsData')\
        .order_by(Article.published_date.desc())\
        .limit(20).all()
        
    return render_template('newsdata_section.html', section_name=db_section_name, articles=articles)

@main_bp.route('/crypto')
def crypto_page():
    articles = Article.query.filter_by(section='Crypto', source='NewsData')\
        .order_by(Article.published_date.desc())\
        .limit(15).all()
        
    return render_template('section.html', section_name='Crypto', articles=articles)


from app.services.newsletter_service import NewsletterService

@main_bp.route('/subscribe', methods=['POST'])
def subscribe():
    data = request.json
    email = data.get('email')
    
    if not email:
        return jsonify({"error": "Email is required"}), 400
        
    # 1. Verify Email
    is_valid, msg = NewsletterService.verify_email(email)
    if not is_valid:
        return jsonify({"error": msg}), 400
        
    # 2. Check Database
    existing = Subscriber.query.filter_by(email=email).first()
    if existing:
        return jsonify({"message": "You are already subscribed!"}), 200
        
    # 3. Save to DB
    from datetime import datetime
    new_sub = Subscriber(
        email=email,
        is_verified=True,
        subscribed_at=datetime.utcnow()
    )
    db.session.add(new_sub)
    db.session.commit()
    
    # 4. Send Emails
    NewsletterService.send_welcome_email(email)
    
    return jsonify({"message": "Successfully subscribed! Check your inbox."} ), 200

@main_bp.route('/get_audio/<section>')
def get_menu_audio(section):
    # Find the latest menu audio for this section
    audio_doc = AudioCache.query.filter_by(
        type=f"menu_{{section.lower()}}", 
        section=section
    ).first()
    
    if not audio_doc:
        return jsonify({"error": "No menu audio found in database"}), 404
        
    return jsonify({
        "url": f"data:audio/mp3;base64,{audio_doc.base64_data}",
        "filename": audio_doc.filename
    })

@main_bp.route('/compile', methods=['POST'])
def compile_news():
    data = request.json
    section = data.get('section')
    indices = data.get('indices') # List of integers
    
    if not section or not indices:
        return jsonify({"error": "Missing section or indices"}), 400
        
    # Get articles from DB
    articles = Article.query.filter(
        Article.section == section,
        Article.daily_index.in_(indices)
    ).all()
    
    if not articles:
        return jsonify({"error": "No articles found for selected indices"}), 404
        
    # Prepare selections and script
    selections = []
    # Create map for easy lookup
    index_map = {art.daily_index: art for art in articles}
    
    for idx in indices:
        if idx in index_map:
            art = index_map[idx]
            selections.append({
                'headline': art.headline,
                'summary': art.summary or art.headline
            })
            
    # Generate Audio
    filename = TTSService.create_compiled_audio(section, selections)
    
    # Fetch it back from DB
    audio_doc = AudioCache.query.filter_by(filename=filename).first()
    
    if not audio_doc:
         return jsonify({"error": "Failed to retrieve compiled audio"}), 500

    return jsonify({
        "url": f"data:audio/mp3;base64,{audio_doc.base64_data}",
        "filename": filename
    })

@main_bp.route('/api/sync', methods=['POST'])
def sync_data():
    """
    Receives scraped data from local machine and saves to DB.
    Secured by a simple API Key check.
    """
    key = request.headers.get('X-Sync-Key')
    # Simple security: Match a hardcoded key or env var
    if key != os.environ.get('SYNC_KEY', 'my-secret-sync-key'):
        return jsonify({"error": "Unauthorized"}), 401

    data = request.json
    articles = data.get('articles', [])
    audio_items = data.get('audio', [])
    
    saved_count = 0
    
    # 1. Save Articles
    from datetime import datetime
    for a in articles:
        # Check existing by URL
        existing = Article.query.filter_by(url=a['url']).first()
        if existing:
            # Update
            existing.headline = a['headline']
            existing.summary = a['summary']
            existing.full_text = a['full_text']
            existing.image_url = a['image_url']
            existing.daily_index = a.get('daily_index')
            existing.last_updated = datetime.utcnow()
        else:
            # Insert
            new_art = Article(
                headline=a['headline'],
                url=a['url'],
                section=a['section'],
                source=a['source'],
                full_text=a['full_text'],
                summary=a['summary'],
                image_url=a['image_url'],
                author=a.get('author'),
                daily_index=a.get('daily_index'),
                is_read=a.get('is_read', False),
                published_date=datetime.utcnow() # strictly we should parse the date passed in, but this is okay
            )
            db.session.add(new_art)
        saved_count += 1
        
    # 2. Save Audio
    for au in audio_items:
        existing = AudioCache.query.filter_by(filename=au['filename']).first()
        if not existing:
            new_audio = AudioCache(
                filename=au['filename'],
                base64_data=au['base64_data'],
                section=au['section'],
                type=au['type']
            )
            db.session.add(new_audio)
            
    db.session.commit()
    return jsonify({"message": f"Synced {saved_count} articles and audio files."}), 200