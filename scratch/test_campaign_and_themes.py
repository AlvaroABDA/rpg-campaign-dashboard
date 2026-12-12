import os
import sys
import json

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import app
from src.engines.storage_engine import load_json
from src.engines.muthr_engine import build_muthr_prompt

def test_campaign_hub_and_themes():
    client = app.test_client()

    print("=== TEST 1: Verificar Nuevo Estilo 'ALIEN GLASS' ===")
    res = client.get('/dashboard')
    assert res.status_code == 200
    html = res.data.decode('utf-8')
    assert 'theme-alien-glass.css' in html, "Falta CSS de Alien Glass en base.html"
    assert 'id="btn-theme-alien"' in html, "Falta botón ALIEN GLASS en base.html"
    assert 'ALIEN GLASS' in html, "Falta texto ALIEN GLASS en base.html"
    print("✓ Test 1 pasado: Estilo ALIEN GLASS cargado en base.html y selector activo.")

    print("\n=== TEST 2: Acceso a /campaign como JUGADOR (Asier) ===")
    with client.session_transaction() as sess:
        sess['user_id'] = 'usr-97e33a45'
        sess['is_gm'] = False

    res = client.get('/campaign')
    assert res.status_code == 200
    html = res.data.decode('utf-8')

    # Debe ver lo público y hechos ya ocurridos
    assert 'SITUACIÓN PÚBLICA DEL SECTOR Y LA COLONIA' in html
    assert 'REGISTRO DE HECHOS OCURRIDOS // HISTORIAL COLONIAL' in html
    assert 'HECHOS YA OCURRIDOS' in html
    assert 'DÍA 10' in html  # Hito público 1 (ocurrido)
    assert 'Aterrizaje forzoso del transporte de descenso' in html

    # NUNCA debe ver hitos futuros, aunque sean públicos (Regla de hechos ya ocurridos):
    assert 'PROTOCOLO DE INSPECCIÓN' not in html.upper(), "ERROR: Hito futuro público expuesto a jugador!"

    # NO debe ver secretos ni herramientas de GM
    assert '<div id="pane-gm"' not in html, "ERROR: Panel de secretos del GM expuesto a jugador!"
    assert 'id="tabBtn_gm"' not in html, "ERROR: Botón de pestaña GM expuesto a jugador!"
    assert 'GUÍA DEL DIRECTOR & IA ASISTENTE' not in html
    assert 'edit_lore_secret' not in html
    assert 'edit_gm_intentions' not in html
    assert 'edit_gm_ai_directives' not in html
    assert 'Fallo crítico en condensadores de oxígeno' not in html, "ERROR: Evento clasificado expuesto a jugador!"
    assert 'Ruptura de contención biológica' not in html, "ERROR: Evento clasificado expuesto a jugador!"
    assert 'btnToggleContextEdit' not in html, "ERROR: Botón editar expuesto a jugador!"
    assert '+ PROGRAMAR NUEVO HITO' not in html
    assert 'calendarMonthGrid' not in html, "ERROR: Cuadrícula de agenda mensual expuesta a jugador!"
    assert 'btnSetAsCurrentDay' not in html, "ERROR: Control de salto temporal expuesto a jugador!"
    print("✓ Test 2 pasado: Jugador ve ÚNICAMENTE hechos ya ocurridos, sin secretos, sin hitos futuros y sin agenda del GM.")

    print("\n=== TEST 3: Acceso y Gestión en /campaign como DIRECTOR ===")
    with client.session_transaction() as sess:
        sess['user_id'] = 'usr-6b69a876'
        sess['is_gm'] = True

    res = client.get('/campaign')
    assert res.status_code == 200
    html = res.data.decode('utf-8')

    # Director ve todo, incluyendo la agenda móvil interactiva de meses y días
    assert 'AGENDA DE MESES & HITOS' in html
    assert 'calendarMonthGrid' in html
    assert 'agendaDayEventsList' in html
    assert 'btnSetAsCurrentDay' in html
    assert 'PASO DEL TIEMPO:' in html
    assert 'PROTOCOLO DE INSPECCIÓN TRIMESTRAL' in html.upper()  # Hito futuro público
    assert '<div id="pane-gm"' in html
    assert 'id="tabBtn_gm"' in html
    assert 'GUÍA DEL DIRECTOR & IA ASISTENTE' in html
    assert 'edit_lore_secret' in html
    assert 'edit_gm_intentions' in html
    assert 'edit_gm_ai_directives' in html
    assert 'FALLO CRÍTICO EN CONDENSADORES DE OXÍGENO' in html.upper()  # Evento secreto
    assert 'btnToggleContextEdit' in html
    assert '+ PROGRAMAR NUEVO HITO' in html
    print("✓ Test 3.1 pasado: Director tiene acceso completo a los 3 paneles, agenda móvil interactiva y eventos clasificados.")

    # Test API: Actualizar contexto
    res = client.post('/api/campaign/update_context', json={
        'name': 'TAU CETI PRIME',
        'chapter': '03',
        'public_synopsis': 'Expedición de rescate activa tras la caída de Talos I.',
        'public_situation': 'Sector en alerta máxima por tormentas de iones y escasez de filtros.'
    })
    assert res.status_code == 200
    assert res.get_json().get('success') is True

    camp = load_json('campaign.json')
    assert camp.get('name') == 'TAU CETI PRIME'
    assert camp.get('chapter') == '03'
    print("✓ Test 3.2 pasado: API /api/campaign/update_context guarda correctamente.")

    # Test API: Actualizar intenciones del GM y directivas IA
    res = client.post('/api/campaign/update_gm_guide', json={
        'gm_intentions': 'Obligar a los jugadores a negociar con los supervivientes amotinados.',
        'gm_ai_directives': 'MU/TH/UR debe sugerir fallos intermitentes de energía en el laboratorio.',
        'lore_secret': 'La reina xenomorfa está en letargo bajo el pozo geotérmico.'
    })
    assert res.status_code == 200
    assert res.get_json().get('success') is True

    camp = load_json('campaign.json')
    assert 'Obligar a los jugadores' in camp.get('gm_intentions')
    assert 'reina xenomorfa' in camp.get('lore_secret')
    print("✓ Test 3.3 pasado: API /api/campaign/update_gm_guide guarda intenciones y secretos del DJ.")

    # Test API: Control temporal fijando fecha directa (año, mes, día)
    res = client.post('/api/campaign/update_time', json={
        'current_year': 2145,
        'current_month': 11,
        'current_day': 17
    })
    assert res.status_code == 200
    data = res.get_json()
    assert data.get('current_day') == 17
    assert data.get('current_month') == 11
    assert data.get('current_year') == 2145
    print("✓ Test 3.4 pasado: API /api/campaign/update_time fija fecha colonial exacta correctamente.")

    # Test API: Control temporal (+1 Día)
    res = client.post('/api/campaign/update_time', json={'delta_day': 1})
    assert res.status_code == 200
    data = res.get_json()
    assert data.get('current_day') == 18
    print("✓ Test 3.5 pasado: API /api/campaign/update_time avanza día colonial correctamente.")

    # Reset a día 17
    cur_day = 17
    client.post('/api/campaign/update_time', json={'current_day': cur_day})

    # Test API: Crear nuevo hito en el calendario con año, mes y día
    res = client.post('/api/campaign/calendar/event/save', json={
        'id': 'new',
        'year': 2145,
        'month': 11,
        'day': cur_day + 5,
        'cycle': 'Ciclo 06 // Turno Gamma',
        'title': 'Eclipse magnético planetario',
        'description': 'Interrupción temporal de todos los sensores periféricos durante 4 horas.',
        'type': 'weather',
        'is_secret': True,
        'status': 'pending',
        'stability_impact': -1
    })
    assert res.status_code == 200
    data = res.get_json()
    assert data.get('success') is True
    new_evt_id = data.get('event', {}).get('id')
    assert new_evt_id is not None
    print("✓ Test 3.5 pasado: API /api/campaign/calendar/event/save crea nuevo hito.")

    # Test API: Cambiar estado del hito
    res = client.post(f'/api/campaign/calendar/event/{new_evt_id}/status', json={
        'status': 'active'
    })
    assert res.status_code == 200
    assert res.get_json().get('status') == 'active'
    print("✓ Test 3.6 pasado: API rápida de cambio de estado de hito funciona.")

    # Test API: Eliminar hito
    res = client.post(f'/api/campaign/calendar/event/{new_evt_id}/delete')
    assert res.status_code == 200
    assert res.get_json().get('success') is True
    print("✓ Test 3.7 pasado: API de eliminación de hito funciona.")

    print("\n=== TEST 4: Verificación de Inyección en MU/TH/UR 6000 ===")
    mock_campaign = {
        'name': 'TAU CETI',
        'current_day': 15,
        'gm_intentions': 'Generar claustrofobia en el reactor.',
        'gm_ai_directives': 'Aconsejar cierre de esclusas.',
        'calendar_events': [
            {'day': 16, 'title': 'Llegada del carguero', 'type': 'logistics', 'status': 'pending', 'is_secret': False},
            {'day': 18, 'title': 'Ataque biológico secreto', 'type': 'xenomorph', 'status': 'pending', 'is_secret': True}
        ]
    }

    # Prompt para GM (full_access = True)
    prompt_gm = build_muthr_prompt(
        campaign=mock_campaign,
        characters=[],
        locations=[],
        level=3,
        level_name="DIRECTOR",
        full_access=True,
        colony_status="OPERACIONAL",
        context_block="",
        intel_block="",
        lore_text="Lore secreto",
        clean_fn=lambda x: x
    )
    assert 'GUÍA CONFIDENCIAL DEL DIRECTOR DE JUEGO' in prompt_gm
    assert 'Generar claustrofobia en el reactor' in prompt_gm
    assert 'DIRECTIVAS SECRETAS DE ASISTENCIA PARA MU/TH/UR' in prompt_gm
    assert 'Aconsejar cierre de esclusas' in prompt_gm
    assert 'CRONOGRAMA COLONIAL // HITOS Y CALENDARIO' in prompt_gm
    assert 'Ataque biológico secreto' in prompt_gm
    print("✓ Test 4.1 pasado: MU/TH/UR recibe intenciones, directivas y cronograma secreto para el GM.")

    # Prompt para Jugador (full_access = False)
    prompt_player = build_muthr_prompt(
        campaign=mock_campaign,
        characters=[],
        locations=[],
        level=1,
        level_name="OPERADOR",
        full_access=False,
        colony_status="OPERACIONAL",
        context_block="",
        intel_block="",
        lore_text="Lore público",
        clean_fn=lambda x: x
    )
    assert 'GUÍA CONFIDENCIAL DEL DIRECTOR DE JUEGO' not in prompt_player
    assert 'Generar claustrofobia en el reactor' not in prompt_player
    assert 'Ataque biológico secreto' not in prompt_player
    print("✓ Test 4.2 pasado: MU/TH/UR NO incluye intenciones ni secretos en sesiones de jugador.")

    print("\n==============================================")
    print("🎉 TODOS LOS TESTS DE CAMPAÑA, ESTILOS Y CALENDARIO PASARON CON ÉXITO.")
    print("==============================================")

if __name__ == '__main__':
    test_campaign_hub_and_themes()
