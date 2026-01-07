import os
import time
import base64
from gtts import gTTS
from flask import current_app
from app.database import db
from app.models.sql_models import AudioCache
from datetime import datetime

class TTSService:
    @staticmethod
    def generate_audio(text, filename_prefix="news", section_name=None):
        audio_folder = current_app.config.get('AUDIO_FOLDER', 'app/static/audio')
        if not os.path.exists(audio_folder):
            os.makedirs(audio_folder)
            
        filename = f"{filename_prefix}_{int(time.time())}.mp3"
        filepath = os.path.join(audio_folder, filename)
        
        try:
            # 1. Generate local file
            tts = gTTS(text=text, lang='en')
            tts.save(filepath)
            
            # 2. Convert to Base64
            with open(filepath, "rb") as audio_file:
                encoded_string = base64.b64encode(audio_file.read()).decode('utf-8')
            
            # 3. Store in SQL (Upsert logic)
            # Check if cache exists for this section/type
            cache_type = filename_prefix
            if section_name:
                existing = AudioCache.query.filter_by(type=cache_type, section=section_name).first()
            else:
                # Compiled audio is unique per generation usually, or overwritten
                 existing = AudioCache.query.filter_by(filename=filename).first()

            if existing:
                existing.filename = filename
                existing.base64_data = encoded_string
                existing.created_at = datetime.utcnow()
                db.session.commit()
            else:
                new_cache = AudioCache(
                    filename=filename,
                    base64_data=encoded_string,
                    section=section_name,
                    type=cache_type
                )
                db.session.add(new_cache)
                db.session.commit()
                
            print(f"Stored audio in DB: {filename} ({len(encoded_string)//1024} KB)")
            
            return filename
        except Exception as e:
            print(f"TTS Error: {e}")
            db.session.rollback()
            return None

    @staticmethod
    def cleanup_fifo(folder):
        pass

    @staticmethod
    def create_menu_audio(section_name, headlines):
        """Creates the 'Headline Menu' audio for a section."""
        intro = f"This is the ScrapeSpeak Agentic AI. In breaking news today in the {section_name} section, here are the top headlines. "
        
        headlines_list = []
        for i, h in enumerate(headlines):
            headlines_list.append(f"Number {i+1}: {h}.")
            
        full_text = intro + " ".join(headlines_list)
        return TTSService.generate_audio(full_text, filename_prefix=f"menu_{section_name.lower()}", section_name=section_name)

    @staticmethod
    def create_compiled_audio(section_name, selections):
        """
        selections: list of dicts with {'headline': ..., 'summary': ...}
        """
        script = "This is the ScrapeSpeak Agentic AI. In breaking news today... "
        
        for item in selections:
            script += f"The headline: {item['headline']}. {item['summary']} "
            
        script += "Thank You have a Great Day Ahead!!!"
        
        return TTSService.generate_audio(script, filename_prefix="compiled", section_name=section_name)