import os
import json
import sqlite3
import tempfile
import time
import re
import base64
import hashlib
from src.config import DATA_DIR

DB_PATH = os.path.join(DATA_DIR, 'campaign.db')

def get_db_connection():
    """Retorna una conexión a la base de datos SQLite con row_factory configurado."""
    os.makedirs(DATA_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, timeout=10.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def init_db():
    """Asegura que el esquema de la base de datos SQLite exista."""
    if not os.path.exists(DB_PATH):
        from tools.migrate_json_to_sqlite import init_database, populate_database
        init_database()
        populate_database()
        return

    conn = get_db_connection()
    try:
        cur = conn.cursor()
        cur.execute("""
        CREATE TABLE IF NOT EXISTS characters (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            type TEXT DEFAULT 'npc',
            role TEXT,
            faction TEXT,
            status TEXT DEFAULT 'ACTIVO',
            location TEXT,
            current_hp INTEGER,
            stress INTEGER DEFAULT 0,
            portrait TEXT,
            portrait_full TEXT,
            is_pc INTEGER DEFAULT 0,
            data_json TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """)
        cur.execute("CREATE INDEX IF NOT EXISTS idx_characters_status ON characters(status);")
        cur.execute("CREATE INDEX IF NOT EXISTS idx_characters_location ON characters(location);")
        cur.execute("CREATE INDEX IF NOT EXISTS idx_characters_type ON characters(type);")

        cur.execute("""
        CREATE TABLE IF NOT EXISTS locations (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            type TEXT,
            danger_level TEXT,
            image TEXT,
            data_json TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """)

        cur.execute("""
        CREATE TABLE IF NOT EXISTS objects (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            type TEXT,
            location TEXT,
            owner TEXT,
            image TEXT,
            data_json TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """)
        cur.execute("CREATE INDEX IF NOT EXISTS idx_objects_location ON objects(location);")
        cur.execute("CREATE INDEX IF NOT EXISTS idx_objects_owner ON objects(owner);")

        cur.execute("""
        CREATE TABLE IF NOT EXISTS scenes (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            active INTEGER DEFAULT 0,
            backdrop TEXT,
            data_json TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """)

        cur.execute("""
        CREATE TABLE IF NOT EXISTS combat_state (
            id TEXT PRIMARY KEY,
            active INTEGER DEFAULT 0,
            round INTEGER DEFAULT 1,
            current_turn_index INTEGER DEFAULT 0,
            data_json TEXT NOT NULL,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """)

        cur.execute("""
        CREATE TABLE IF NOT EXISTS key_value_store (
            key TEXT PRIMARY KEY,
            value_json TEXT NOT NULL,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """)
        conn.commit()
    finally:
        conn.close()

# Asegurar tablas al importar
try:
    init_db()
except Exception as e:
    print(f"[StorageEngine] Aviso en init_db: {e}")

def load_json(filename):
    """
    Carga datos desde SQLite como fuente de verdad con fallback a JSON.
    Normaliza arrays y estructuras esperadas por las vistas.
    """
    dict_files = ['campaign.json', 'combat.json', 'scenes.json']
    default_ret = {} if filename in dict_files else []

    try:
        conn = get_db_connection()
        cur = conn.cursor()

        if filename == 'characters.json':
            cur.execute("SELECT data_json FROM characters ORDER BY CAST(id AS INTEGER) ASC, id ASC;")
            rows = cur.fetchall()
            if rows:
                conn.close()
                return [json.loads(r['data_json']) for r in rows]

        elif filename == 'locations.json':
            cur.execute("SELECT data_json FROM locations ORDER BY id ASC;")
            rows = cur.fetchall()
            if rows:
                conn.close()
                locs = [json.loads(r['data_json']) for r in rows]
                for loc in locs:
                    if 'audio_tracks' not in loc:
                        loc['audio_tracks'] = []
                        if loc.get('youtube_audio'):
                            loc['audio_tracks'].append({'name': 'Calma', 'url': loc['youtube_audio']})
                        if loc.get('youtube_audio_tension'):
                            loc['audio_tracks'].append({'name': 'Tensión', 'url': loc['youtube_audio_tension']})
                return locs

        elif filename == 'objects.json':
            cur.execute("SELECT data_json FROM objects ORDER BY id ASC;")
            rows = cur.fetchall()
            if rows:
                conn.close()
                return [json.loads(r['data_json']) for r in rows]

        elif filename == 'scenes.json':
            cur.execute("SELECT id, active, data_json FROM scenes ORDER BY id ASC;")
            rows = cur.fetchall()
            active_id = None
            scenes_list = []
            for r in rows:
                s = json.loads(r['data_json'])
                if r['active']:
                    active_id = r['id']
                scenes_list.append(s)
            conn.close()
            if scenes_list:
                return {
                    "active_scene_id": active_id,
                    "scenes": scenes_list
                }

        elif filename == 'combat.json':
            cur.execute("SELECT data_json FROM combat_state WHERE id = 'current';")
            row = cur.fetchone()
            conn.close()
            if row:
                cdata = json.loads(row['data_json'])
                cdata.setdefault('active', False)
                cdata.setdefault('round', 1)
                cdata.setdefault('current_turn_index', 0)
                cdata.setdefault('combatants', [])
                cdata.setdefault('round_logs', {})
                return cdata

        else:
            key = filename.replace('.json', '')
            cur.execute("SELECT value_json FROM key_value_store WHERE key = ?;", (key,))
            row = cur.fetchone()
            conn.close()
            if row:
                return json.loads(row['value_json'])

    except Exception as sql_err:
        print(f"[StorageEngine] Fallback a JSON por error en SQLite ({filename}): {sql_err}")

    # Fallback transparente al archivo JSON físico
    filepath = os.path.join(DATA_DIR, filename)
    if os.path.exists(filepath):
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if filename == 'locations.json' and isinstance(data, list):
                    for loc in data:
                        if 'audio_tracks' not in loc:
                            loc['audio_tracks'] = []
                            if loc.get('youtube_audio'):
                                loc['audio_tracks'].append({'name': 'Calma', 'url': loc['youtube_audio']})
                            if loc.get('youtube_audio_tension'):
                                loc['audio_tracks'].append({'name': 'Tensión', 'url': loc['youtube_audio_tension']})
                if filename == 'combat.json' and isinstance(data, dict):
                    data.setdefault('active', False)
                    data.setdefault('round', 1)
                    data.setdefault('current_turn_index', 0)
                    data.setdefault('combatants', [])
                    data.setdefault('round_logs', {})
                if filename == 'scenes.json' and isinstance(data, dict):
                    data.setdefault('active_scene_id', None)
                    data.setdefault('scenes', [])
                return data
        except Exception as e:
            print(f"[StorageEngine] Error al leer archivo JSON {filepath}: {e}")
            return default_ret

    if filename == 'combat.json':
        return {"active": False, "round": 1, "current_turn_index": 0, "combatants": [], "round_logs": {}}
    if filename == 'scenes.json':
        return {"active_scene_id": None, "scenes": []}
    return default_ret

def save_json(filename, data):
    """
    Persistencia dual: Guarda inmediatamente en SQLite y actualiza el archivo JSON de forma atómica.
    Garantiza consistencia transaccional y respaldo continuo en disco.
    """
    os.makedirs(DATA_DIR, exist_ok=True)

    # 1. Guardar en SQLite
    try:
        conn = get_db_connection()
        cur = conn.cursor()

        if filename == 'characters.json' and isinstance(data, list):
            new_ids = [str(c.get('id')) for c in data if c.get('id') is not None]
            if new_ids:
                placeholders = ','.join(['?'] * len(new_ids))
                cur.execute(f"DELETE FROM characters WHERE id NOT IN ({placeholders})", new_ids)

            for c in data:
                cid = str(c.get('id'))
                name = c.get('name', 'Sin Nombre')
                role = c.get('role', '')
                faction = c.get('faction', '')
                status = c.get('status', 'ACTIVO')
                loc = c.get('location', '')
                curr_hp = c.get('current_hp')
                stress = c.get('stress', 0)
                portrait = c.get('portrait', '')
                portrait_full = c.get('portrait_full', '')
                is_pc = 1 if (c.get('is_pc') or c.get('type') == 'pc' or '(PJ)' in str(role)) else 0
                ctype = 'creature' if (c.get('type') == 'creature' or 'CRIATURA' in str(faction).upper() or 'CRIATURA' in str(role).upper()) else ('pc' if is_pc else 'npc')

                cur.execute("""
                INSERT OR REPLACE INTO characters 
                (id, name, type, role, faction, status, location, current_hp, stress, portrait, portrait_full, is_pc, data_json, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
                """, (cid, name, ctype, role, faction, status, loc, curr_hp, stress, portrait, portrait_full, is_pc, json.dumps(c, ensure_ascii=False)))
            conn.commit()

        elif filename == 'locations.json' and isinstance(data, list):
            new_ids = [str(l.get('id', l.get('name', ''))) for l in data]
            if new_ids:
                placeholders = ','.join(['?'] * len(new_ids))
                cur.execute(f"DELETE FROM locations WHERE id NOT IN ({placeholders})", new_ids)

            for l in data:
                lid = str(l.get('id', l.get('name', '')))
                name = l.get('name', '')
                ltype = l.get('type', '')
                danger = l.get('danger_level', '')
                image = l.get('image', '')
                cur.execute("""
                INSERT OR REPLACE INTO locations 
                (id, name, type, danger_level, image, data_json, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
                """, (lid, name, ltype, danger, image, json.dumps(l, ensure_ascii=False)))
            conn.commit()

        elif filename == 'objects.json' and isinstance(data, list):
            new_ids = [str(o.get('id', o.get('name', ''))) for o in data]
            if new_ids:
                placeholders = ','.join(['?'] * len(new_ids))
                cur.execute(f"DELETE FROM objects WHERE id NOT IN ({placeholders})", new_ids)

            for o in data:
                oid = str(o.get('id', o.get('name', '')))
                name = o.get('name', '')
                otype = o.get('type', '')
                oloc = o.get('location', '')
                oowner = o.get('owner', '')
                oimg = o.get('image', '')
                cur.execute("""
                INSERT OR REPLACE INTO objects 
                (id, name, type, location, owner, image, data_json, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
                """, (oid, name, otype, oloc, oowner, oimg, json.dumps(o, ensure_ascii=False)))
            conn.commit()

        elif filename == 'scenes.json':
            scenes_list = data.get('scenes', []) if isinstance(data, dict) else (data if isinstance(data, list) else [])
            active_id = data.get('active_scene_id') if isinstance(data, dict) else None
            new_ids = [str(s.get('id', '')) for s in scenes_list]
            if new_ids:
                placeholders = ','.join(['?'] * len(new_ids))
                cur.execute(f"DELETE FROM scenes WHERE id NOT IN ({placeholders})", new_ids)

            for s in scenes_list:
                sid = str(s.get('id', ''))
                sname = s.get('name', '')
                sactive = 1 if sid == active_id else 0
                sbackdrop = s.get('backdrop', '')
                cur.execute("""
                INSERT OR REPLACE INTO scenes 
                (id, name, active, backdrop, data_json, updated_at)
                VALUES (?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
                """, (sid, sname, sactive, sbackdrop, json.dumps(s, ensure_ascii=False)))
            conn.commit()

        elif filename == 'combat.json':
            cur.execute("""
            INSERT OR REPLACE INTO combat_state 
            (id, active, round, current_turn_index, data_json, updated_at)
            VALUES (?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            """, ('current', 1 if data.get('active') else 0, data.get('round', 1), data.get('current_turn_index', 0), json.dumps(data, ensure_ascii=False)))
            conn.commit()

        else:
            key = filename.replace('.json', '')
            cur.execute("""
            INSERT OR REPLACE INTO key_value_store (key, value_json, updated_at)
            VALUES (?, ?, CURRENT_TIMESTAMP)
            """, (key, json.dumps(data, ensure_ascii=False)))
            conn.commit()

        conn.close()
    except Exception as sql_save_err:
        print(f"[StorageEngine] Aviso al guardar en SQLite ({filename}): {sql_save_err}")

    # 2. Guardar en archivo JSON físico con escritura atómica
    filepath = os.path.join(DATA_DIR, filename)
    dir_name = os.path.dirname(filepath)
    temp_fd, temp_path = tempfile.mkstemp(dir=dir_name, prefix=f"{filename}_", suffix=".tmp")
    try:
        with os.fdopen(temp_fd, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        replaced = False
        last_err = None
        for attempt in range(5):
            try:
                os.replace(temp_path, filepath)
                replaced = True
                break
            except PermissionError as pe:
                last_err = pe
                time.sleep(0.04 * (attempt + 1))

        if not replaced and last_err:
            raise last_err
    except Exception as e:
        if os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except OSError:
                pass
        raise e

def clean_for_llm(data):
    """Elimina campos pesados de imágenes y blobs antes de alimentar al modelo de IA."""
    if isinstance(data, dict):
        cleaned = {}
        for k, v in data.items():
            if k in ['portrait', 'portrait_full', 'gallery_images', 'env_images', 'map_images', 'image', 'image_full']:
                continue
            cleaned[k] = clean_for_llm(v)
        return cleaned
    elif isinstance(data, list):
        return [clean_for_llm(item) for item in data]
    else:
        return data

def save_base64_as_file(b64_str, subfolder='general', prefix='upload'):
    """Si la cadena es data:image, la guarda en static/uploads/{subfolder}/ y retorna su URL relativa."""
    if not isinstance(b64_str, str) or not b64_str.startswith('data:image'):
        return b64_str
    try:
        header, encoded = b64_str.split(',', 1)
        mime_match = re.search(r'data:image/([a-zA-Z0-9+.-]+);base64', header)
        raw_ext = mime_match.group(1).lower() if mime_match else 'jpg'
        ext = 'png' if 'png' in raw_ext else ('webp' if 'webp' in raw_ext else ('gif' if 'gif' in raw_ext else 'jpg'))

        img_bytes = base64.b64decode(encoded)
        if not img_bytes:
            return b64_str

        content_hash = hashlib.sha1(img_bytes).hexdigest()[:8]
        static_uploads = os.path.join(os.path.dirname(DATA_DIR), 'static', 'uploads', subfolder)
        os.makedirs(static_uploads, exist_ok=True)

        clean_prefix = re.sub(r'[^\w-]', '_', prefix)[:30]
        filename = f"{clean_prefix}_{content_hash}.{ext}"
        filepath = os.path.join(static_uploads, filename)

        with open(filepath, 'wb') as f:
            f.write(img_bytes)

        return f"/static/uploads/{subfolder}/{filename}"
    except Exception as e:
        print(f"[StorageEngine] Error guardando imagen base64: {e}")
        return b64_str

def query_sql(query, params=()):
    """Ejecuta una consulta SQL SELECT y retorna una lista de diccionarios."""
    conn = get_db_connection()
    try:
        cur = conn.cursor()
        cur.execute(query, params)
        rows = cur.fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()

def execute_sql(query, params=()):
    """Ejecuta una sentencia SQL (INSERT, UPDATE, DELETE) y confirma los cambios."""
    conn = get_db_connection()
    try:
        cur = conn.cursor()
        cur.execute(query, params)
        conn.commit()
        return cur.rowcount
    finally:
        conn.close()
