from pymongo import MongoClient
import os
from flask import current_app, g
import certifi
import ssl

def get_db():
    # If in a Flask request/app context, use 'g'
    try:
        if 'db' not in g:
            uri = current_app.config.get('MONGO_URI')
            if not uri:
                raise ValueError("No MONGO_URI found in configuration")
            
            # AGGRESSIVE SSL BYPASS
            # We are creating a custom SSL context to force acceptance of legacy/broken certs
            try:
                client = MongoClient(
                    uri, 
                    tls=True, 
                    tlsAllowInvalidCertificates=True,
                    tlsAllowInvalidHostnames=True,
                    ssl_cert_reqs=ssl.CERT_NONE  # Absolute minimal security
                )
            except Exception as e:
                print(f"Standard Client Init Failed: {e}")
                # Last resort fallback
                client = MongoClient(uri)

            db_name = uri.split('/')[-1].split('?')[0] or 'scrapespeak'
            g.db = client[db_name]
        return g.db
    except (RuntimeError, AttributeError):
        # Fallback for background tasks without app context
        uri = os.environ.get('MONGO_URI')
        if not uri:
             raise ValueError("No MONGO_URI found in environment variables")
        
        # AGGRESSIVE SSL BYPASS (Background Context)
        client = MongoClient(
            uri, 
            tls=True, 
            tlsAllowInvalidCertificates=True,
            tlsAllowInvalidHostnames=True,
            ssl_cert_reqs=ssl.CERT_NONE
        )
        
        db_name = uri.split('/')[-1].split('?')[0] or 'scrapespeak'
        return client[db_name]

def close_db(e=None):
    try:
        db = g.pop('db', None)
        if db is not None:
            db.client.close()
    except (RuntimeError, AttributeError):
        pass
