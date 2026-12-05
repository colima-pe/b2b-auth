import jwt
import psycopg
import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from tests.conftest import ENV
from tests.contracts import assert_matches

pytestmark = pytest.mark.component

BFF = ("b2b-bff", "bff-secret")


@pytest.fixture
def client(settings):
    with TestClient(create_app(settings, ENV)) as client:
        yield client
    with psycopg.connect(settings.database_url) as connection:
        connection.execute("UPDATE account SET failed_attempts = 0, locked_until = NULL")


def login(client, email, password="colima-demo", auth=BFF):
    response = client.post("/users/token", json={"email": email, "password": password}, auth=auth)
    assert_matches(response, "/users/token", "post")
    return response


def test_signs_a_demo_user_in(client):
    response = login(client, "PEPITO@demo.test")

    assert response.status_code == 200
    key = jwt.PyJWK(client.get("/.well-known/jwks.json").json()["keys"][0])
    claims = jwt.decode(response.json()["access_token"], key, algorithms=["RS256"], audience="b2b-bff")
    assert claims["sub"] == "00000000-0000-4000-8000-000000000001"


@pytest.mark.parametrize("email, password", [
    ("pepito@demo.test", "wrong"), ("nobody@demo.test", "colima-demo"), ("baja@demo.test", "colima-demo")])
def test_rejects_bad_credentials_with_the_same_answer(client, email, password):
    response = login(client, email, password)

    assert (response.status_code, response.json()["error"]) == (401, "invalid_credentials")


def test_locks_the_account_after_five_wrong_passwords(client):
    for _ in range(5):
        login(client, "maria@demo.test", "wrong")

    assert login(client, "maria@demo.test").status_code == 401
    assert login(client, "pepito@demo.test").status_code == 200


@pytest.mark.parametrize("auth, status, error", [
    (None, 401, "invalid_client"),
    (("b2b-bff", "wrong"), 401, "invalid_client"),
    (("b2b-oms", "oms-secret"), 400, "unauthorized_client"),
])
def test_only_lets_the_bff_sign_users_in(client, auth, status, error):
    response = login(client, "pepito@demo.test", auth=auth)

    assert (response.status_code, response.json()["error"]) == (status, error)


def test_rejects_an_invalid_body(client):
    response = client.post("/users/token", json={"email": "a@demo.test"}, auth=BFF)

    assert response.status_code == 400
    assert_matches(response, "/users/token", "post")
