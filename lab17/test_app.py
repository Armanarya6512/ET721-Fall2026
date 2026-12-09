import pytest

from app import app

#----------------
# test route 
#----------------
@pytest.fixture
def client():
    app.config['TESTING'] = True
    app.config['SECRET_KEY'] = 'test_secret'

    with app.test_client() as client:
        yield client

def test_home_redirect(client):
    response = client.get('/')

    assert response.status_code == 302
    assert response.location.endswith('/login')

def test_login_page(client):
    response = client.get('/login')

    assert response.status_code == 200
    assert b'html' in response.data.lower()

def test_signup_page(client):
    response = client.get('/signup')

    assert response.status_code == 200
    assert b'html' in response.data.lower()
