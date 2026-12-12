import sys
import os
sys.path.insert(0, os.path.abspath("."))
from app import create_app

app = create_app()
with app.test_client() as client:
    res = client.get('/character/1')
    assert res.status_code == 200, f'Status code {res.status_code}'
    html = res.data.decode('utf-8')
    assert 'Rhea Kovacs' in html, 'Buddy not found in html'
    assert 'Viktor Hale' in html, 'Rival not found in html'
    assert 'id="hp-container"' in html, 'hp-container not found in html'
    assert '[-1 HP]' not in html, 'Old [-1 HP] button still present'
    print("Character 1 page rendered successfully with Buddy (Rhea Kovacs), Rival (Viktor Hale), and simplified tick system!")

    # Test HP API
    api_res = client.post('/api/character/1/hp', json={'new_hp': 1})
    assert api_res.status_code == 200, f'API status {api_res.status_code}'
    assert api_res.get_json().get('current_hp') == 1, 'HP was not set to 1'
    print("API /hp tested successfully!")
    
    # Reset HP back to 2
    client.post('/api/character/1/hp', json={'new_hp': 2})
    print("Reset HP back to 2 successfully!")
