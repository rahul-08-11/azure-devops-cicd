import pytest
from app.main import app
 
@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client
 
def test_health_check(client):
    response = client.get('/health')
    assert response.status_code == 200
    assert response.json['status'] == 'healthy'
 
def test_info_endpoint(client):
    response = client.get('/api/info')
    assert response.status_code == 200
    assert 'app' in response.json

def test_greet_endpoint(client):
    response = client.get('/api/greet?name=Alice')
    assert response.status_code == 200
    assert response.json['message'] == 'Hello, Alice! This is a simple greeting endpoint.' 