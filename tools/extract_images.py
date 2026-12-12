"""
Extractor seguro de imagenes Base64 a archivos fisicos en static/uploads/
Con verificacion de integridad via PIL y backup inmutable previo.
"""

import os
import re
import json
import base64
import shutil
import hashlib
from datetime import datetime
from PIL import Image

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
DATA_DIR = os.path.join(BASE_DIR, 'data')
STATIC_DIR = os.path.join(BASE_DIR, 'static')
UPLOADS_DIR = os.path.join(STATIC_DIR, 'uploads')

def slugify(value):
    """Limpia cadenas para usarlas de forma segura en nombres de archivo."""
    if not value:
        return 'unnamed'
    value = re.sub(r'[^\w\s-]', '', str(value).strip().lower())
    value = re.sub(r'[-\s]+', '_', value)
    return value[:40]

def create_backup():
    """Copia todos los JSON de data/ a un directorio sellado de backup."""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    backup_dir = os.path.join(DATA_DIR, 'backups', f'backup_pre_images_{timestamp}')
    os.makedirs(backup_dir, exist_ok=True)
    
    json_files = [f for f in os.listdir(DATA_DIR) if f.endswith('.json')]
    print(f"[BACKUP] Creando copia de seguridad inmutable en: {backup_dir}")
    
    for fname in json_files:
        src = os.path.join(DATA_DIR, fname)
        dst = os.path.join(backup_dir, fname)
        shutil.copy2(src, dst)
        src_size = os.path.getsize(src)
        dst_size = os.path.getsize(dst)
        if src_size != dst_size:
            raise RuntimeError(f"Error de integridad en backup de {fname}: {src_size} != {dst_size}")
        print(f"  ✓ {fname} ({src_size / 1024:.1f} KB) respaldado con exito.")
    
    print("[BACKUP] Todos los archivos originales quedan 100% seguros y respaldados.\n")
    return backup_dir

def decode_and_save_image(b64_str, subfolder, filename_prefix):
    """
    Decodifica una cadena Base64, verifica su formato y la guarda como archivo fisico.
    Retorna la URL relativa si fue exitoso, o None si no era base64 o fallo.
    """
    if not isinstance(b64_str, str) or not b64_str.startswith('data:image'):
        return None
    
    try:
        # Extraer cabecera mime y contenido codificado
        header, encoded = b64_str.split(',', 1)
        mime_match = re.search(r'data:image/([a-zA-Z0-9+.-]+);base64', header)
        if not mime_match:
            ext = 'jpg'
        else:
            raw_ext = mime_match.group(1).lower()
            if 'png' in raw_ext:
                ext = 'png'
            elif 'webp' in raw_ext:
                ext = 'webp'
            elif 'gif' in raw_ext:
                ext = 'gif'
            else:
                ext = 'jpg'
        
        img_bytes = base64.b64decode(encoded)
        if len(img_bytes) == 0:
            print(f"  [AVISO] Imagen vacia en {filename_prefix}, omitiendo.")
            return None
        
        # Calcular hash para evitar duplicados exactos
        content_hash = hashlib.sha1(img_bytes).hexdigest()[:8]
        target_dir = os.path.join(UPLOADS_DIR, subfolder)
        os.makedirs(target_dir, exist_ok=True)
        
        filename = f"{filename_prefix}_{content_hash}.{ext}"
        filepath = os.path.join(target_dir, filename)
        
        # Escribir archivo fisico
        with open(filepath, 'wb') as f:
            f.write(img_bytes)
        
        # Validar integridad con PIL
        try:
            with Image.open(filepath) as img:
                img.verify()
        except Exception as img_err:
            print(f"  [ERROR] Fallo al verificar imagen {filepath}: {img_err}")
            if os.path.exists(filepath):
                os.remove(filepath)
            return None
        
        # Retornar URL para consumo en plantillas y frontend
        web_url = f"/static/uploads/{subfolder}/{filename}"
        return web_url
        
    except Exception as e:
        print(f"  [ERROR] Error decodificando {filename_prefix}: {e}")
        return None

def process_characters():
    filepath = os.path.join(DATA_DIR, 'characters.json')
    if not os.path.exists(filepath):
        return 0
    with open(filepath, 'r', encoding='utf-8') as f:
        chars = json.load(f)
    
    count = 0
    print("[MIGRACION] Procesando Characters...")
    for c in chars:
        cid = c.get('id', 'unk')
        cname = slugify(c.get('name', 'char'))
        
        # 1. Portrait
        if c.get('portrait') and c['portrait'].startswith('data:image'):
            new_url = decode_and_save_image(c['portrait'], 'characters', f"char_{cid}_{cname}_portrait")
            if new_url:
                c['portrait'] = new_url
                count += 1
        
        # 2. Portrait Full
        if c.get('portrait_full') and c['portrait_full'].startswith('data:image'):
            new_url = decode_and_save_image(c['portrait_full'], 'characters', f"char_{cid}_{cname}_full")
            if new_url:
                c['portrait_full'] = new_url
                count += 1
        
        # 3. Gallery Images
        if c.get('gallery_images') and isinstance(c['gallery_images'], list):
            new_gallery = []
            for idx, g_img in enumerate(c['gallery_images']):
                if isinstance(g_img, str) and g_img.startswith('data:image'):
                    new_url = decode_and_save_image(g_img, 'characters', f"char_{cid}_{cname}_gallery_{idx+1}")
                    if new_url:
                        new_gallery.append(new_url)
                        count += 1
                    else:
                        new_gallery.append(g_img)
                else:
                    new_gallery.append(g_img)
            c['gallery_images'] = new_gallery
            
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(chars, f, ensure_ascii=False, indent=2)
    print(f"  -> {count} imagenes migradas en characters.json")
    return count

def process_locations():
    filepath = os.path.join(DATA_DIR, 'locations.json')
    if not os.path.exists(filepath):
        return 0
    with open(filepath, 'r', encoding='utf-8') as f:
        locs = json.load(f)
        
    count = 0
    print("[MIGRACION] Procesando Locations...")
    for l in locs:
        lid = slugify(l.get('id', 'loc'))
        lname = slugify(l.get('name', 'location'))
        
        # 1. Main image
        if l.get('image') and l['image'].startswith('data:image'):
            new_url = decode_and_save_image(l['image'], 'locations', f"loc_{lid}_{lname}_main")
            if new_url:
                l['image'] = new_url
                count += 1
                
        # 2. Env Images
        if l.get('env_images') and isinstance(l['env_images'], list):
            new_envs = []
            for idx, e_img in enumerate(l['env_images']):
                if isinstance(e_img, str) and e_img.startswith('data:image'):
                    new_url = decode_and_save_image(e_img, 'locations', f"loc_{lid}_{lname}_env_{idx+1}")
                    if new_url:
                        new_envs.append(new_url)
                        count += 1
                    else:
                        new_envs.append(e_img)
                else:
                    new_envs.append(e_img)
            l['env_images'] = new_envs

        # 3. Map Images
        if l.get('map_images') and isinstance(l['map_images'], list):
            new_maps = []
            for idx, m_img in enumerate(l['map_images']):
                if isinstance(m_img, str) and m_img.startswith('data:image'):
                    new_url = decode_and_save_image(m_img, 'locations', f"loc_{lid}_{lname}_map_{idx+1}")
                    if new_url:
                        new_maps.append(new_url)
                        count += 1
                    else:
                        new_maps.append(m_img)
                else:
                    new_maps.append(m_img)
            l['map_images'] = new_maps

    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(locs, f, ensure_ascii=False, indent=2)
    print(f"  -> {count} imagenes migradas en locations.json")
    return count

def process_objects():
    filepath = os.path.join(DATA_DIR, 'objects.json')
    if not os.path.exists(filepath):
        return 0
    with open(filepath, 'r', encoding='utf-8') as f:
        objs = json.load(f)
        
    count = 0
    print("[MIGRACION] Procesando Objects...")
    for o in objs:
        oid = o.get('id', 'unk')
        oname = slugify(o.get('name', 'obj'))
        
        # 1. Image
        if o.get('image') and o['image'].startswith('data:image'):
            new_url = decode_and_save_image(o['image'], 'objects', f"obj_{oid}_{oname}")
            if new_url:
                o['image'] = new_url
                count += 1
                
        # 2. Image Full
        if o.get('image_full') and o['image_full'].startswith('data:image'):
            new_url = decode_and_save_image(o['image_full'], 'objects', f"obj_{oid}_{oname}_full")
            if new_url:
                o['image_full'] = new_url
                count += 1

    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(objs, f, ensure_ascii=False, indent=2)
    print(f"  -> {count} imagenes migradas en objects.json")
    return count

def process_scenes():
    filepath = os.path.join(DATA_DIR, 'scenes.json')
    if not os.path.exists(filepath):
        return 0
    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)
        
    scenes = data.get('scenes', []) if isinstance(data, dict) else (data if isinstance(data, list) else [])
    count = 0
    print("[MIGRACION] Procesando Scenes...")
    for s in scenes:
        sid = s.get('id', 'unk')
        sname = slugify(s.get('name', 'scene'))
        
        if s.get('backdrop') and s['backdrop'].startswith('data:image'):
            new_url = decode_and_save_image(s['backdrop'], 'scenes', f"scene_{sid}_{sname}_backdrop")
            if new_url:
                s['backdrop'] = new_url
                count += 1
                
        for idx, c in enumerate(s.get('characters', [])):
            if c.get('portrait') and c['portrait'].startswith('data:image'):
                cname = slugify(c.get('name', 'actor'))
                new_url = decode_and_save_image(c['portrait'], 'scenes', f"scene_{sid}_char_{idx+1}_{cname}")
                if new_url:
                    c['portrait'] = new_url
                    count += 1

    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"  -> {count} imagenes migradas en scenes.json")
    return count

def process_combat():
    filepath = os.path.join(DATA_DIR, 'combat.json')
    if not os.path.exists(filepath):
        return 0
    with open(filepath, 'r', encoding='utf-8') as f:
        combat = json.load(f)
        
    count = 0
    print("[MIGRACION] Procesando Combat...")
    for c in combat.get('combatants', []):
        cid = c.get('id', 'unk')
        cname = slugify(c.get('name', 'combatant'))
        if c.get('portrait') and c['portrait'].startswith('data:image'):
            new_url = decode_and_save_image(c['portrait'], 'characters', f"combat_{cid}_{cname}")
            if new_url:
                c['portrait'] = new_url
                count += 1

    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(combat, f, ensure_ascii=False, indent=2)
    print(f"  -> {count} imagenes migradas en combat.json")
    return count

def main():
    print("=" * 65)
    print("MIGRACION SEGURA DE IMAGENES BASE64 A ARCHIVOS FISICOS")
    print("=" * 65)
    
    # Paso 1: Backup inmutable
    backup_path = create_backup()
    
    # Paso 2 a 6: Extraccion y actualizacion de enlaces
    total = 0
    total += process_characters()
    total += process_locations()
    total += process_objects()
    total += process_scenes()
    total += process_combat()
    
    print("\n" + "=" * 65)
    print(f"RESULTADO: {total} imagenes decodificadas y verificadas con exito.")
    print(f"Archivos fisicos creados en: {UPLOADS_DIR}")
    print(f"Copia de seguridad original preservada en: {backup_path}")
    print("=" * 65)

if __name__ == '__main__':
    main()

