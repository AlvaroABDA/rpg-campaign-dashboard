import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from src.engines.storage_engine import load_json, save_json
from src.engines.user_engine import get_user_by_username

def run_tab_tests():
    app = create_app()
    app.config['TESTING'] = True
    client = app.test_client()

    director = get_user_by_username('director')
    chars = load_json('characters.json')

    # Find or set a PC and an NPC
    pc_char = next((c for c in chars if c.get('is_pc') or c.get('type') == 'pc'), None)
    npc_char = next((c for c in chars if not c.get('is_pc') and c.get('type') != 'pc'), None)

    assert pc_char, "PC character not found for test"
    assert npc_char, "NPC character not found for test"

    print(f"Testing PC ID: {pc_char['id']} ({pc_char['name']})")
    print(f"Testing NPC ID: {npc_char['id']} ({npc_char['name']})")

    with client.session_transaction() as sess:
        sess['user_id'] = director['id']
        sess['is_gm'] = True

    # 1. Test PC view: Ficha RPG must be active first
    res_pc = client.get(f"/character/{pc_char['id']}")
    assert res_pc.status_code == 200, f"Error getting PC: {res_pc.status_code}"
    html_pc = res_pc.get_data(as_text=True)

    assert 'id="tabBtn_tactical"' in html_pc
    assert 'id="tabBtn_dossier"' in html_pc
    assert 'id="tabPane_tactical"' in html_pc
    assert 'id="tabPane_dossier"' in html_pc
    
    # Check that tactical tab has active-tab and pane is display: block
    assert 'id="tabBtn_tactical" onclick="switchSheetTab(\'tactical\')"' in html_pc
    assert 'id="tabPane_tactical" style="display: block;' in html_pc
    assert 'id="tabPane_dossier" style="display: none;' in html_pc
    print("✓ PC correctly displays RPG Sheet first (active tab: tactical, display: block) without scrolling!")

    # 2. Test NPC view: Dossier must be active first
    res_npc = client.get(f"/character/{npc_char['id']}")
    assert res_npc.status_code == 200, f"Error getting NPC: {res_npc.status_code}"
    html_npc = res_npc.get_data(as_text=True)

    assert 'id="tabPane_dossier" style="display: block;' in html_npc
    assert 'id="tabPane_tactical" style="display: none;' in html_npc
    print("✓ NPC correctly displays Dossier first (active tab: dossier, display: block)!")

    # 3. Test partial render for modal / studio view
    res_partial = client.get(f"/character/{pc_char['id']}?partial=1")
    assert res_partial.status_code == 200
    html_partial = res_partial.get_data(as_text=True)
    assert 'class="char-sheet-tab-bar"' in html_partial
    print("✓ Partial render (studio detail stage) correctly includes tab bar!")

    print("\n🎉 ALL TAB TESTS PASSED SUCCESSFULLY!")

if __name__ == '__main__':
    run_tab_tests()

