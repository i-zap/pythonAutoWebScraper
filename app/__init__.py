from flask import Flask
from .config import Config
from dotenv import load_dotenv
import os

def create_app():
    load_dotenv(override=True) # Override existing env vars
    app = Flask(__name__)
    app.config.from_object(Config)

    # Initialize MongoDB teardown
    from .models.mongodb_db import close_db
    app.teardown_appcontext(close_db)
    
    # Register Blueprints
    with app.app_context():
        from .routes.main import main_bp
        app.register_blueprint(main_bp)

    return app


    