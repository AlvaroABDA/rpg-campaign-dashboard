import os
import json

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
DATA_DIR = os.path.join(BASE_DIR, 'data')
CONFIG_DIR = os.path.join(BASE_DIR, 'config')
STATIC_DIR = os.path.join(BASE_DIR, 'static')
TEMPLATES_DIR = os.path.join(BASE_DIR, 'templates')
EXPORT_DIR = os.path.join(BASE_DIR, 'export')

SECRET_KEY = 'alien_rpg_secret_key_cerberus_protocol'
MAX_CONTENT_LENGTH = 150 * 1024 * 1024
MAX_FORM_MEMORY_SIZE = 150 * 1024 * 1024

def get_gemini_api_key():
    """Recupera la API Key de variables de entorno o de config.json."""
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        config_path = os.path.join(BASE_DIR, 'config.json')
        if os.path.exists(config_path):
            try:
                with open(config_path, 'r', encoding='utf-8') as f:
                    config_data = json.load(f)
                    api_key = config_data.get("GEMINI_API_KEY")
            except Exception:
                pass
    if api_key and api_key != "PON_TU_CLAVE_AQUI":
        return api_key
    return None
