import os
import sys
import json

# Aseguramos el path al proyecto
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import app

def run_tests():
    client = app.test_client()

    print("=== TEST 1: Estado DESCONECTADO (Visitante) ===")
    res = client.get('/dashboard')
    assert res.status_code == 200
    html = res.data.decode('utf-8')
    assert 'navbarAuthBox' in html
    assert 'DESCONECTADO' in html
    assert 'INVITADO // RESTRINGIDO' in html
    assert 'user-auth-btn-power on' in html
    assert 'ON' in html
    print("✓ Test 1 pasado: Navbar muestra recuadro desconectado con botón ON.")

    print("\n=== TEST 2: Jugador Asier (Nivel Operativo) ===")
    with client.session_transaction() as sess:
        sess['user_id'] = 'usr-97e33a45'
        sess['is_gm'] = False

    # Comprobamos navbar logueado como jugador
    res = client.get('/dashboard')
    html = res.data.decode('utf-8')
    assert 'navbarAuthBox' in html
    assert 'H. BLAKE' in html or 'ASIER' in html
    assert 'OPERATIVO // JUGADOR' in html
    assert 'user-auth-btn-power off' in html
    assert 'OFF' in html
    print("✓ Test 2.1 pasado: Navbar muestra recuadro de usuario y botón OFF aislado.")

    # Acceso a Locations
    res = client.get('/locations')
    html = res.data.decode('utf-8')
    assert res.status_code == 200
    # No debe salir población ni estabilidad detallada en lista
    assert 'TOTAL POP' not in html
    print("✓ Test 2.2 pasado: Lista de locations protegida contra filtraciones de población.")

    # Acceso a una Location individual (Sector administration)
    res = client.get('/location/administration')
    assert res.status_code == 200
    html = res.data.decode('utf-8')
    assert 'DESCRIPTION' in html
    assert 'ACTIVE PERSONNEL' not in html
    assert 'PRIMARY FACILITY MAP' not in html
    assert 'id="btnToggleLocEdit"' not in html
    assert 'id="locationEditMode"' not in html
    assert 'SOLICITAR INFORME A MU/TH/UR' not in html
    print("✓ Test 2.3 pasado: Ficha de Location muestra SOLO imagen y descripción para jugador.")

    # Acceso a un PNJ / Contacto conocido (Personaje #1)
    res = client.get('/character/1')
    assert res.status_code == 200
    html = res.data.decode('utf-8')

    # Restricciones en Ficha de Personaje para no-propietario:
    assert '<div id="tabPane_tactical"' not in html, "ERROR: Elemento DOM tabPane_tactical presente en HTML para no-propietario!"
    assert 'FICHA ALIEN RPG (STATS & COMBATE)' not in html
    assert 'APPEARANCE & PERSONALITY' in html
    assert 'BACKGROUND / DOSSIER PÚBLICO' in html
    assert 'BUDDY (CAMARADA)' not in html, "ERROR: Buddy confidencial expuesto a jugador!"
    assert 'RIVAL (RIVAL)' not in html, "ERROR: Rival confidencial expuesto a jugador!"
    assert 'EQUIPMENT & GEAR (CLIC PARA INSPECCIONAR TARJETA)' not in html, "ERROR: Equipo confidencial expuesto a jugador!"
    assert 'GM SITREP' not in html, "ERROR: GM Sitrep expuesto a jugador!"
    assert 'SECRETS & CORPORATE DIRECTIVES' not in html, "ERROR: Secretos expuestos a jugador!"
    assert 'id="dossierEditMode"' not in html, "ERROR: Formulario de edición expuesto a jugador!"
    assert 'player_notes_input_1' in html, "ERROR: Área de notas personales del jugador ausente!"
    print("✓ Test 2.4 pasado: Ficha de PNJ muestra ÚNICAMENTE tarjeta MTG sumario, Apariencia, Background público y Notas de campo.")

    # Guardar Notas de campo personales
    res = client.post('/api/character/1/player_notes',
                      json={'notes': 'Sospechoso de colaborar con Seegson en el sector médico.'},
                      headers={'X-Requested-With': 'XMLHttpRequest'})
    assert res.status_code == 200
    data = res.get_json()
    assert data.get('success') is True
    print("✓ Test 2.5 pasado: API de notas de campo del jugador guarda correctamente.")

    # Verificar que al volver a cargar /character/1 la nota aparece
    res = client.get('/character/1')
    html = res.data.decode('utf-8')
    assert 'Sospechoso de colaborar con Seegson en el sector médico.' in html
    print("✓ Test 2.6 pasado: Notas de campo persistidas en la vista del jugador.")

    print("\n=== TEST 3: Director de Juego (Acceso Completo) ===")
    with client.session_transaction() as sess:
        sess['user_id'] = 'usr-6b69a876'
        sess['is_gm'] = True

    # Comprobamos navbar logueado como Director
    res = client.get('/dashboard')
    html = res.data.decode('utf-8')
    assert 'DIRECTOR DE JUEGO' in html or 'DIRECTOR' in html
    assert 'DIRECTOR // NIVEL 5' in html
    assert 'user-auth-btn-power off' in html
    print("✓ Test 3.1 pasado: Navbar muestra Director // Nivel 5 con botón OFF.")

    # Location como Director
    res = client.get('/location/administration')
    html = res.data.decode('utf-8')
    assert 'ACTIVE PERSONNEL' in html
    assert 'EDITAR INSTALACIÓN' in html
    assert 'SOLICITAR INFORME A MU/TH/UR' in html
    print("✓ Test 3.2 pasado: Director tiene acceso a todo en Location.")

    # Character como Director
    res = client.get('/character/1')
    html = res.data.decode('utf-8')
    assert 'tabPane_tactical' in html
    assert 'BUDDY (CAMARADA)' in html
    assert 'RIVAL (RIVAL)' in html
    assert 'EQUIPMENT & GEAR' in html
    assert 'GM SITREP' in html
    assert 'SECRETS & CORPORATE DIRECTIVES' in html
    assert 'EDITAR DOSSIER' in html
    print("✓ Test 3.3 pasado: Director tiene acceso a ficha táctica, equipo, buddy/rival, secretos y edición.")

    print("\n==============================================")
    print("🎉 TODOS LOS TESTS DE SEGURIDAD Y VISTAS PASARON SATISFACTORIAMENTE.")
    print("==============================================")

if __name__ == '__main__':
    run_tests()
