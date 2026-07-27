from app import create_app

def test_homepage():
    app=create_app(); app.config.update(TESTING=True, WTF_CSRF_ENABLED=False)
    with app.test_client() as client:
        response=client.get('/')
        assert response.status_code==200
        assert b'StudyPortal' in response.data
