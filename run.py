from app import create_app

# Gunicorn expects 'app' to be importable from this module
app = create_app()

if __name__ == "__main__":
    app.run(debug=True, port=5000)