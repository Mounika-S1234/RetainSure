import pytest
from app.main import app
@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def test_health_check(client):
    response = client.get('/')
    assert response.status_code == 200
    data = response.get_json()
    assert data['status'] == 'healthy'
    assert data['service'] == 'URL Shortener API'

def test_shorten_and_redirect(client):
    # Shorten a valid URL
    resp = client.post('/api/shorten', json={'url': 'https://www.example.com'})
    assert resp.status_code == 201
    data = resp.get_json()
    code = data['short_code']

    # Redirect works
    resp2 = client.get(f'/{code}', follow_redirects=False)
    assert resp2.status_code == 302
    assert resp2.headers['Location'] == 'https://www.example.com'

def test_invalid_url(client):
    resp = client.post('/api/shorten', json={'url': 'not-a-url'})
    assert resp.status_code == 400
    data = resp.get_json()
    assert 'error' in data

def test_stats(client):
    # Shorten a URL
    resp = client.post('/api/shorten', json={'url': 'https://www.example.com'})
    code = resp.get_json()['short_code']

    # Check stats before redirect
    resp2 = client.get(f'/api/stats/{code}')
    assert resp2.status_code == 200
    data = resp2.get_json()
    assert data['url'] == 'https://www.example.com'
    assert data['clicks'] == 0

    # Redirect once
    client.get(f'/{code}')
    # Check stats after redirect
    resp3 = client.get(f'/api/stats/{code}')
    assert resp3.get_json()['clicks'] == 1

def test_404(client):
    resp = client.get('/api/stats/unknowncode')
    assert resp.status_code == 404