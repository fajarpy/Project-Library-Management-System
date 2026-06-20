import pytest
from app import create_app
from app.extensions import db


@pytest.fixture
def client():
    app = create_app()
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
    app.config["TESTING"] = True
    with app.app_context():
        db.create_all()
        with app.test_client() as client:
            yield client
        db.drop_all()


def test_login_page_accessible(client):
    response = client.get("/auth/login")
    assert response.status_code == 200


def test_dashboard_requires_login(client):
    """Halaman dashboard harus redirect ke login kalau belum auth."""
    response = client.get("/", follow_redirects=False)
    assert response.status_code == 302
