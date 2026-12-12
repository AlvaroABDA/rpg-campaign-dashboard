from flask import Blueprint, render_template, request, session
from src.engines.storage_engine import load_json
from src.views.auth_views import get_current_user
from src.engines.user_engine import filter_characters_for_user

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/')
@dashboard_bp.route('/dashboard')
def dashboard():
    campaign = load_json('campaign.json')
    characters = load_json('characters.json')
    locations = load_json('locations.json')
    combat = load_json('combat.json')

    user = get_current_user()
    is_gm = (user.get('role') == 'director') if user else session.get('is_gm', False)
    if not is_gm:
        characters = filter_characters_for_user(characters, user, is_gm=False)

    return render_template('dashboard.html', campaign=campaign, characters=characters, locations=locations, combat=combat)

@dashboard_bp.route('/search')
def search():
    query = request.args.get('q', '').lower()
    raw_chars = load_json('characters.json')
    user = get_current_user()
    is_gm = (user.get('role') == 'director') if user else session.get('is_gm', False)
    if not is_gm:
        raw_chars = filter_characters_for_user(raw_chars, user, is_gm=False)

    chars = [c for c in raw_chars if query in c.get('name', '').lower() or query in c.get('role', '').lower()]
    locs = [l for l in load_json('locations.json') if query in l.get('name', '').lower()]
    notes = [n for n in load_json('notes.json') if query in n.get('title', '').lower() or query in n.get('content', '').lower()]
    sessions = [s for s in load_json('sessions.json') if query in s.get('title', '').lower() or query in s.get('summary', '').lower() or query in s.get('log', '').lower()]
    
    return render_template('search.html', query=query.upper(), chars=chars, locs=locs, notes=notes, sessions=sessions)

@dashboard_bp.route('/timeline')
def timeline():
    campaign = load_json('campaign.json')
    session_logs = campaign.get('session_logs', [])
    return render_template('timeline.html', logs=session_logs)
