import time
import uuid
import re
from flask import Blueprint, render_template, request, jsonify, redirect, url_for, session
from src.engines.storage_engine import load_json, save_json

scene_bp = Blueprint('scene', __name__)

def hydrate_scene(scene, locations=None, characters=None):
    """
    Enriquece un objeto de escena con la información completa de la localización
    y los detalles de los personajes presentes (nombres, roles, avatares, visibilidad).
    """
    if not scene:
        return None
        
    if locations is None:
        locations = load_json('locations.json')
    if characters is None:
        characters = load_json('characters.json')
        
    loc_id = scene.get('location_id')
    loc = next((l for l in locations if str(l.get('id')) == str(loc_id)), None)
    
    # Resolver imagen de fondo
    backdrop = scene.get('backdrop', '')
    available_backdrops = []
    
    if loc:
        # Añadir imagen principal de la localización si existe
        if loc.get('image'):
            available_backdrops.append({
                'label': f"Imagen principal - {loc.get('name', 'Lugar')}",
                'url': loc.get('image')
            })
        # Añadir imágenes de entorno
        for i, env_img in enumerate(loc.get('env_images', [])):
            available_backdrops.append({
                'label': f"Entorno {i + 1} - {loc.get('name', 'Lugar')}",
                'url': env_img
            })
            
        if not backdrop:
            if loc.get('env_images') and len(loc.get('env_images')) > 0:
                backdrop = loc['env_images'][0]
            elif loc.get('image'):
                backdrop = loc['image']
                
    # Hidratar personajes
    hydrated_characters = []
    scene_char_configs = scene.get('characters', [])
    
    # Mapa de configuración por ID de personaje
    char_config_map = {str(c.get('id')): c for c in scene_char_configs}
    
    for c_id, conf in char_config_map.items():
        char_obj = next((c for c in characters if str(c.get('id')) == str(c_id)), None)
        if char_obj:
            hydrated_characters.append({
                'id': str(char_obj.get('id')),
                'name': char_obj.get('name', 'Desconocido'),
                'role': char_obj.get('role', ''),
                'is_pc': bool(char_obj.get('is_pc', False)),
                'status': char_obj.get('status', 'ACTIVO'),
                'portrait': char_obj.get('portrait', ''),
                'visible': bool(conf.get('visible', True)),
                'current_hp': char_obj.get('current_hp'),
                'stress': char_obj.get('stress', 0),
                'faction': char_obj.get('faction', '')
            })

    # Ordenar primero PJs y luego PNJs, alfabéticamente
    hydrated_characters.sort(key=lambda x: (not x['is_pc'], x['name'].lower()))

    return {
        'id': scene.get('id'),
        'name': scene.get('name', 'Escena sin título'),
        'location_id': loc_id,
        'location_name': loc.get('name', 'LOCALIZACIÓN DESCONOCIDA') if loc else 'DESCONOCIDA',
        'location_status': loc.get('status', '') if loc else '',
        'backdrop': backdrop,
        'available_backdrops': available_backdrops,
        'atmosphere': scene.get('atmosphere', 'normal'),
        'status_badge': scene.get('status_badge', 'ESTADO NORMAL'),
        'characters': hydrated_characters,
        'gm_notes': scene.get('gm_notes', ''),
        'created_at': scene.get('created_at', int(time.time()))
    }

@scene_bp.route('/scenes')
def scenes():
    """Panel de Control de Escenas para el Director de Juego."""
    scenes_data = load_json('scenes.json')
    locations = load_json('locations.json')
    characters = load_json('characters.json')
    campaign = load_json('campaign.json')
    
    scenes_list = scenes_data.get('scenes', [])
    active_scene_id = scenes_data.get('active_scene_id')
    
    # Hidratar todas las escenas para el panel del GM
    hydrated_scenes = [hydrate_scene(s, locations, characters) for s in scenes_list]
    
    return render_template(
        'scenes.html',
        scenes_data=scenes_data,
        scenes=hydrated_scenes,
        active_scene_id=active_scene_id,
        locations=locations,
        characters=characters,
        campaign=campaign
    )

@scene_bp.route('/scenes/display')
def scene_display():
    """
    Vista limpia y cinematográfica de la Escena para los Jugadores.
    Diseñada para proyectarse en pantalla completa en el segundo monitor.
    """
    scenes_data = load_json('scenes.json')
    locations = load_json('locations.json')
    characters = load_json('characters.json')
    campaign = load_json('campaign.json')
    
    active_scene_id = scenes_data.get('active_scene_id')
    active_scene = None
    if active_scene_id:
        active_scene_raw = next((s for s in scenes_data.get('scenes', []) if s.get('id') == active_scene_id), None)
        if active_scene_raw:
            active_scene = hydrate_scene(active_scene_raw, locations, characters)
            
    return render_template(
        'scene_display.html',
        active_scene=active_scene,
        campaign=campaign
    )

# ----------------- APIs DE ESCENAS -----------------

@scene_bp.route('/api/scenes', methods=['GET'])
def api_get_scenes():
    """Retorna todas las escenas con sus configuraciones."""
    scenes_data = load_json('scenes.json')
    locations = load_json('locations.json')
    characters = load_json('characters.json')
    
    hydrated_scenes = [hydrate_scene(s, locations, characters) for s in scenes_data.get('scenes', [])]
    return jsonify({
        'active_scene_id': scenes_data.get('active_scene_id'),
        'scenes': hydrated_scenes
    })

@scene_bp.route('/api/scenes/active', methods=['GET'])
def api_get_active_scene():
    """Retorna la escena actualmente emitida (On Air) con todos sus datos hidratados."""
    scenes_data = load_json('scenes.json')
    active_scene_id = scenes_data.get('active_scene_id')
    
    if not active_scene_id:
        return jsonify({'success': True, 'scene': None})
        
    scene_raw = next((s for s in scenes_data.get('scenes', []) if s.get('id') == active_scene_id), None)
    if not scene_raw:
        return jsonify({'success': True, 'scene': None})
        
    return jsonify({
        'success': True,
        'scene': hydrate_scene(scene_raw)
    })

@scene_bp.route('/api/scenes/set_active', methods=['POST'])
def api_set_active_scene():
    """Establece qué escena se emite en la pantalla de jugadores."""
    data = request.json or {}
    scene_id = data.get('scene_id')
    
    scenes_data = load_json('scenes.json')
    scenes_list = scenes_data.get('scenes', [])
    
    if scene_id is not None and scene_id != "":
        scene_exists = any(s.get('id') == scene_id for s in scenes_list)
        if not scene_exists:
            return jsonify({'success': False, 'error': 'Escena no encontrada'}), 404
            
    scenes_data['active_scene_id'] = scene_id
    save_json('scenes.json', scenes_data)
    
    active_scene = None
    if scene_id:
        scene_raw = next((s for s in scenes_list if s.get('id') == scene_id), None)
        active_scene = hydrate_scene(scene_raw)
        
    return jsonify({
        'success': True,
        'active_scene_id': scene_id,
        'scene': active_scene
    })

@scene_bp.route('/api/scenes/save', methods=['POST'])
def api_save_scene():
    """Crea o actualiza una escena."""
    data = request.json or {}
    scenes_data = load_json('scenes.json')
    scenes_list = scenes_data.get('scenes', [])
    
    scene_id = data.get('id')
    is_new = not scene_id
    
    if is_new:
        scene_id = f"scene_{uuid.uuid4().hex[:8]}"
        scene = {
            'id': scene_id,
            'name': data.get('name', 'Nueva Escena'),
            'location_id': data.get('location_id', ''),
            'backdrop': data.get('backdrop', ''),
            'atmosphere': data.get('atmosphere', 'normal'),
            'status_badge': data.get('status_badge', 'ESTADO OPERACIONAL'),
            'characters': data.get('characters', []),
            'gm_notes': data.get('gm_notes', ''),
            'created_at': int(time.time())
        }
        scenes_list.append(scene)
    else:
        scene = next((s for s in scenes_list if s.get('id') == scene_id), None)
        if not scene:
            return jsonify({'success': False, 'error': 'Escena no encontrada'}), 404
            
        if 'name' in data:
            scene['name'] = data['name']
        if 'location_id' in data:
            scene['location_id'] = data['location_id']
        if 'backdrop' in data:
            scene['backdrop'] = data['backdrop']
        if 'atmosphere' in data:
            scene['atmosphere'] = data['atmosphere']
        if 'status_badge' in data:
            scene['status_badge'] = data['status_badge']
        if 'characters' in data:
            scene['characters'] = data['characters']
        if 'gm_notes' in data:
            scene['gm_notes'] = data['gm_notes']
            
    # Si no hay ninguna escena activa, activar automáticamente la primera
    if not scenes_data.get('active_scene_id') and scenes_list:
        scenes_data['active_scene_id'] = scenes_list[0]['id']
        
    scenes_data['scenes'] = scenes_list
    save_json('scenes.json', scenes_data)
    
    return jsonify({
        'success': True,
        'scene': hydrate_scene(scene),
        'active_scene_id': scenes_data.get('active_scene_id')
    })

@scene_bp.route('/api/scenes/delete/<scene_id>', methods=['POST'])
def api_delete_scene(scene_id):
    """Elimina una escena almacenada."""
    scenes_data = load_json('scenes.json')
    scenes_list = scenes_data.get('scenes', [])
    
    scenes_data['scenes'] = [s for s in scenes_list if s.get('id') != scene_id]
    
    # Si la escena activa era la eliminada, cambiar la activa a la primera disponible o None
    if scenes_data.get('active_scene_id') == scene_id:
        if scenes_data['scenes']:
            scenes_data['active_scene_id'] = scenes_data['scenes'][0]['id']
        else:
            scenes_data['active_scene_id'] = None
            
    save_json('scenes.json', scenes_data)
    return jsonify({'success': True, 'active_scene_id': scenes_data.get('active_scene_id')})

@scene_bp.route('/api/scenes/<scene_id>/toggle_visibility', methods=['POST'])
def api_toggle_character_visibility(scene_id):
    """Alterna la visibilidad de un personaje en la escena (revelar / ocultar)."""
    data = request.json or {}
    char_id = str(data.get('character_id'))
    visible = data.get('visible') # Puede ser boolean o None (para toggle)
    
    scenes_data = load_json('scenes.json')
    scene = next((s for s in scenes_data.get('scenes', []) if s.get('id') == scene_id), None)
    if not scene:
        return jsonify({'success': False, 'error': 'Escena no encontrada'}), 404
        
    char_conf = next((c for c in scene.get('characters', []) if str(c.get('id')) == char_id), None)
    if not char_conf:
        return jsonify({'success': False, 'error': 'Personaje no está en la escena'}), 404
        
    if visible is not None:
        char_conf['visible'] = bool(visible)
    else:
        char_conf['visible'] = not char_conf.get('visible', True)
        
    save_json('scenes.json', scenes_data)
    return jsonify({
        'success': True,
        'scene': hydrate_scene(scene),
        'character_id': char_id,
        'visible': char_conf['visible']
    })

