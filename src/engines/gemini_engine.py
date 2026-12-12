import time
from src.config import get_gemini_api_key

try:
    from google import genai
except ImportError:
    genai = None

_client = None

def get_gemini_client():
    """Inicializa de forma perezosa y devuelve el cliente de Gemini."""
    global _client
    if _client is not None:
        return _client
        
    if not genai:
        return None
        
    api_key = get_gemini_api_key()
    if api_key:
        try:
            _client = genai.Client(api_key=api_key)
        except Exception as e:
            print(f"[GeminiEngine] Error al inicializar cliente Gemini: {e}")
            _client = None
    return _client

_TRANSIENT_MARKERS = (
    '503', '429', '500', '502', '504', 'unavailable', 'overloaded',
    'rate limit', 'resource_exhausted', 'deadline', 'timeout', 'try again'
)

def gemini_generate(contents, model='gemini-flash-lite-latest', retries=4):
    """Llama a Gemini con reintentos y backoff exponencial ante errores transitorios.
    Devuelve (texto | None, es_transitorio: bool, error_msg | None).
    """
    client = get_gemini_client()
    if not client:
        return None, False, "Cliente Gemini no configurado o sin API Key válida."
        
    last_err = None
    for attempt in range(retries):
        try:
            resp = client.models.generate_content(model=model, contents=contents)
            return resp.text, False, None
        except Exception as e:
            last_err = str(e)
            transient = any(m in last_err.lower() for m in _TRANSIENT_MARKERS)
            if transient and attempt < retries - 1:
                time.sleep(min(8, 2 ** attempt))  # 1s, 2s, 4s...
                continue
            return None, transient, last_err
    return None, True, last_err
