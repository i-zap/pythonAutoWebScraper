from flask import Flask
from flask_cors import CORS
from .config import Config
from dotenv import load_dotenv
import os

def create_app():
    load_dotenv(override=True) # Override existing env vars
    app = Flask(__name__)
    CORS(app) # Enable CORS for all routes
    app.config.from_object(Config)

    # Initialize Database (SQLAlchemy)
    from .database import init_db
    init_db(app)
    
    # Register Blueprints
    with app.app_context():
        from .routes.main import main_bp
        app.register_blueprint(main_bp)

    return app


    