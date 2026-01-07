from pymongo import MongoClient
import os
from flask import current_app, g

def get_db():
    # If in a Flask request/app context, use 'g'
    try:
        if 'db' not in g:
            uri = current_app.config.get('MONGO_URI')
            if not uri:
                raise ValueError("No MONGO_URI found in configuration")
            
            # Fix for Render/MongoDB Atlas SSL handshake errors
            import ssl
            import certifi
            
            # Try using certifi first (best practice)
            try:
                client = MongoClient(uri, tlsCAFile=certifi.where())
            except:
                # Fallback to skipping verification if certifi fails
                client = MongoClient(uri, tls=True, tlsAllowInvalidCertificates=True)
            
            db_name = uri.split('/')[-1].split('?')[0] or 'scrapespeak'
            g.db = client[db_name]
        return g.db
    except (RuntimeError, AttributeError):
        # Fallback for background tasks without app context
        # Try to get URI from env directly
        uri = os.environ.get('MONGO_URI')
        if not uri:
             raise ValueError("No MONGO_URI found in environment variables")
        
        # Fix for Render/MongoDB Atlas SSL handshake errors
        import certifi
        try:
            # First try: Standard secure connection
            client = MongoClient(uri, tlsCAFile=certifi.where())
            # Test connection
            client.admin.command('ping')
        except Exception as e:
            print(f"Secure connection failed, retrying with insecure fallback: {e}")
            # Second try: Aggressive insecure fallback
            client = MongoClient(uri, tls=True, tlsAllowInvalidCertificates=True, tlsAllowInvalidHostnames=True)
        
        db_name = uri.split('/')[-1].split('?')[0] or 'scrapespeak'
        return client[db_name]

def close_db(e=None):
    try:
        db = g.pop('db', None)
        if db is not None:
            db.client.close()
    except (RuntimeError, AttributeError):
        pass
