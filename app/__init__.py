from flask import Flask
from .config import Config
from .models.article import db
from dotenv import load_dotenv
import os

def create_app():
    load_dotenv(override=True) # Override existing env vars
    app = Flask(__name__)
    app.config.from_object(Config)

    # Initialize extensions
    db.init_app(app)
    
    # Create tables
    with app.app_context():
        db.create_all()

        # Register Blueprints

        from .routes.main import main_bp

        app.register_blueprint(main_bp)

    

        return app

    