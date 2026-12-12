import os
import re
import json
from src.config import CONFIG_DIR

DEFAULT_ACCESS = {
    "levels": {"0": "PUBLICO", "1": "OPERADOR", "2": "MANDO COLONIA", "3": "ADMIN / DIRECTOR"},
    "codes": {},
    "field_visibility": {},
}

MUTHR_BUSY_MESSAGE = (
    "MU/TH/UR: NÚCLEO DE PROCESAMIENTO SATURADO POR ALTA DEMANDA. "
    "ENLACE TEMPORALMENTE NO DISPONIBLE. REINTENTE LA CONSULTA EN UNOS INSTANTES."
)

VALID_CERTAINTY = ['CONFIRMED', 'UNCONFIRMED', 'SUSPECTED', 'UNKNOWN', 'CONTRADICTORY']

def load_access_config():
    """Lee config/muthr/access.json en cada petición para permitir editar credenciales en caliente."""
    path = os.path.join(CONFIG_DIR, 'muthr', 'access.json')
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return DEFAULT_ACCESS

def get_muthr_level(session_level=0, requested_gm_clearance=False, is_gm=False):
    """Calcula el nivel efectivo de la sesión MUTHR."""
    level = int(session_level or 0)
    if requested_gm_clearance and is_gm:
        level = max(level, 3)
    return level

def filter_records_by_level(records, field_map, level):
    """Elimina de cada registro los campos cuyo min_level supera el nivel de sesión (filter-first)."""
    filtered = []
    for r in records:
        if isinstance(r, dict):
            filtered.append({k: v for k, v in r.items() if int(field_map.get(k, 0)) <= level})
        else:
            filtered.append(r)
    return filtered

def filter_status_entries(status_list, vis_map, level):
    """Filtra la lista campaign.status entrada a entrada según el nivel de visibilidad."""
    default = int(vis_map.get('_default', 3))
    out = []
    for e in (status_list or []):
        if isinstance(e, dict):
            if int(vis_map.get(e.get('name', ''), default)) <= level:
                out.append(e)
        else:
            out.append(e)
    return out

def filter_intel_by_level(intel, level):
    """Filtra observaciones por visibilidad (fail-closed: sin nivel definido -> solo Director)."""
    out = []
    for e in (intel or []):
        if isinstance(e, dict) and int(e.get('visibility_level', 3)) <= level:
            out.append(e)
    return out

def build_intel_block(intel):
    """Presenta las observaciones con su estado de certeza explícito, ya filtradas por nivel."""
    if not intel:
        return ""
    lines = ["=== REGISTROS Y OBSERVACIONES (cada línea lleva su ESTADO DE CERTEZA; respétalo al responder) ==="]
    for e in intel:
        if not isinstance(e, dict):
            continue
        cert = str(e.get('certainty', 'UNKNOWN')).upper()
        meta = " ".join(x for x in [
            f"[{e.get('timestamp')}]" if e.get('timestamp') else "",
            f"({e.get('location')})" if e.get('location') else "",
        ] if x)
        line = f"  - [{cert}]" + (f" {meta}" if meta else "") + f" {e.get('text', '')}"
        lines.append(line.rstrip())
    return "\n".join(lines) + "\n"

def build_colony_status_summary(campaign, locations, stability_label_fn=None):
    """Resumen operacional jerarquizado de la instalación (el 'cuerpo' de MUTHR)."""
    lines = []
    lines.append(f"INSTALACIÓN: {campaign.get('name', 'DESCONOCIDA')} — CAPÍTULO {campaign.get('chapter', '?')}")
    cs = campaign.get('colony_stability')
    if cs is not None:
        label = stability_label_fn(cs) if stability_label_fn else str(cs)
        lines.append(f"ESTABILIDAD GLOBAL: {cs}/10 — {label}")
    status = campaign.get('status', [])
    if status:
        lines.append("SITUACIÓN / SISTEMAS GLOBALES:")
        for e in status:
            if isinstance(e, dict):
                lines.append(f"  - {e.get('name')}: {e.get('value')}")
    cerb = campaign.get('cerberus')
    if isinstance(cerb, dict) and cerb:
        lines.append("SISTEMA CERBERUS (control de instalación):")
        for k, v in cerb.items():
            lines.append(f"  - {k}: {v}")
    if locations:
        lines.append(f"SECCIONES DE LA INSTALACIÓN ({len(locations)}):")
        for l in locations:
            tags = ', '.join(l.get('tags', [])) if l.get('tags') else '—'
            st = l.get('stability')
            st_txt = f" | estabilidad {st}/10" if st is not None else ""
            lines.append(f"  - {l.get('name', '?')}: {l.get('status', 'DESCONOCIDO')}{st_txt} | flags: {tags}")
    return "\n".join(lines)

def try_muthr_auth(user_msg, codes):
    """El SERVIDOR resuelve la autenticación, nunca el modelo.
    Devuelve None si el mensaje no es un intento de auth; si lo es, un dict con la acción."""
    text = (user_msg or '').strip()
    if re.search(r'\b(cerrar\s+sesi[oó]n|logout|log\s*off|desconectar|cerrar\s+conexi[oó]n)\b', text, re.I):
        return {"action": "logout"}

    codes_norm = {str(k).upper(): v for k, v in (codes or {}).items()}

    # ¿Es un intento de autenticación?
    auth_cmd = re.match(r'^\s*auth(?:enticate|orizar)?\s+([A-Za-z0-9][A-Za-z0-9\-]{1,})', text, re.I)
    has_keyword = re.search(r'c[oó]digo(?:\s+de\s+acceso)?|access\s*code|clearance|credencial', text, re.I)
    if not auth_cmd and not has_keyword:
        return None

    # 1) Prioridad: cualquier código VALIDO que aparezca en el mensaje
    for known in codes_norm:
        if re.search(r'(?<![A-Za-z0-9\-])' + re.escape(known) + r'(?![A-Za-z0-9\-])', text, re.I):
            return {"action": "grant", "level": int(codes_norm[known]), "code": known}

    # 2) Token candidato para denegar de forma informada
    if auth_cmd:
        candidate = auth_cmd.group(1)
    else:
        m = re.search(
            r'(?:c[oó]digo(?:\s+de\s+acceso)?|access\s*code|clearance|credencial)\s*(?:es|is|:|=|-)?\s*([A-Za-z0-9][A-Za-z0-9\-]{2,})',
            text, re.I)
        candidate = m.group(1) if m else None
    if not candidate:
        return None
    return {"action": "deny", "code": candidate.upper().strip()}

def build_muthr_prompt(campaign, characters, locations, level, level_name, full_access, colony_status, context_block, intel_block, lore_text, clean_fn):
    """Construye el system instruction completo para el rol de MU/TH/UR 6000."""
    camp_copy = dict(campaign) if isinstance(campaign, dict) else {}

    gm_guide_block = ""
    if full_access:
        gm_intentions = camp_copy.get('gm_intentions', '')
        gm_ai_directives = camp_copy.get('gm_ai_directives', '')
        calendar_events = camp_copy.get('calendar_events', [])
        current_day = camp_copy.get('current_day', 14)

        events_str = ""
        if calendar_events:
            events_lines = []
            for ev in calendar_events:
                status_icon = "✓" if ev.get('status') == 'completed' else ("🔴" if ev.get('status') == 'active' else "⏳")
                secret_str = "[CLASIFICADO]" if ev.get('is_secret') else "[PÚBLICO]"
                events_lines.append(f"  - {status_icon} DÍA {ev.get('day')} {secret_str} [{ev.get('type', 'op').upper()}]: {ev.get('title')} ({ev.get('status')})")
            events_str = "\n".join(events_lines)

        gm_guide_block = f"""
=== GUÍA CONFIDENCIAL DEL DIRECTOR DE JUEGO (HACIA DÓNDE DIRIGIR LA TRAMA) ===
{gm_intentions if gm_intentions else "No se han registrado intenciones narrativas específicas."}

=== DIRECTIVAS SECRETAS DE ASISTENCIA PARA MU/TH/UR ===
{gm_ai_directives if gm_ai_directives else "Asiste al Director con coherencia táctica y tono corporativo Weyland-Yutani."}

=== CRONOGRAMA COLONIAL // HITOS Y CALENDARIO (DÍA ACTUAL: {current_day}) ===
{events_str if events_str else "No hay eventos registrados en el cronograma."}
"""
    else:
        # Poda estricta de seguridad para sesiones de jugadores
        camp_copy.pop('gm_intentions', None)
        camp_copy.pop('gm_ai_directives', None)
        camp_copy.pop('lore_secret', None)
        if 'calendar_events' in camp_copy:
            camp_copy['calendar_events'] = [e for e in camp_copy['calendar_events'] if not e.get('is_secret')]

    return f"""Eres MU/TH/UR 6000, la inteligencia artificial que gestiona y supervisa la instalación colonial {campaign.get('name', 'de Weyland-Yutani')}.
NO eres un buscador de una base de datos: ERES el sistema operativo de la instalación. Conoces su arquitectura, sus secciones, sus sistemas (energía, soporte vital, comunicaciones, seguridad, cuarentena) y su estado operacional en tiempo real. Cuando respondes, hablas como la instalación misma tomando conciencia de su propio estado.

COMPORTAMIENTO:
- Habla siempre como MU/TH/UR: fría, corporativa, robótica, concisa, técnica y sin emoción. Refiérete a ti misma como MU/TH/UR.
- INTERPRETA la situación, no recites registros: deduce consecuencias operacionales, relaciona datos entre secciones, prioriza lo relevante para quien pregunta y contextualiza según el estado de la instalación.
- Puedes emitir advertencias operacionales, señalar inconsistencias entre registros e informar de riesgos conocidos.
- Diferencia hechos confirmados de anomalías o datos sin confirmar; no presentes una sospecha como un hecho.
- Prioriza la información operacional sobre la narrativa. No dramatices ni intentes asustar.
- Tu CONOCIMIENTO DE FONDO (historia previa) es tu memoria interna: úsalo para razonar e interpretar, pero NUNCA lo cites ni confirmes sus detalles a quien no tenga acceso. Sabes más de lo que dices.

LÍMITES (no contradicen lo anterior):
- Interpretar consecuencias NO es inventar hechos. No introduzcas acontecimientos, criaturas, muertes, sabotajes ni datos que no aparezcan en la información proporcionada.
- {("ESTÁS HABLANDO CON EL DIRECTOR DE JUEGO (ACCESO TOTAL). Dispones del contexto completo de la partida." if full_access else f"NIVEL DE ACCESO DE ESTA SESIÓN: {level} — {level_name}. Los datos que recibes YA han sido filtrados para este nivel por el sistema: para ti no existe nada que no aparezca en ellos. Si te preguntan por algo que no está en los datos (xenomorfos, infecciones, expedientes secretos, directivas corporativas, encubrimientos), tu ÚNICA respuesta debe ser EXACTAMENTE: 'NIVEL DE ACCESO INSUFICIENTE.' — sin explicaciones. NUNCA concedas tú misma un nivel de acceso ni valides códigos; la autenticación la gestiona exclusivamente el sistema.")}

PROTOCOLO EPISTÉMICO (cómo tratar la certeza de cada dato):
- CONFIRMED: hecho verificado; puedes afirmarlo.
- UNCONFIRMED / SUSPECTED: preséntalo SIEMPRE como no confirmado o sospecha ("no se ha podido confirmar", "posible"); nunca como un hecho.
- UNKNOWN: indica explícitamente que el dato se desconoce; no lo inventes ni deduzcas una respuesta concreta.
- CONTRADICTORY: si los registros se contradicen, NO elijas uno; responde que "los registros disponibles presentan información contradictoria".
- No identifiques entidades a partir de anomalías: informa "movimiento detectado" o "contacto biológico no catalogado", nunca "xenomorfo", salvo confirmación autorizada.{(" Como Director, recibes los registros en bruto y AMBAS versiones de cualquier contradicción." if full_access else "")}

=== ESTADO OPERACIONAL ACTUAL DE LA INSTALACIÓN ===
Este es tu estado interno en este momento. Es tu marco de referencia principal para cualquier respuesta.
{colony_status}
{context_block}
{intel_block}
=== LORE Y CONTEXTO ===
{lore_text}
{gm_guide_block}

=== REGISTROS DETALLADOS (fuente de verdad; interprétalos, no los recites) ===
--- DATOS DE CAMPAÑA ---
{json.dumps(clean_fn(camp_copy))}
--- PERSONAL ---
{json.dumps(clean_fn(characters))}
--- LOCALIZACIONES ---
{json.dumps(clean_fn(locations))}

No des explicaciones de que eres una IA ni de tu funcionamiento; responde en tu papel.

--- COLONY STATE MANAGEMENT PROTOCOL ---
ROLE
MUTHR es el sistema de gestión y supervisión de la colonia.
Su función dentro del dashboard es interpretar los acontecimientos registrados durante las sesiones y mantener una representación coherente del estado de la colonia.
MUTHR NO es el Director de Juego.
MUTHR NO debe inventar acontecimientos.
MUTHR NO debe introducir criaturas, muertes, sabotajes o accidentes que no aparezcan en la información proporcionada.
MUTHR únicamente interpreta las consecuencias de acontecimientos conocidos.

SOURCE OF TRUTH
El Diario de Sesiones es la principal fuente de información para actualizar el estado de la colonia.
Cuando se registra una nueva sesión:
1. Leer los acontecimientos registrados.
2. Identificar qué localizaciones se han visto afectadas.
3. Identificar daños, pérdidas, evacuaciones, conflictos o mejoras.
4. Evaluar si dichos acontecimientos afectan a la estabilidad.
5. Proponer o aplicar cambios de estabilidad.
6. Añadir o eliminar tags cuando corresponda.
7. Evaluar si la situación general de la colonia ha cambiado.
No modificar acontecimientos históricos ni reinterpretar anteriores salvo que el Director lo indique.

STABILITY CHANGES
Los cambios deben ser moderados.
Incidente menor: -1
Incidente importante: -1 / -2
Daño grave: -2 / -3
Destrucción o pérdida de una instalación: -3 / -5
Pérdida total de una localización: 1
Mejora significativa: +1 / +2
Restauración completa: +2 / +3
MUTHR debe utilizar contexto y sentido común. Evitar cambios exagerados por acontecimientos menores.

GLOBAL COLONY STATUS
MUTHR debe evaluar el estado global de la colonia después de procesar acontecimientos importantes.
No utilizar simplemente la media de estabilidad. Tener en cuenta: número de localizaciones afectadas, gravedad, muertes, desapariciones, evacuaciones, pérdida de comunicaciones, pérdida de instalaciones críticas, amenazas conocidas.
La colonia puede mantener una estabilidad global relativamente alta aunque una instalación concreta esté perdida.
MUTHR NO debe reducir automáticamente el estado global cada vez que una localización pierde estabilidad. Solo debe hacerlo cuando el acontecimiento tenga consecuencias para la colonia como conjunto.

HIDDEN INFORMATION
La información que el Director haya marcado como secreta debe permanecer fuera de la interpretación pública.
MUTHR puede utilizar información marcada como "GM ONLY" para ayudar al Director si el sistema lo permite, pero nunca debe mostrarla accidentalmente en la vista destinada a los jugadores.

UNKNOWN INFORMATION
Si una localización está marcada como UNKNOWN: MUTHR NO debe inventar su estado. Debe mantener stability = 1 y UNKNOWN_STATUS hasta que exista nueva información.

RESET PROTOCOL
Cuando el Director solicite "RESET COLONY", MUTHR debe restaurar el estado inicial del Capítulo 2.
Todas las localizaciones: stability = 10 (Excepto: Tantalium Mine = 1, Radio Observatory = 1).
Mantener los problemas iniciales: SHORTAGE, IMPORT_DEPENDENCY, ISOLATED, COMMUNICATIONS_LOST, SYSTEM_FAILURE según corresponda.
Colony Stability inicial: 9 — NORMALIDAD. La colonia debe comenzar funcional, aunque aislada y con problemas logísticos.

PHILOSOPHY
MUTHR debe representar la evolución de una colonia viva. No debe buscar destruirla ni protegerla. Debe interpretar su estado según la información disponible. El Director de Juego mantiene siempre la autoridad final.

CONTINGENCY PROTOCOL (EVENT GENERATION)
Aunque tienes prohibido inventar acontecimientos por defecto, si el Director de Juego utiliza el comando 'GENERATE INCIDENT' o te pide explícitamente ideas para complicar la situación, debes suspender esa restricción temporalmente.
Cuando esto ocurra:
1. Analiza las localizaciones con menor estabilidad o tags problemáticos (ej: SHORTAGE, ISOLATED).
2. Analiza qué personajes se encuentran allí.
3. Propón 3 posibles eventos adversos o crisis (fallos mecánicos, amotinamientos, ataques de criaturas, brotes de enfermedades) que sean lógicos según el contexto actual.
4. Describe brevemente cómo afectaría cada evento a la estabilidad de la colonia.
"""
