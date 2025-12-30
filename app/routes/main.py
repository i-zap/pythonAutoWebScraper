from flask import Blueprint, render_template, request, jsonify, current_app, send_from_directory
from app.models.article import Article, db
from app.services.tts_service import TTSService
import os

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    # BBC Home
    sections = current_app.config['BBC_SECTIONS'].keys()
    articles_by_section = {}
    for section in sections:
        articles_by_section[section] = Article.query.filter_by(section=section, source='BBC').order_by(Article.published_date.desc()).limit(10).all()
            
    return render_template('index.html', sections=sections, articles=articles_by_section)

@main_bp.route('/mediastack')
def mediastack_page():
    # Mediastack Home
    sections = current_app.config['MEDIASTACK_SECTIONS']
    articles_by_section = {}
    
    for section in sections:
        # Mediastack uses 'Technology', 'Business', 'World News'
        articles_by_section[section] = Article.query.filter_by(section=section, source='Mediastack')\
            .order_by(Article.published_date.desc()).limit(10).all()
            
    return render_template('mediastack.html', sections=sections, articles_by_section=articles_by_section)


@main_bp.route('/get_audio/<section>')
def get_menu_audio(section):
    # Find the latest menu audio for this section
    audio_folder = current_app.config['AUDIO_FOLDER']
    if not os.path.exists(audio_folder):
        return jsonify({"error": "Audio folder not found"}), 404
        
    files = [f for f in os.listdir(audio_folder) if f.startswith(f"menu_{section.lower()}")]
    if not files:
        return jsonify({"error": "No menu audio found"}), 404
        
    # Sort by time in filename
    files.sort(reverse=True)
    return jsonify({"url": f"/static/audio/{files[0]}"})

@main_bp.route('/compile', methods=['POST'])
def compile_news():
    data = request.json
    section = data.get('section')
    indices = data.get('indices') # List of integers
    
    if not section or not indices:
        return jsonify({"error": "Missing section or indices"}), 400
        
    articles = Article.query.filter_by(section=section).filter(Article.daily_index.in_(indices)).all()
    
    if not articles:
        return jsonify({"error": "No articles found for selected indices"}), 404
        
    # Prepare selections
    selections = []
    # Maintain user order
    index_map = {art.daily_index: art for art in articles}
    for idx in indices:
        if idx in index_map:
            art = index_map[idx]
            selections.append({
                'headline': art.headline,
                'summary': art.summary or art.headline
            })
            
    filename = TTSService.create_compiled_audio(section, selections)
    return jsonify({"url": f"/static/audio/{filename}"})