import os
import sys
import json
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import app
from src.engines.storage_engine import load_json, save_json
from src.engines.user_engine import get_player_characters_with_users, is_character_known_by_user

class TestCharacterRelationships(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()
        # Backup characters
        self.original_chars = load_json('characters.json')

    def tearDown(self):
        # Restore characters
        save_json('characters.json', self.original_chars)

    def login_director(self):
        with self.client.session_transaction() as sess:
            sess['user_id'] = 'usr-6b69a876'
            sess['is_gm'] = True

    def login_player(self):
        with self.client.session_transaction() as sess:
            sess['user_id'] = 'usr-97e33a45'
            sess['is_gm'] = False

    def logout(self):
        with self.client.session_transaction() as sess:
            sess.clear()

    def test_01_get_player_characters_with_users(self):
        """Verifica que get_player_characters_with_users retorna los PJs de la tripulación con su usuario asignado."""
        pcs = get_player_characters_with_users()
        self.assertGreaterEqual(len(pcs), 1, "Debe haber al menos 1 PJ en la tripulación")
        
        # Verificar que Blake (id 44) está y está asignado al usuario asier
        blake = next((p for p in pcs if str(p.get('id')) == '44'), None)
        self.assertIsNotNone(blake, "Blake (ID 44) debe figurar como PJ")
        self.assertIsNotNone(blake.get('assigned_user'), "Blake debe tener assigned_user")
        self.assertEqual(blake['assigned_user']['username'], 'asier')
        print("✓ Test 1 pasado: get_player_characters_with_users extrae PJs y mapea usuarios correctamente.")

    def test_02_character_based_visibility_resolution(self):
        """Verifica que la visibilidad de PNJs se evalúa entre Personajes (PJ <-> PNJ)."""
        chars = load_json('characters.json')
        # Encontrar un NPC para pruebas
        npc = next((c for c in chars if not (c.get('is_pc') or '(PJ)' in str(c.get('role', '')))), None)
        self.assertIsNotNone(npc, "Debe existir al menos un PNJ")
        npc_id = str(npc['id'])

        users = load_json('users.json')
        asier = next((u for u in users if u.get('username') == 'asier'), None)
        self.assertIsNotNone(asier, "Usuario asier debe existir")
        # Blake es ID 44 y está asignado a asier
        
        # Caso A: NPC conocido por toda la tripulación
        npc['known_to_all'] = True
        npc['known_by'] = []
        self.assertTrue(is_character_known_by_user(npc, asier, is_gm=False), "known_to_all=True debe ser visible")

        # Caso B: NPC clasificado (known_to_all=False, known_by vacío)
        npc['known_to_all'] = False
        npc['known_by'] = []
        self.assertFalse(is_character_known_by_user(npc, asier, is_gm=False), "known_by=[] debe ser invisible")

        # Caso C: NPC conocido SOLO por PJ Wachoski (ID 41), no por Blake (44)
        npc['known_by'] = ['41']
        self.assertFalse(is_character_known_by_user(npc, asier, is_gm=False), "No debe ser visible si solo lo conoce Wachoski")

        # Caso D: NPC conocido por PJ Blake (ID 44)
        npc['known_by'] = ['44']
        self.assertTrue(is_character_known_by_user(npc, asier, is_gm=False), "Debe ser visible porque Blake (44) lo conoce")
        print("✓ Test 2 pasado: Resolución de visibilidad PNJ <-> PJ funciona según el PJ asignado al usuario.")

    def test_03_api_update_known_players_with_pc_ids(self):
        """Verifica que la API del Director acepta IDs de Personajes Jugadores (PJs) en known_by."""
        self.login_director()

        chars = load_json('characters.json')
        npc = next((c for c in chars if not (c.get('is_pc') or '(PJ)' in str(c.get('role', '')))), None)
        npc_id = str(npc['id'])

        # Asignar visibilidad exclusiva a PJ Blake ('44')
        res = self.client.post(f'/api/character/{npc_id}/known_players', json={
            'known_to_all': False,
            'known_by': ['44']
        })
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data['success'])
        self.assertFalse(data['known_to_all'])
        self.assertEqual(data['known_by'], ['44'])

        # Verificar en base de datos
        reloaded = load_json('characters.json')
        char_entry = next((c for c in reloaded if str(c.get('id')) == npc_id), None)
        self.assertEqual(char_entry['known_by'], ['44'])
        self.assertFalse(char_entry['known_to_all'])

        # Verificar que Asier (controlador de Blake) ahora puede acceder a /character/<npc_id>
        self.logout()
        self.login_player()
        res_view = self.client.get(f'/character/{npc_id}')
        self.assertEqual(res_view.status_code, 200, "Asier debe poder ver el PNJ porque Blake lo conoce")

        # Ahora el GM quita a Blake ('44') y pone solo a '41'
        self.logout()
        self.login_director()
        self.client.post(f'/api/character/{npc_id}/known_players', json={
            'known_to_all': False,
            'known_by': ['41']
        })

        # Asier vuelve a intentar acceder -> 403 Clasificado
        self.logout()
        self.login_player()
        res_blocked = self.client.get(f'/character/{npc_id}')
        self.assertEqual(res_blocked.status_code, 403, "Asier debe recibir 403 porque Blake ya no conoce al PNJ")
        print("✓ Test 3 pasado: API /api/character/<id>/known_players gestiona IDs de PJs y restringe acceso HTTP en vivo.")

    def test_04_buddy_rival_character_links(self):
        """Verifica que Colega (Buddy) y Rival vinculan expedientes de personajes reales con enlaces."""
        self.login_director()

        chars = load_json('characters.json')
        blake = next((c for c in chars if str(c.get('id')) == '44'), None)
        self.assertIsNotNone(blake)

        # Asignar Buddy Wachoski (41) y Rival Schmidt (43)
        res_update = self.client.post('/api/character/44/update_pc_sheet', json={
            'buddy': 'M. Wachoski',
            'rival': 'Konrad Schmidt'
        })
        self.assertEqual(res_update.status_code, 200)

        # Cargar la vista de Blake
        res = self.client.get('/character/44')
        self.assertEqual(res.status_code, 200)
        html = res.data.decode('utf-8')

        # Comprobar que existen los enlaces al expediente de Wachoski y Schmidt
        self.assertIn('/character/41', html, "Debe contener enlace a /character/41 para Buddy Wachoski")
        self.assertIn('/character/43', html, "Debe contener enlace a /character/43 para Rival Schmidt")
        self.assertIn('pcCrewList', html, "Debe contener el datalist pcCrewList para autocompletar personajes")
        print("✓ Test 4 pasado: Buddy y Rival generan enlaces dinámicos a los expedientes de los personajes vinculados.")

    def test_05_known_contacts_on_pc_sheet(self):
        """Verifica que la ficha de un PJ muestra la sección de 'CONTACTOS CONOCIDOS EN LA COLONIA'."""
        self.login_director()

        chars = load_json('characters.json')
        # Busquemos a Mara Venn (id 1) o primer NPC
        npc = next((c for c in chars if not (c.get('is_pc') or '(PJ)' in str(c.get('role', '')))), None)
        npc_id = str(npc['id'])
        npc_name = npc['name']

        # Asignar a npc conocido por Blake ('44')
        self.client.post(f'/api/character/{npc_id}/known_players', json={
            'known_to_all': False,
            'known_by': ['44']
        })

        # Abrir ficha de Blake
        res = self.client.get('/character/44')
        self.assertEqual(res.status_code, 200)
        html = res.data.decode('utf-8')

        self.assertIn('CONTACTOS CONOCIDOS EN LA COLONIA', html)
        self.assertIn(npc_name, html, f"El nombre del contacto {npc_name} debe aparecer en la lista de conocidos de Blake")
        self.assertIn(f'/character/{npc_id}', html, f"Debe haber un enlace al contacto /character/{npc_id}")
        print("✓ Test 5 pasado: La ficha del PJ lista los contactos coloniales que conoce con sus accesos directos.")

    def test_06_character_create_has_crew_datalist(self):
        """Verifica que la pantalla de reclutamiento /character/create incluye la lista de tripulantes."""
        self.login_player()
        res = self.client.get('/character/create')
        self.assertEqual(res.status_code, 200)
        html = res.data.decode('utf-8')

        self.assertIn('createCrewList', html)
        self.assertIn('list="createCrewList"', html)
        self.assertIn('Blake', html)
        print("✓ Test 6 pasado: /character/create incluye el datalist con tripulantes para selección de Buddy y Rival.")

if __name__ == '__main__':
    unittest.main()
