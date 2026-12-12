from src.views.dashboard_views import dashboard_bp
from src.views.character_views import character_bp
from src.views.location_views import location_bp
from src.views.object_views import object_bp
from src.views.session_views import session_bp
from src.views.muthur_views import muthur_bp
from src.views.editor_views import editor_bp
from src.views.api_views import api_bp
from src.views.scene_views import scene_bp
from src.views.auth_views import auth_bp
from src.views.user_views import user_bp
from src.views.alien_views import alien_bp
from src.views.campaign_views import campaign_bp
from src.views.context_processors import register_context_processors

def register_blueprints(app):
    """Registra todos los blueprints modulares en la aplicación Flask."""
    blueprints = [
        auth_bp,
        user_bp,
        dashboard_bp,
        character_bp,
        location_bp,
        object_bp,
        session_bp,
        campaign_bp,
        muthur_bp,
        editor_bp,
        api_bp,
        alien_bp,
        scene_bp
    ]
    for bp in blueprints:
        app.register_blueprint(bp)

    # Aliases de endpoints para compatibilidad absoluta con plantillas Jinja
    for rule in list(app.url_map.iter_rules()):
        if '.' in rule.endpoint:
            simple_endpoint = rule.endpoint.split('.', 1)[1]
            if simple_endpoint not in app.view_functions:
                view_fn = app.view_functions[rule.endpoint]
                app.add_url_rule(
                    rule.rule,
                    endpoint=simple_endpoint,
                    view_func=view_fn,
                    methods=rule.methods
                )

    register_context_processors(app)
