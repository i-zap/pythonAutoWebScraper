from flask import Blueprint, render_template, request, jsonify, current_app, send_from_directory
from app.models.mongodb_db import get_db
from app.services.tts_service import TTSService
import os
import re

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    # BBC Home
    db = get_db()
    sections = current_app.config['BBC_SECTIONS'].keys()
    articles_by_section = {}
    
    # We need full_text now so the user can read the article in the modal
    # projection = {'full_text': 0} 
    
    for section in sections:
        articles_by_section[section] = list(db.articles.find(
            {'section': section, 'source': 'BBC'}
            # Removed projection to allow reading full text
        ).sort('published_date', -1).limit(10))
            
    return render_template('index.html', sections=sections, articles=articles_by_section)

@main_bp.route('/mediastack')
def mediastack_page():
    # Now serving NewsData content with 'The Daily Chronicle' layout
    db = get_db()
    query = request.args.get('q')
    sections = ['Home', 'Business', 'Technology', 'Sports']
    articles_by_section = {}
    
    projection = {'full_text': 0}
    
    for section in sections:
        filter_query = {'section': section, 'source': 'NewsData'}
        
        if query:
            # Case-insensitive search in headline or summary
            regex = re.compile(query, re.IGNORECASE)
            filter_query['$or'] = [
                {'headline': {'$regex': regex}},
                {'summary': {'$regex': regex}}
            ]
            
        # Fetch 12 to ensure enough for Hero (1) + Secondary (2) + Grid (9)
        results = list(db.articles.find(filter_query, projection).sort('published_date', -1).limit(12))
        if results:
            articles_by_section[section] = results
            
    return render_template('newsdata_home.html', articles_by_section=articles_by_section, sections=sections)

@main_bp.route('/news/<path:section_name>')
def section_page(section_name):
    db = get_db()
    # Case insensitive match for section name in DB if needed, but usually exact match is better
    # Capitalize first letter to match DB convention
    db_section_name = section_name.capitalize()
    
    projection = {'full_text': 0}
    
    articles = list(db.articles.find(
        {'section': db_section_name, 'source': 'NewsData'},
        projection
    ).sort('published_date', -1).limit(20))
        
    return render_template('newsdata_section.html', section_name=db_section_name, articles=articles)

@main_bp.route('/crypto')
def crypto_page():
    db = get_db()
    articles = list(db.articles.find({'section': 'Crypto', 'source': 'NewsData'})
                    .sort('published_date', -1).limit(15))
        
    return render_template('section.html', section_name='Crypto', articles=articles)


from app.services.newsletter_service import NewsletterService

@main_bp.route('/subscribe', methods=['POST'])
def subscribe():
    db = get_db()
    data = request.json
    email = data.get('email')
    
    if not email:
        return jsonify({"error": "Email is required"}), 400
        
    # 1. Verify Email
    is_valid, msg = NewsletterService.verify_email(email)
    if not is_valid:
        return jsonify({"error": msg}), 400
        
    # 2. Check Database
    existing = db.subscribers.find_one({'email': email})
    if existing:
        return jsonify({"message": "You are already subscribed!"}), 200
        
    # 3. Save to DB
    from datetime import datetime
    db.subscribers.insert_one({
        'email': email,
        'is_verified': True,
        'subscribed_at': datetime.utcnow()
    })
    
    # 4. Send Emails
    NewsletterService.send_welcome_email(email)
    
    return jsonify({"message": "Successfully subscribed! Check your inbox."}), 200

@main_bp.route('/get_audio/<section>')
def get_menu_audio(section):
    db = get_db()
    # Find the latest menu audio for this section in DB
    audio_doc = db.audio_cache.find_one({
        'type': f"menu_{section.lower()}", 
        'section': section
    })
    
    if not audio_doc:
        return jsonify({"error": "No menu audio found in database"}), 404
        
    return jsonify({
        "url": f"data:audio/mp3;base64,{audio_doc['base64_data']}",
        "filename": audio_doc['filename']
    })

@main_bp.route('/compile', methods=['POST'])
def compile_news():
    db = get_db()
    data = request.json
    section = data.get('section')
    indices = data.get('indices') # List of integers
    
    if not section or not indices:
        return jsonify({"error": "Missing section or indices"}), 400
        
    # Get articles from DB
    articles = list(db.articles.find({'section': section, 'daily_index': {'$in': indices}}))
    
    if not articles:
        return jsonify({"error": "No articles found for selected indices"}), 404
        
    # Prepare selections and script
    selections = []
    index_map = {art['daily_index']: art for art in articles}
    for idx in indices:
        if idx in index_map:
            art = index_map[idx]
            selections.append({
                'headline': art['headline'],
                'summary': art.get('summary') or art['headline']
            })
            
    # Check if this exact compilation already exists in cache
    # (Optional, but let's just generate it since user wants it live)
    filename = TTSService.create_compiled_audio(section, selections)
    
    # Fetch it back from DB
    audio_doc = db.audio_cache.find_one({'filename': filename})
    
    if not audio_doc:
         return jsonify({"error": "Failed to retrieve compiled audio"}), 500

    return jsonify({
        "url": f"data:audio/mp3;base64,{audio_doc['base64_data']}",
        "filename": filename
    })