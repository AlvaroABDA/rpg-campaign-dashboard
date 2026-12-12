from functools import wraps
from flask import Blueprint, render_template, request, redirect, url_for, session, jsonify, flash
from src.engines.user_engine import authenticate_user, get_user_by_id

auth_bp = Blueprint('auth', __name__)

def get_current_user():
    """Recupera el usuario actual a partir de la sesión de Flask."""
    user_id = session.get('user_id')
    if not user_id:
        return None
    user = get_user_by_id(user_id)
    if not user or not user.get('is_active', 1):
        session.clear()
        return None
    return user

def login_required(f):
    """Decorador que exige estar autenticado."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        user = get_current_user()
        if not user:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest' or request.is_json:
                return jsonify({'error': 'Autenticación requerida', 'redirect': url_for('auth.login')}), 401
            return redirect(url_for('auth.login', next=request.url))
        return f(*args, **kwargs)
    return decorated_function

def director_required(f):
    """Decorador que exige rol de Director de Juego."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        user = get_current_user()
        # Compatibilidad con override previo si existe
        if not user:
            if session.get('is_gm', False):
                return f(*args, **kwargs)
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest' or request.is_json:
                return jsonify({'error': 'Nivel de acceso Director requerido'}), 403
            return redirect(url_for('auth.login', next=request.url))

        if user.get('role') != 'director':
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest' or request.is_json:
                return jsonify({'error': 'Acceso denegado: se requiere autorización de Director'}), 403
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return decorated_function

def user_can_edit_character(char_id):
    """Verifica si el usuario actual tiene permiso para editar el personaje especificado."""
    user = get_current_user()
    if not user:
        return session.get('is_gm', False)
    if user.get('role') == 'director':
        return True
    assigned = user.get('assigned_character_ids', [])
    return str(char_id) in [str(x) for x in assigned]

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'GET':
        if get_current_user():
            return redirect(url_for('dashboard'))
        return render_template('login.html', next=request.args.get('next', ''))

    username = request.form.get('username', '').strip()
    password = request.form.get('password', '')
    next_url = request.form.get('next') or request.args.get('next') or url_for('dashboard')

    # Opción de acceso como invitado / espectador
    if request.form.get('action') == 'guest':
        session.clear()
        session['role'] = 'guest'
        session['is_gm'] = False
        session['username'] = 'invitado'
        return redirect(next_url)

    user = authenticate_user(username, password)
    if user:
        session['user_id'] = user['id']
        session['username'] = user['username']
        session['role'] = user['role']
        session['is_gm'] = (user['role'] == 'director')
        session['assigned_character_ids'] = user.get('assigned_character_ids', [])
        return redirect(next_url)

    error = "ACCESO DENEGADO // CREDENCIALES NO VÁLIDAS O USUARIO DESACTIVADO"
    return render_template('login.html', error=error, username=username, next=next_url), 401

@auth_bp.route('/logout', methods=['GET', 'POST'])
def logout():
    session.clear()
    return redirect(url_for('auth.login'))

@auth_bp.route('/api/auth/me', methods=['GET'])
def auth_me():
    user = get_current_user()
    if not user:
        return jsonify({
            'authenticated': False,
            'is_gm': session.get('is_gm', False),
            'role': session.get('role', 'anonymous')
        })
    return jsonify({
        'authenticated': True,
        'user': user,
        'is_gm': user.get('role') == 'director'
    })

