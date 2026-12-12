from flask import session
from src.views.auth_views import get_current_user, user_can_edit_character
from src.engines.user_engine import get_player_users, is_character_known_by_user, get_player_characters_with_users

def get_location_stability_label(value):
    labels = {
        10: "Perfecto", 9: "Normal", 8: "Estable", 7: "Degradado",
        6: "Inestable", 5: "Problemático", 4: "Deteriorado",
        3: "Peligroso", 2: "Ruinoso", 1: "Perdido"
    }
    try:
        return labels.get(int(value), "Desconocido").upper()
    except Exception:
        return "DESCONOCIDO"

def get_colony_stability_label(value):
    labels = {
        10: "Todo en orden", 9: "Normalidad", 8: "Inquietud", 7: "Tensión",
        6: "Alerta", 5: "Crisis", 4: "Desorden",
        3: "Pánico", 2: "Colapso", 1: "Colonia perdida"
    }
    try:
        return labels.get(int(value), "Desconocido").upper()
    except Exception:
        return "DESCONOCIDO"

def inject_auth_context():
    """Inyecta el usuario actual y el estado de Director en todas las plantillas Jinja."""
    user = get_current_user()
    is_gm = False
    if user:
        is_gm = (user.get('role') == 'director')
    else:
        is_gm = session.get('is_gm', False)
    return dict(current_user=user, is_gm=is_gm)

def register_context_processors(app):
    """Registra procesadores de contexto y funciones globales para Jinja."""
    app.jinja_env.globals.update(
        get_location_stability_label=get_location_stability_label,
        get_colony_stability_label=get_colony_stability_label,
        can_edit_character=user_can_edit_character,
        get_current_user=get_current_user,
        get_player_users=get_player_users,
        get_player_characters=get_player_characters_with_users,
        is_character_known_by_user=is_character_known_by_user
    )
    app.context_processor(inject_auth_context)
