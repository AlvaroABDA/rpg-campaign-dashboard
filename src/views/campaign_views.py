import uuid
import calendar
from flask import Blueprint, render_template, request, jsonify, redirect, url_for, session
from src.engines.storage_engine import load_json, save_json
from src.engines.gemini_engine import get_gemini_client, gemini_generate
from src.views.auth_views import get_current_user, director_required
from src.views.context_processors import get_colony_stability_label

campaign_bp = Blueprint('campaign', __name__)

MONTH_NAMES_ES = [
    "", "ENERO", "FEBRERO", "MARZO", "ABRIL", "MAYO", "JUNIO",
    "JULIO", "AGOSTO", "SEPTIEMBRE", "OCTUBRE", "NOVIEMBRE", "DICIEMBRE"
]

def is_event_occurred(evt, cur_day, cur_month, cur_year):
    """Determina si un hecho ya ha ocurrido en la cronología colonial (accesible a jugadores)."""
    if evt.get('is_secret'):
        return False

    evt_year = int(evt.get('year', cur_year))
    evt_month = int(evt.get('month', cur_month))
    evt_day = int(evt.get('day', 0))
    status = evt.get('status', 'pending')

    evt_date = (evt_year, evt_month, evt_day)
    cur_date = (cur_year, cur_month, cur_day)

    # Hechos en el futuro: NUNCA han ocurrido
    if evt_date > cur_date:
        return False
    # Hechos de hoy: solo si ya están cumplidos, fallidos o evitados
    if evt_date == cur_date:
        return status in ['completed', 'failed', 'averted']
    # Hechos en el pasado: ya ocurrieron
    return True

@campaign_bp.route('/campaign')
def campaign_hub():
    user = get_current_user()
    is_gm = (user.get('role') == 'director') if user else session.get('is_gm', False)

    campaign = load_json('campaign.json')
    sessions = load_json('sessions.json')
    sessions.sort(key=lambda s: int(s.get('session_number', 0)), reverse=True)
    locations = load_json('locations.json')

    current_day = int(campaign.get('current_day', 17))
    current_month = int(campaign.get('current_month', 11))
    current_year = int(campaign.get('current_year', 2145))

    # Eventos de calendario
    raw_events = campaign.get('calendar_events', [])
    # Ordenar cronológicamente (año, mes, día, título)
    raw_events.sort(key=lambda e: (
        int(e.get('year', current_year)),
        int(e.get('month', current_month)),
        int(e.get('day', 0)),
        e.get('title', '')
    ))

    if is_gm:
        events = raw_events
        past_events = [e for e in events if (int(e.get('year', current_year)), int(e.get('month', current_month)), int(e.get('day', 0))) < (current_year, current_month, current_day) or e.get('status') in ['completed', 'failed', 'averted']]
        active_events = [e for e in events if (int(e.get('year', current_year)), int(e.get('month', current_month)), int(e.get('day', 0))) == (current_year, current_month, current_day) and e.get('status') == 'active']
        future_events = [e for e in events if (int(e.get('year', current_year)), int(e.get('month', current_month)), int(e.get('day', 0))) > (current_year, current_month, current_day) or (int(e.get('day', 0)) == current_day and e.get('status') == 'pending')]
    else:
        # REGLA ESTRICTA PARA JUGADORES: Solo hechos YA OCURRIDOS (pasados o resueltos)
        events = [e for e in raw_events if is_event_occurred(e, current_day, current_month, current_year)]
        past_events = events
        active_events = []
        future_events = []

    active_tab = request.args.get('tab', 'context')
    if active_tab == 'gm' and not is_gm:
        active_tab = 'context'

    stability_val = campaign.get('colony_stability', 8)
    stability_label = get_colony_stability_label(stability_val)
    current_month_name = MONTH_NAMES_ES[current_month] if 1 <= current_month <= 12 else "NOVIEMBRE"

    return render_template(
        'campaign_hub.html',
        campaign=campaign,
        sessions=sessions,
        locations=locations,
        events=events,
        past_events=past_events,
        active_events=active_events,
        future_events=future_events,
        current_day=current_day,
        current_month=current_month,
        current_year=current_year,
        current_month_name=current_month_name,
        month_names=MONTH_NAMES_ES,
        active_tab=active_tab,
        stability_val=stability_val,
        stability_label=stability_label,
        is_gm=is_gm
    )

@campaign_bp.route('/api/campaign/update_context', methods=['POST'])
@director_required
def update_context():
    data = request.get_json() or {}
    campaign = load_json('campaign.json')

    for field in ['name', 'chapter', 'public_synopsis', 'public_situation', 'lore_public']:
        if field in data:
            campaign[field] = data[field]

    save_json('campaign.json', campaign)
    return jsonify({'success': True, 'message': 'Contexto y trasfondo público actualizados con éxito.'})

@campaign_bp.route('/api/campaign/update_gm_guide', methods=['POST'])
@director_required
def update_gm_guide():
    data = request.get_json() or {}
    campaign = load_json('campaign.json')

    for field in ['lore_secret', 'gm_intentions', 'gm_ai_directives']:
        if field in data:
            campaign[field] = data[field]

    save_json('campaign.json', campaign)
    return jsonify({'success': True, 'message': 'Guía confidencial e intenciones para la IA guardadas con éxito.'})

@campaign_bp.route('/api/campaign/update_time', methods=['POST'])
@director_required
def update_time():
    data = request.get_json() or {}
    campaign = load_json('campaign.json')

    cur_year = int(campaign.get('current_year', 2145))
    cur_month = int(campaign.get('current_month', 11))
    cur_day = int(campaign.get('current_day', 17))

    if 'current_year' in data:
        try:
            cur_year = int(data['current_year'])
        except (ValueError, TypeError):
            pass

    if 'current_month' in data:
        try:
            m = int(data['current_month'])
            if 1 <= m <= 12:
                cur_month = m
        except (ValueError, TypeError):
            pass

    if 'current_day' in data:
        try:
            d = int(data['current_day'])
            _, max_days = calendar.monthrange(cur_year, cur_month)
            cur_day = max(1, min(max_days, d))
        except (ValueError, TypeError):
            pass

    if 'delta_day' in data:
        try:
            delta = int(data['delta_day'])
            target_day = cur_day + delta
            while True:
                _, days_in_cur_month = calendar.monthrange(cur_year, cur_month)
                if target_day > days_in_cur_month:
                    target_day -= days_in_cur_month
                    cur_month += 1
                    if cur_month > 12:
                        cur_month = 1
                        cur_year += 1
                elif target_day < 1:
                    cur_month -= 1
                    if cur_month < 1:
                        cur_month = 12
                        cur_year -= 1
                    _, prev_month_days = calendar.monthrange(cur_year, cur_month)
                    target_day += prev_month_days
                else:
                    cur_day = target_day
                    break
        except (ValueError, TypeError):
            pass

    campaign['current_year'] = cur_year
    campaign['current_month'] = cur_month
    campaign['current_day'] = cur_day

    if 'current_cycle' in data:
        campaign['current_cycle'] = str(data['current_cycle']).strip()

    if 'colony_stability' in data:
        try:
            stab = max(0, min(10, int(data['colony_stability'])))
            campaign['colony_stability'] = stab
        except (ValueError, TypeError):
            pass

    save_json('campaign.json', campaign)
    return jsonify({
        'success': True,
        'current_year': campaign.get('current_year'),
        'current_month': campaign.get('current_month'),
        'current_day': campaign.get('current_day'),
        'current_month_name': MONTH_NAMES_ES[cur_month] if 1 <= cur_month <= 12 else "",
        'current_cycle': campaign.get('current_cycle'),
        'colony_stability': campaign.get('colony_stability'),
        'stability_label': get_colony_stability_label(campaign.get('colony_stability'))
    })

@campaign_bp.route('/api/campaign/calendar/event/save', methods=['POST'])
@director_required
def save_calendar_event():
    data = request.get_json() or {}
    campaign = load_json('campaign.json')
    events = campaign.get('calendar_events', [])

    evt_id = data.get('id')
    if not evt_id or evt_id == 'new':
        evt_id = f"evt-{uuid.uuid4().hex[:8]}"
        event_entry = {'id': evt_id}
        events.append(event_entry)
    else:
        event_entry = next((e for e in events if e.get('id') == evt_id), None)
        if not event_entry:
            event_entry = {'id': evt_id}
            events.append(event_entry)

    try:
        event_entry['year'] = int(data.get('year', campaign.get('current_year', 2145)))
    except (ValueError, TypeError):
        event_entry['year'] = 2145

    try:
        event_entry['month'] = int(data.get('month', campaign.get('current_month', 11)))
    except (ValueError, TypeError):
        event_entry['month'] = 11

    try:
        event_entry['day'] = int(data.get('day', campaign.get('current_day', 17)))
    except (ValueError, TypeError):
        event_entry['day'] = 17

    event_entry['cycle'] = data.get('cycle', '')
    event_entry['title'] = data.get('title', 'Nuevo Hito Colonial')
    event_entry['description'] = data.get('description', '')
    event_entry['type'] = data.get('type', 'operational')
    event_entry['is_secret'] = bool(data.get('is_secret', False))
    event_entry['status'] = data.get('status', 'pending')
    event_entry['session_id'] = data.get('session_id', '')
    try:
        event_entry['stability_impact'] = int(data.get('stability_impact', 0))
    except (ValueError, TypeError):
        event_entry['stability_impact'] = 0
    event_entry['outcome_notes'] = data.get('outcome_notes', '')

    campaign['calendar_events'] = events
    save_json('campaign.json', campaign)

    return jsonify({'success': True, 'event': event_entry, 'message': 'Hito de calendario registrado correctamente.'})

@campaign_bp.route('/api/campaign/calendar/event/<event_id>/status', methods=['POST'])
@director_required
def update_event_status(event_id):
    data = request.get_json() or {}
    new_status = data.get('status')
    if not new_status:
        return jsonify({'error': 'Estado no especificado'}), 400

    campaign = load_json('campaign.json')
    events = campaign.get('calendar_events', [])
    event = next((e for e in events if e.get('id') == event_id), None)
    if not event:
        return jsonify({'error': 'Evento no encontrado'}), 404

    prev_status = event.get('status')
    event['status'] = new_status
    if 'outcome_notes' in data:
        event['outcome_notes'] = data['outcome_notes']

    # Si se completa o falla un evento con impacto de estabilidad, aplicarlo si se solicita
    if data.get('apply_stability') and prev_status != new_status:
        impact = int(event.get('stability_impact', 0))
        if impact != 0 and new_status in ['completed', 'failed', 'averted']:
            effective_impact = impact if new_status == 'completed' else (-abs(impact) if new_status == 'failed' else 0)
            cur_stab = int(campaign.get('colony_stability', 8))
            campaign['colony_stability'] = max(0, min(10, cur_stab + effective_impact))

    campaign['calendar_events'] = events
    save_json('campaign.json', campaign)

    return jsonify({
        'success': True,
        'status': new_status,
        'colony_stability': campaign.get('colony_stability'),
        'stability_label': get_colony_stability_label(campaign.get('colony_stability'))
    })

@campaign_bp.route('/api/campaign/calendar/event/<event_id>/delete', methods=['POST'])
@director_required
def delete_calendar_event(event_id):
    campaign = load_json('campaign.json')
    events = campaign.get('calendar_events', [])
    events = [e for e in events if e.get('id') != event_id]
    campaign['calendar_events'] = events
    save_json('campaign.json', campaign)
    return jsonify({'success': True, 'message': 'Hito eliminado del calendario.'})

@campaign_bp.route('/api/campaign/ai/predict', methods=['POST'])
@director_required
def ai_predict_milestones():
    if not get_gemini_client():
        return jsonify({
            'success': False,
            'error': 'Enlace IA desconectado. Verifica tu GEMINI_API_KEY en config.json.'
        }), 503

    campaign = load_json('campaign.json')
    current_day = int(campaign.get('current_day', 14))
    events = campaign.get('calendar_events', [])

    upcoming = [e for e in events if int(e.get('day', 0)) >= current_day]
    upcoming_txt = "\n".join([
        f"- [DÍA {e.get('day')} // {e.get('type').upper()}] {e.get('title')} ({'CLASIFICADO' if e.get('is_secret') else 'PÚBLICO'}) — {e.get('description', '')}"
        for e in upcoming
    ]) or "No hay hitos futuros registrados."

    prompt = f"""Eres MU/TH/UR 6000, asesorando confidencialmente al Director de Juego de la campaña '{campaign.get('name', 'TAU CETI')}'.
ESTADO ACTUAL DE LA INSTALACIÓN:
- Día Colonial: {current_day} ({campaign.get('current_cycle', 'Ciclo 03')})
- Estabilidad Colonial: {campaign.get('colony_stability', 8)}/10 ({get_colony_stability_label(campaign.get('colony_stability', 8))})
- Situación Pública: {campaign.get('public_situation', '')}

VECTORES E INTENCIONES NARRATIVAS DEL DIRECTOR DE JUEGO:
{campaign.get('gm_intentions', 'No especificado')}

DIRECTIVAS PARA LA IA:
{campaign.get('gm_ai_directives', 'No especificado')}

PRÓXIMOS HITOS DEL CALENDARIO:
{upcoming_txt}

INSTRUCCIÓN:
Como MU/TH/UR 6000 actuando como co-director confidencial:
1. Analiza el cronograma y predice 2 posibles ramificaciones o consecuencias tácticas si los jugadores no intervienen a tiempo.
2. Propón 1 o 2 hitos adicionales ("QUÉ PUEDE LLEGAR A PASAR") con su día colonial recomendado, tipo de evento y si debe ser público o secreto del GM, alineado con las intenciones del Director.
3. Sugiere 1 pista o anomalía sensorial que el Director pueda describir a los jugadores en la próxima sesión.
Mantén tu estilo frío, técnico, robótico y corporativo de MU/TH/UR (Weyland-Yutani).
"""
    text, transient, err = gemini_generate(prompt)
    if text:
        return jsonify({'success': True, 'prediction': text})
    if transient:
        return jsonify({'success': False, 'error': 'MU/TH/UR ocupada temporalmente. Reintente en unos segundos.'})
    return jsonify({'success': False, 'error': f'Error en MU/TH/UR: {err}'})
