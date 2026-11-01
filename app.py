"""
RPG Campaign Dashboard - Application Entry Point
Alien RPG / Cerberus Protocol Dashboard
"""
from flask import Flask
from src.config import SECRET_KEY, MAX_CONTENT_LENGTH, MAX_FORM_MEMORY_SIZE
from src.views import register_blueprints

def create_app():
    """Application Factory de Flask."""
    app = Flask(__name__)
    app.config['SECRET_KEY'] = SECRET_KEY
    app.secret_key = SECRET_KEY
    app.config['MAX_CONTENT_LENGTH'] = MAX_CONTENT_LENGTH
    app.config['MAX_FORM_MEMORY_SIZE'] = MAX_FORM_MEMORY_SIZE
    
    # Registro de Blueprints, Vistas y Context Processors
    register_blueprints(app)
    
    return app

app = create_app()

if __name__ == '__main__':
    app.run(debug=True, port=5020)
