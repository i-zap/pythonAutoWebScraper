import os
import time
from gtts import gTTS
from flask import current_app

class TTSService:
    @staticmethod
    def generate_audio(text, filename_prefix="news"):
        audio_folder = current_app.config['AUDIO_FOLDER']
        if not os.path.exists(audio_folder):
            os.makedirs(audio_folder)
            
        # Clean up FIFO
        TTSService.cleanup_fifo(audio_folder)
        
        filename = f"{filename_prefix}_{int(time.time())}.mp3"
        filepath = os.path.join(audio_folder, filename)
        
        try:
            tts = gTTS(text=text, lang='en')
            tts.save(filepath)
            return filename
        except Exception as e:
            print(f"TTS Error: {e}")
            return None

    @staticmethod
    def cleanup_fifo(folder):
        max_files = current_app.config.get('MAX_AUDIO_FILES', 20)
        files = [os.path.join(folder, f) for f in os.listdir(folder) if f.endswith('.mp3')]
        
        if len(files) >= max_files:
            # Sort by modification time
            files.sort(key=os.path.getmtime)
            # Delete oldest
            for i in range(len(files) - max_files + 1):
                try:
                    os.remove(files[i])
                    print(f"FIFO: Deleted old audio {files[i]}")
                except Exception as e:
                    print(f"Error deleting file: {e}")

    @staticmethod
    def create_menu_audio(section_name, headlines):
        """Creates the 'Headline Menu' audio for a section."""
        intro = f"This is the ScrapeSpeak Agentic AI. In breaking news today in the {section_name} section, here are the top headlines. "
        
        headlines_list = []
        for i, h in enumerate(headlines):
            headlines_list.append(f"Number {i+1}: {h}.")
            
        full_text = intro + " ".join(headlines_list)
        return TTSService.generate_audio(full_text, filename_prefix=f"menu_{section_name.lower()}")

    @staticmethod
    def create_compiled_audio(section_name, selections):
        """
        selections: list of dicts with {'headline': ..., 'summary': ...}
        """
        script = "This is the ScrapeSpeak Agentic AI. In breaking news today... "
        
        for item in selections:
            script += f"The headline: {item['headline']}. {item['summary']} "
            
        script += "Thank You have a Great Day Ahead!!!"
        
        return TTSService.generate_audio(script, filename_prefix="compiled")
