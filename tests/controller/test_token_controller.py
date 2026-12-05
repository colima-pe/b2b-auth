import jwt
import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from tests.conftest import ENV
from tests.contracts import assert_matches

pytestmark = pytest.mark.component


@pytest.fixture
def client(settings):
    return TestClient(create_app(settings, ENV))


def form(**changes):
    return {"grant_type": "client_credentials", "client_id": "b2b-bff", "client_secret": "bff-secret",
            "audience": "b2b-oms", "scope": "orders:read", **changes}


def verify(client, token, audience):
    key = jwt.PyJWK(client.get("/.well-known/jwks.json").json()["keys"][0])
    return jwt.decode(token, key, algorithms=["RS256"], audience=audience, issuer="b2b-auth")


def test_issues_a_token_only_its_audience_accepts(client):
    response = client.post("/oauth/token", data=form())

    assert response.status_code == 200
    assert response.headers["cache-control"] == "no-store"
    assert_matches(response, "/oauth/token", "post")
    token = response.json()["access_token"]
    assert verify(client, token, "b2b-oms")["sub"] == "b2b-bff"
    with pytest.raises(jwt.InvalidAudienceError):
        verify(client, token, "b2b-pim")


@pytest.mark.parametrize("changes, status, error", [
    ({"client_secret": "wrong"}, 401, "invalid_client"),
    ({"scope": "stock:reserve"}, 400, "invalid_scope"),
    ({"audience": "other"}, 400, "invalid_target"),
    ({"grant_type": "password"}, 400, "unsupported_grant_type"),
])
def test_answers_standard_errors(client, changes, status, error):
    response = client.post("/oauth/token", data=form(**changes))

    assert (response.status_code, response.json()["error"]) == (status, error)
    assert_matches(response, "/oauth/token", "post")


def test_reports_missing_fields_without_echoing_secrets(client):
    response = client.post("/oauth/token", data={"client_secret": "bff-secret"})

    assert response.status_code == 400
    assert_matches(response, "/oauth/token", "post")
    assert "grant_type" in response.json()["error_description"]
    assert "bff-secret" not in response.text


def test_publishes_only_the_public_key(client):
    response = client.get("/.well-known/jwks.json")

    assert_matches(response, "/.well-known/jwks.json", "get")
    assert "d" not in response.json()["keys"][0]
