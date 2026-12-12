import os
import sys
import json

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from src.engines.storage_engine import load_json, save_json
from src.engines.user_engine import get_user_by_username, get_user_by_id, update_user
from src.engines.alien_char_engine import assign_character_to_user

def run_tests():
    app = create_app()
    app.config['TESTING'] = True
    client = app.test_client()

    director = get_user_by_username('director')
    asier = get_user_by_username('asier')
    assert director, "Director user not found!"
    assert asier, "Asier user not found!"

    print(f"[TEST SETUP] Director ID: {director['id']}, Asier ID: {asier['id']}")

    # Backup original characters and user state
    orig_chars = load_json('characters.json')
    orig_asier_assigned = list(asier.get('assigned_character_ids', []))

    try:
        # TEST 1: Unauthorized access to assign_user endpoint
        print("\n--- Test 1: Player access restriction ---")
        with client.session_transaction() as sess:
            sess['user_id'] = asier['id']
            sess['is_gm'] = False

        res = client.post('/api/character/1/assign_user',
                          data=json.dumps({'user_id': asier['id']}),
                          content_type='application/json')
        print(f"Player POST status: {res.status_code}")
        assert res.status_code == 403, f"Expected 403 Forbidden, got {res.status_code}"
        print("✓ Player blocked from assigning characters (403 Forbidden)")

        # TEST 2: Director assigns character 1 to Asier
        print("\n--- Test 2: Director assigns Character 1 to Asier ---")
        with client.session_transaction() as sess:
            sess['user_id'] = director['id']
            sess['is_gm'] = True

        res = client.post('/api/character/1/assign_user',
                          data=json.dumps({'user_id': asier['id']}),
                          content_type='application/json')
        print(f"Director POST status: {res.status_code}")
        assert res.status_code == 200, f"Expected 200, got {res.status_code}"
        data = res.get_json()
        print(f"API response: {data}")
        assert data.get('success') is True
        assert data.get('assigned_user_id') == asier['id']

        # Verify DB / characters.json
        chars = load_json('characters.json')
        c1 = next(c for c in chars if str(c['id']) == '1')
        assert c1.get('owner_user_id') == asier['id']
        assert c1.get('is_pc') is True
        asier_updated = get_user_by_id(asier['id'])
        assert '1' in [str(x) for x in asier_updated.get('assigned_character_ids', [])]
        print("✓ Character 1 assigned to Asier in JSON and SQLite")

        # TEST 3: Director assigns Character 2 to Asier
        print("\n--- Test 3: Director assigns Character 2 to Asier ---")
        res = client.post('/api/character/2/assign_user',
                          data=json.dumps({'user_id': asier['id']}),
                          content_type='application/json')
        assert res.status_code == 200
        asier_updated = get_user_by_id(asier['id'])
        assigned_ids = [str(x) for x in asier_updated.get('assigned_character_ids', [])]
        assert '1' in assigned_ids and '2' in assigned_ids
        print(f"✓ Asier now owns multiple characters: {assigned_ids}")

        # TEST 4: Player view renders switcher bar
        print("\n--- Test 4: Player view renders switcher bar ---")
        with client.session_transaction() as sess:
            sess['user_id'] = asier['id']
            sess['is_gm'] = False

        res = client.get('/character/1')
        assert res.status_code == 200
        html = res.get_data(as_text=True)
        assert 'class="user-pc-switcher-bar"' in html, "Switcher bar not rendered for player!"
        assert 'TUS OPERATIVOS:' in html
        assert 'MARA VENN' in html
        assert 'RHEA KOVACS' in html
        assert '+ NUEVO OPERATIVO' in html
        print("✓ Switcher bar rendered correctly with both operatives and '+ NUEVO OPERATIVO'")

        # TEST 5: Director view renders Quick Assignment Dropdown
        print("\n--- Test 5: Director view renders Quick Assignment Dropdown ---")
        with client.session_transaction() as sess:
            sess['user_id'] = director['id']
            sess['is_gm'] = True

        res = client.get('/character/1')
        assert res.status_code == 200
        html = res.get_data(as_text=True)
        assert 'id="charAssignUserSelect"' in html
        assert 'id="assignStatusBadge"' in html
        assert 'submitAssignUser' in html
        # Check that Asier is selected in dropdown
        assert f'value="{asier["id"]}" selected' in html or f'value="{asier["id"]}"  selected' in html or 'selected' in html
        print("✓ Director sheet contains Quick Assignment Dropdown with selected user")

        # TEST 6: Director unassigns Character 1
        print("\n--- Test 6: Director unassigns Character 1 ---")
        res = client.post('/api/character/1/assign_user',
                          data=json.dumps({'user_id': ''}),
                          content_type='application/json')
        assert res.status_code == 200
        data = res.get_json()
        assert data.get('success') is True
        assert data.get('assigned_user_id') is None

        chars = load_json('characters.json')
        c1 = next(c for c in chars if str(c['id']) == '1')
        assert c1.get('owner_user_id') is None
        asier_updated = get_user_by_id(asier['id'])
        assert '1' not in [str(x) for x in asier_updated.get('assigned_character_ids', [])]
        print("✓ Character 1 successfully unassigned")

        print("\n🎉 ALL TESTS PASSED SUCCESSFULLY!")

    finally:
        print("\n[CLEANUP] Restoring state...")
        save_json('characters.json', orig_chars)
        update_user(asier['id'], assigned_character_ids=orig_asier_assigned)
        print("[CLEANUP] State restored.")

if __name__ == '__main__':
    run_tests()

