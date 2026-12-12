import os
import json
import uuid
import time
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
from src.config import DATA_DIR
from src.engines.storage_engine import get_db_connection

USERS_JSON_PATH = os.path.join(DATA_DIR, 'users.json')
_user_table_initialized = False

def init_user_table():
    """Crea la tabla de usuarios en SQLite y asegura el usuario Director inicial."""
    global _user_table_initialized
    if _user_table_initialized:
        return

    conn = get_db_connection()
    try:
        cur = conn.cursor()
        cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id TEXT PRIMARY KEY,
            username TEXT UNIQUE NOT NULL COLLATE NOCASE,
            password_hash TEXT NOT NULL,
            display_name TEXT,
            role TEXT DEFAULT 'player',
            assigned_character_ids TEXT DEFAULT '[]',
            is_active INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_login TIMESTAMP
        );
        """)
        cur.execute("CREATE INDEX IF NOT EXISTS idx_users_username ON users(username);")
        cur.execute("CREATE INDEX IF NOT EXISTS idx_users_role ON users(role);")
        conn.commit()

        # Comprobar si existe al menos un usuario Director
        cur.execute("SELECT COUNT(*) as count FROM users WHERE role = 'director'")
        director_count = cur.fetchone()['count']
        if director_count == 0:
            default_id = f"usr-{uuid.uuid4().hex[:8]}"
            pwd_hash = generate_password_hash("director")
            cur.execute("""
            INSERT INTO users (id, username, password_hash, display_name, role, assigned_character_ids, is_active)
            VALUES (?, ?, ?, ?, ?, ?, 1)
            """, (default_id, "director", pwd_hash, "Director de Juego", "director", "[]"))
            conn.commit()

        _user_table_initialized = True
    finally:
        conn.close()

    # Sincronizar archivo data/users.json
    sync_users_to_json()

def sync_users_to_json():
    """Exporta los usuarios de SQLite hacia data/users.json para persistencia dual."""
    users = _fetch_users_from_db(include_hash=True)
    try:
        with open(USERS_JSON_PATH, 'w', encoding='utf-8') as f:
            json.dump(users, f, indent=2, ensure_ascii=False)
    except Exception as e:
        print(f"[User Engine] Error syncing users.json: {e}")

def _fetch_users_from_db(include_hash=False):
    """Lectura directa de SQLite sin llamadas circulares."""
    conn = get_db_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT * FROM users ORDER BY role DESC, username ASC")
        rows = cur.fetchall()
        result = []
        for r in rows:
            u = dict(r)
            try:
                u['assigned_character_ids'] = json.loads(u.get('assigned_character_ids') or '[]')
            except Exception:
                u['assigned_character_ids'] = []
            if not include_hash:
                u.pop('password_hash', None)
            result.append(u)
        return result
    finally:
        conn.close()

def get_all_users(include_hash=False):
    """Retorna la lista de todos los usuarios registrados."""
    init_user_table()
    return _fetch_users_from_db(include_hash=include_hash)

def get_user_by_id(user_id, include_hash=False):
    """Busca un usuario por su ID único."""
    init_user_table()
    conn = get_db_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT * FROM users WHERE id = ?", (str(user_id),))
        row = cur.fetchone()
        if not row:
            return None
        u = dict(row)
        try:
            u['assigned_character_ids'] = json.loads(u.get('assigned_character_ids') or '[]')
        except Exception:
            u['assigned_character_ids'] = []
        if not include_hash:
            u.pop('password_hash', None)
        return u
    finally:
        conn.close()

def get_user_by_username(username, include_hash=False):
    """Busca un usuario por su nombre de usuario (sin distinción de mayúsculas)."""
    init_user_table()
    conn = get_db_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT * FROM users WHERE username = ?", (username.strip(),))
        row = cur.fetchone()
        if not row:
            return None
        u = dict(row)
        try:
            u['assigned_character_ids'] = json.loads(u.get('assigned_character_ids') or '[]')
        except Exception:
            u['assigned_character_ids'] = []
        if not include_hash:
            u.pop('password_hash', None)
        return u
    finally:
        conn.close()

def authenticate_user(username, password):
    """Autentica las credenciales de un usuario. Retorna el usuario o None si fallan."""
    if not username or not password:
        return None
    user = get_user_by_username(username, include_hash=True)
    if not user:
        return None
    if not user.get('is_active', 1):
        return None
    if not check_password_hash(user['password_hash'], password):
        return None

    # Actualizar last_login
    now_str = time.strftime('%Y-%m-%d %H:%M:%S')
    conn = get_db_connection()
    try:
        cur = conn.cursor()
        cur.execute("UPDATE users SET last_login = ? WHERE id = ?", (now_str, user['id']))
        conn.commit()
    finally:
        conn.close()

    user['last_login'] = now_str
    user.pop('password_hash', None)
    sync_users_to_json()
    return user

def create_user(username, password, display_name=None, role='player', assigned_character_ids=None):
    """Crea un nuevo usuario con contraseña cifrada."""
    init_user_table()
    username = (username or '').strip()
    if not username:
        raise ValueError("El nombre de usuario es obligatorio.")
    if len(username) < 3:
        raise ValueError("El nombre de usuario debe tener al menos 3 caracteres.")
    if not password or len(password) < 4:
        raise ValueError("La contraseña debe tener al menos 4 caracteres.")

    existing = get_user_by_username(username)
    if existing:
        raise ValueError(f"El nombre de usuario '{username}' ya está registrado.")

    role = 'director' if role == 'director' else 'player'
    assigned_ids = assigned_character_ids or []
    if not isinstance(assigned_ids, list):
        assigned_ids = [str(assigned_ids)]
    assigned_ids = [str(x) for x in assigned_ids if str(x).strip()]

    new_id = f"usr-{uuid.uuid4().hex[:8]}"
    pwd_hash = generate_password_hash(password)
    disp_name = display_name.strip() if display_name else username

    conn = get_db_connection()
    try:
        cur = conn.cursor()
        cur.execute("""
        INSERT INTO users (id, username, password_hash, display_name, role, assigned_character_ids, is_active)
        VALUES (?, ?, ?, ?, ?, ?, 1)
        """, (new_id, username, pwd_hash, disp_name, role, json.dumps(assigned_ids)))
        conn.commit()
    finally:
        conn.close()

    sync_users_to_json()
    return get_user_by_id(new_id)

def update_user(user_id, **kwargs):
    """Actualiza los datos de un usuario (nombre, contraseña, rol, personajes asignados, estado)."""
    init_user_table()
    user = get_user_by_id(user_id, include_hash=True)
    if not user:
        raise ValueError("Usuario no encontrado.")

    updates = []
    params = []

    if 'display_name' in kwargs:
        updates.append("display_name = ?")
        params.append(kwargs['display_name'].strip())

    if 'role' in kwargs:
        new_role = 'director' if kwargs['role'] == 'director' else 'player'
        # Evitar dejar el sistema sin ningún director activo
        if user['role'] == 'director' and new_role != 'director':
            all_users = get_all_users()
            active_directors = [u for u in all_users if u['role'] == 'director' and u.get('is_active', 1) and u['id'] != user_id]
            if not active_directors:
                raise ValueError("No se puede revocar el rol de Director al único director activo del sistema.")
        updates.append("role = ?")
        params.append(new_role)

    if 'assigned_character_ids' in kwargs:
        assigned = kwargs['assigned_character_ids']
        if not isinstance(assigned, list):
            assigned = [str(assigned)]
        assigned = [str(x) for x in assigned if str(x).strip()]
        updates.append("assigned_character_ids = ?")
        params.append(json.dumps(assigned))

    if 'is_active' in kwargs:
        active_val = 1 if kwargs['is_active'] else 0
        if user['role'] == 'director' and active_val == 0:
            all_users = get_all_users()
            other_directors = [u for u in all_users if u['role'] == 'director' and u.get('is_active', 1) and u['id'] != user_id]
            if not other_directors:
                raise ValueError("No se puede desactivar al único director activo del sistema.")
        updates.append("is_active = ?")
        params.append(active_val)

    if 'password' in kwargs and kwargs['password']:
        pwd = kwargs['password']
        if len(pwd) < 4:
            raise ValueError("La nueva contraseña debe tener al menos 4 caracteres.")
        updates.append("password_hash = ?")
        params.append(generate_password_hash(pwd))

    if not updates:
        return user

    params.append(user_id)
    sql = f"UPDATE users SET {', '.join(updates)} WHERE id = ?"

    conn = get_db_connection()
    try:
        cur = conn.cursor()
        cur.execute(sql, tuple(params))
        conn.commit()
    finally:
        conn.close()

    sync_users_to_json()
    return get_user_by_id(user_id)

def delete_user(user_id):
    """Elimina un usuario del sistema (no permite borrar al único director)."""
    init_user_table()
    user = get_user_by_id(user_id)
    if not user:
        raise ValueError("Usuario no encontrado.")

    if user['role'] == 'director':
        all_users = get_all_users()
        other_directors = [u for u in all_users if u['role'] == 'director' and u['id'] != user_id]
        if not other_directors:
            raise ValueError("No se puede eliminar al único director del sistema.")

    conn = get_db_connection()
    try:
        cur = conn.cursor()
        cur.execute("DELETE FROM users WHERE id = ?", (user_id,))
        conn.commit()
    finally:
        conn.close()

    sync_users_to_json()
    return True

def get_player_users():
    """Retorna la lista de usuarios activos con rol de jugador."""
    all_users = get_all_users()
    return [u for u in all_users if u.get('role') == 'player' and u.get('is_active', 1)]

def get_player_characters_with_users():
    """
    Retorna todos los personajes configurados como Personajes Jugadores (PJs),
    vinculados con la información del usuario asignado.
    """
    from src.engines.storage_engine import load_json
    chars = load_json('characters.json')
    users = get_all_users()

    # Mapeo de character_id -> usuario asignado
    char_to_user = {}
    for u in users:
        for cid in u.get('assigned_character_ids', []):
            char_to_user[str(cid)] = u

    pcs = []
    for c in chars:
        role = str(c.get('role', ''))
        ctype = str(c.get('type', ''))
        is_pc = bool(c.get('is_pc') or ctype == 'pc' or '(PJ)' in role or c.get('owner_user_id'))
        if is_pc:
            c_copy = dict(c)
            cid = str(c.get('id'))
            assigned_u = char_to_user.get(cid)
            if not assigned_u and c.get('owner_user_id'):
                assigned_u = next((u for u in users if u.get('id') == c.get('owner_user_id')), None)
            c_copy['assigned_user'] = assigned_u
            pcs.append(c_copy)
    return pcs

def is_character_known_by_user(character, user, is_gm=False):
    """
    Determina si un personaje es visible/conocido para un usuario:
    - Director (is_gm=True): siempre True.
    - PJs (is_pc): siempre True (los jugadores conocen a sus compañeros de equipo).
    - NPCs: True si:
      * character.get('known_to_all') es True (público para toda la tripulación).
      * O alguno de los PJs asignados o creados por el usuario está en character.get('known_by') (relación PJ <-> PNJ).
      * Fallback: ID de usuario o username en known_by (retrocompatibilidad).
    """
    if is_gm:
        return True
    if not character:
        return False

    # Comprobar si es un Personaje Jugador (PJ)
    role = str(character.get('role', ''))
    ctype = str(character.get('type', ''))
    if character.get('is_pc') or ctype == 'pc' or '(PJ)' in role:
        return True

    # Comprobar si está marcado como conocido por todo el grupo / tripulación
    if character.get('known_to_all') is True:
        return True

    if not user:
        return False

    known_by = [str(x) for x in character.get('known_by', [])]
    if 'all' in [x.lower() for x in known_by]:
        return True

    # 1. Comprobación basada en Personajes (PJ <-> PNJ)
    user_cids = [str(x) for x in user.get('assigned_character_ids', [])]
    if user.get('character_id') and str(user.get('character_id')) not in user_cids:
        user_cids.append(str(user.get('character_id')))
    for cid in user_cids:
        if cid in known_by:
            return True

    # 2. Fallback de retrocompatibilidad (ID de usuario o username)
    user_id = str(user.get('id', ''))
    username = str(user.get('username', '')).lower()
    if user_id and user_id in known_by:
        return True
    if username and username in [x.lower() for x in known_by]:
        return True

    return False

def sanitize_character_for_player(character):
    """
    Elimina campos confidenciales del Director para que no se filtren a jugadores:
    - secrets
    - gm_info
    - gm_notes
    """
    if not character:
        return character
    c = dict(character)
    c.pop('gm_info', None)
    c.pop('secrets', None)
    c.pop('gm_notes', None)
    return c

def filter_characters_for_user(characters_list, user, is_gm=False):
    """Filtra y sanitiza la lista de personajes según el usuario actual."""
    if is_gm:
        return characters_list

    visible = []
    for c in characters_list:
        if is_character_known_by_user(c, user, is_gm=False):
            visible.append(sanitize_character_for_player(c))
    return visible

