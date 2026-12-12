import sys, os
sys.path.insert(0, os.path.abspath('.'))

from app import app
from src.engines.storage_engine import load_json, save_json
from src.engines.user_engine import get_user_by_username, update_user

client = app.test_client()

print("==================================================")
print("TEST 1: GET /character/create")
print("==================================================")
# Login as player 'asier'
with client.session_transaction() as sess:
    u = get_user_by_username('asier')
    sess['user_id'] = u['id']
    sess['username'] = u['username']
    sess['role'] = u['role']
    sess['is_gm'] = False
    sess['assigned_character_ids'] = u.get('assigned_character_ids', [])

res = client.get('/character/create')
assert res.status_code == 200, f"Expected 200, got {res.status_code}"
assert 'RECRUITMENT TERMINAL' in res.data.decode('utf-8')
assert 'Colonial Marine' in res.data.decode('utf-8')
print("PASSED: /character/create renders correctly for player.")

print("\n==================================================")
print("TEST 2: POST /character/create - Validations & Success")
print("==================================================")
# Invalid points (attributes sum != 14)
bad_payload = {
    "name": "Test Marine",
    "career_id": "marine",
    "status": "ACTIVO",
    "attributes": {"strength": 2, "agility": 2, "knowledge": 2, "empathy": 2}, # sums to 8
    "skills": {"close_combat": 3, "stamina": 3, "ranged_combat": 3, "heavy_machinery": 1}, # sums to 10
    "talent": {"id": "overkill", "name": "Furia ciega (Overkill)"}
}
res = client.post('/character/create', json=bad_payload)
assert res.status_code == 400, f"Expected 400, got {res.status_code}"
assert '14 puntos' in res.data.decode('utf-8')
print("PASSED: Rejection on invalid attribute sum (sums to 8 instead of 14).")

# Valid payload
good_payload = {
    "name": "Cpl. Hicks Jr.",
    "career_id": "marine",
    "status": "ACTIVO",
    "location": "Talassa",
    "attributes": {"strength": 5, "agility": 3, "knowledge": 3, "empathy": 3}, # 5+3+3+3 = 14
    "skills": {
        "close_combat": 3, "stamina": 2, "ranged_combat": 3, # career skills (max 3)
        "mobility": 1, "observation": 1 # other skills (max 1) -> 3+2+3+1+1 = 10
    },
    "talent": {"id": "overkill", "name": "Furia ciega (Overkill)", "description": "Gastar estrés para repetir"},
    "buddy": "Blake",
    "rival": "Ward",
    "signature_item": "Mechero grabado USCM",
    "personal_agenda": "Averiguar qué ocurrió con la patrulla"
}
res = client.post('/character/create', json=good_payload)
assert res.status_code == 200, f"Expected 200, got {res.status_code}"
resp_data = res.get_json()
assert resp_data['success'] is True
new_char_id = resp_data['character_id']
print(f"PASSED: Character created successfully! ID: {new_char_id}")

# Verify character in database & user assignment
chars = load_json('characters.json')
created_char = next((c for c in chars if str(c.get('id')) == str(new_char_id)), None)
assert created_char is not None
assert created_char['name'] == 'Cpl. Hicks Jr.'
assert created_char['current_hp'] == 5
assert created_char['status'] == 'ACTIVO'
assert created_char['is_pc'] is True
assert created_char['owner_user_id'] == u['id']

u_updated = get_user_by_username('asier')
assert str(new_char_id) in [str(x) for x in u_updated.get('assigned_character_ids', [])]
assert str(u_updated.get('assigned_character_ids')[0]) == str(new_char_id) # should be first because ACTIVO
print("PASSED: Character verified in storage and auto-assigned as active to user 'asier'.")

print("\n==================================================")
print("TEST 3: POST /api/character/<id>/toggle_status")
print("==================================================")
# Toggle from ACTIVO to INACTIVO
res = client.post(f'/api/character/{new_char_id}/toggle_status')
assert res.status_code == 200
assert res.get_json()['new_status'] == 'INACTIVO'

# Toggle back from INACTIVO to ACTIVO
res = client.post(f'/api/character/{new_char_id}/toggle_status')
assert res.status_code == 200
assert res.get_json()['new_status'] == 'ACTIVO'
print("PASSED: Status toggled successfully between ACTIVO and INACTIVO.")

print("\n==================================================")
print("TEST 4: POST /api/gm/award_xp - GM Debriefing Tool")
print("==================================================")
# Player attempts to award XP -> should get 403
res = client.post('/api/gm/award_xp', json={"awards": [{"char_id": new_char_id, "xp": 3}]})
assert res.status_code == 403, f"Expected 403 for player, got {res.status_code}"
print("PASSED: Player cannot award XP (403 Forbidden).")

# Login as Director
with client.session_transaction() as sess:
    gm = get_user_by_username('director')
    sess['user_id'] = gm['id']
    sess['username'] = gm['username']
    sess['role'] = 'director'
    sess['is_gm'] = True
    sess['assigned_character_ids'] = []

res = client.post('/api/gm/award_xp', json={
    "awards": [{"char_id": new_char_id, "xp": 8, "notes": "Participación + Colega + Rival"}]
})
assert res.status_code == 200
assert res.get_json()['success'] is True
chars = load_json('characters.json')
c_after_award = next(c for c in chars if str(c.get('id')) == str(new_char_id))
assert c_after_award['experience'] == 8
print("PASSED: Director awarded 8 XP successfully via Debriefing API.")

print("\n==================================================")
print("TEST 5: POST /api/character/<id>/spend_xp - Player Training Console")
print("==================================================")
# Switch back to player 'asier'
with client.session_transaction() as sess:
    sess['user_id'] = u['id']
    sess['username'] = u['username']
    sess['role'] = u['role']
    sess['is_gm'] = False
    sess['assigned_character_ids'] = u_updated['assigned_character_ids']

# Upgrade skill: mobility is 1, let's upgrade to 2 (costs 5 XP, remaining should be 8 - 5 = 3 XP)
res = client.post(f'/api/character/{new_char_id}/spend_xp', json={
    "action": "upgrade_skill",
    "payload": {"skill_name": "mobility"}
})
assert res.status_code == 200, f"Error: {res.data.decode('utf-8')}"
data = res.get_json()
assert data['success'] is True
assert data['new_level'] == 2
assert data['remaining_xp'] == 3
print("PASSED: Player spent 5 XP to upgrade Mobility to level 2! Remaining XP = 3.")

# Attempt to spend again with only 3 XP -> should fail with 400
res = client.post(f'/api/character/{new_char_id}/spend_xp', json={
    "action": "upgrade_skill",
    "payload": {"skill_name": "mobility"}
})
assert res.status_code == 400
assert 'Se requieren al menos 5 PX' in res.data.decode('utf-8')
print("PASSED: Rejection when player has less than 5 XP.")

# Check available talents endpoint
res = client.get(f'/api/character/{new_char_id}/available_talents')
assert res.status_code == 200
talents_data = res.get_json()
# Overkill is already known, so it shouldn't be in career_talents
career_tal_ids = [t['id'] for t in talents_data['career_talents']]
assert 'overkill' not in career_tal_ids
assert 'weapon_specialist' in career_tal_ids
print("PASSED: /api/character/<id>/available_talents excludes already learned talents.")

# Clean up test character
chars = [c for c in chars if str(c.get('id')) != str(new_char_id)]
save_json('characters.json', chars)
assigned_cleaned = [x for x in u_updated.get('assigned_character_ids', []) if str(x) != str(new_char_id)]
update_user(u['id'], assigned_character_ids=assigned_cleaned)
print("\nALL AUTOMATED TESTS PASSED SUCCESSFULLY! Test character cleaned up.")

