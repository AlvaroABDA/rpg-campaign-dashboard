from flask import Blueprint, render_template, request, jsonify, redirect, url_for
from src.engines.user_engine import (
    get_all_users, get_user_by_id, create_user, update_user, delete_user
)
from src.engines.storage_engine import load_json
from src.views.auth_views import director_required

user_bp = Blueprint('user', __name__)

@user_bp.route('/users')
@director_required
def users():
    all_users = get_all_users()
    characters = load_json('characters.json')
    # Mapeo rápido de id a nombre de personaje
    char_map = {str(c.get('id')): c for c in characters}

    for u in all_users:
        assigned_names = []
        for cid in u.get('assigned_character_ids', []):
            char_obj = char_map.get(str(cid))
            if char_obj:
                assigned_names.append({
                    'id': str(cid),
                    'name': char_obj.get('name', 'Desconocido'),
                    'portrait': char_obj.get('portrait', ''),
                    'role': char_obj.get('role', '')
                })
            else:
                assigned_names.append({'id': str(cid), 'name': f"ID #{cid}", 'portrait': '', 'role': ''})
        u['assigned_characters_details'] = assigned_names

    # Separar personajes de tipo PC para facilitar la asignación
    pcs = [c for c in characters if c.get('is_pc') or str(c.get('type', '')).lower() == 'pc']
    npcs = [c for c in characters if not (c.get('is_pc') or str(c.get('type', '')).lower() == 'pc')]

    return render_template('users.html', users=all_users, characters=characters, pcs=pcs, npcs=npcs)

@user_bp.route('/api/users', methods=['GET'])
@director_required
def api_users_list():
    users_list = get_all_users()
    return jsonify({'success': True, 'users': users_list})

@user_bp.route('/api/user/create', methods=['POST'])
@director_required
def api_user_create():
    data = request.json or {}
    username = data.get('username')
    password = data.get('password')
    display_name = data.get('display_name')
    role = data.get('role', 'player')
    assigned_character_ids = data.get('assigned_character_ids', [])

    try:
        user = create_user(
            username=username,
            password=password,
            display_name=display_name,
            role=role,
            assigned_character_ids=assigned_character_ids
        )
        return jsonify({'success': True, 'user': user})
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': f"Fallo al crear usuario: {str(e)}"}), 500

@user_bp.route('/api/user/<user_id>/update', methods=['POST'])
@director_required
def api_user_update(user_id):
    data = request.json or {}
    try:
        updated = update_user(user_id, **data)
        return jsonify({'success': True, 'user': updated})
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': f"Fallo al actualizar usuario: {str(e)}"}), 500

@user_bp.route('/api/user/<user_id>/delete', methods=['POST'])
@director_required
def api_user_delete(user_id):
    try:
        delete_user(user_id)
        return jsonify({'success': True})
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': f"Fallo al eliminar usuario: {str(e)}"}), 500

