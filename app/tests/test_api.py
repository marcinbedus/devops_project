import pytest
from sqlalchemy.exc import OperationalError

from src.models import db


def test_health_returns_200(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json == {"status": "ok", "db": "ok"}


def test_health_returns_503_when_database_fails(client, monkeypatch):
    def fail(*args, **kwargs):
        raise OperationalError("SELECT 1", {}, Exception("baza nie działa"))

    monkeypatch.setattr(db.session, "execute", fail)

    assert client.get("/health").status_code == 503


def test_get_missing_product_returns_404(client):
    assert client.get("/api/products/999").status_code == 404


@pytest.mark.parametrize(
    "payload",
    [{"price": 10}, {"name": "", "price": 10}, {"name": "Kubek", "price": -1}],
)
def test_post_invalid_product_returns_400(client, payload):
    assert client.post("/api/products", json=payload).status_code == 400


def test_created_product_is_on_the_list(client):
    created = client.post("/api/products", json={"name": "Kubek", "price": 19.99})
    assert created.status_code == 201

    products = client.get("/api/products").json
    assert [(p["name"], p["price"]) for p in products] == [("Kubek", 19.99)]
