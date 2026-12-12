import uuid
from flask import Blueprint, render_template, request, redirect, url_for
from src.engines.storage_engine import load_json, save_json
from src.views.auth_views import director_required

session_bp = Blueprint('session', __name__)

@session_bp.route('/sessions')
def sessions():
    sessions_list = load_json('sessions.json')
    sessions_list.sort(key=lambda x: int(x.get('session_number', 0)), reverse=True)
    campaign = load_json('campaign.json')
    return render_template('sessions.html', sessions=sessions_list, campaign=campaign)

@session_bp.route('/session/<session_id>')
def session_view(session_id):
    sessions_list = load_json('sessions.json')
    s_data = next((s for s in sessions_list if s.get('id') == session_id), None)
    if not s_data:
        return "Session not found", 404
    return render_template('session.html', session=s_data)

@session_bp.route('/session/<session_id>/edit')
@director_required
def session_edit(session_id):
    sessions_list = load_json('sessions.json')
    if session_id == 'new':
        s_data = None
    else:
        s_data = next((s for s in sessions_list if str(s.get('id')) == session_id), None)
        if not s_data:
            return "Session not found", 404
    return render_template('session_edit.html', session=s_data)

@session_bp.route('/session/save', methods=['POST'])
@director_required
def session_save():
    sessions_list = load_json('sessions.json')
    session_id = request.form.get('id')
    
    if not session_id or session_id == 'new':
        session_id = str(uuid.uuid4())
        session_entry = {"id": session_id}
        sessions_list.append(session_entry)
    else:
        session_entry = next((s for s in sessions_list if str(s.get('id')) == str(session_id)), None)
        if not session_entry:
            session_entry = {"id": session_id}
            sessions_list.append(session_entry)
            
    session_entry['title'] = request.form.get('title', 'Nueva Sesión')
    try:
        session_entry['session_number'] = int(request.form.get('session_number', 0))
    except (ValueError, TypeError):
        session_entry['session_number'] = 0
    session_entry['date'] = request.form.get('date', '')
    session_entry['summary'] = request.form.get('summary', '')
    session_entry['log'] = request.form.get('log', '')
    
    save_json('sessions.json', sessions_list)
    return redirect(url_for('session.sessions'))
