from datetime import datetime, timezone
from unittest.mock import Mock

import pytest

from app.exception.oauth_error import OAuthError
from app.model.client import Client
from app.service.client_service import ClientService
from app.service.token_service import TokenService

NOW = datetime(2026, 12, 5, 15, 0, tzinfo=timezone.utc)
CLIENT = Client("b2b-bff", "secret", {"b2b-oms": frozenset({"orders:read"})})


def service(clients, key):
    return TokenService(ClientService(clients), key, "b2b-auth", 120, clock=lambda: NOW)


# The token names the caller, one audience and only what was asked for
def test_issues_a_short_lived_token_for_one_audience():
    clients, key = Mock(), Mock()
    clients.find.return_value = CLIENT
    key.sign.return_value = "signed"

    response = service(clients, key).issue("client_credentials", "b2b-bff", "secret", "b2b-oms", "orders:read")

    claims = key.sign.call_args.args[0]
    assert response.access_token == "signed"
    assert response.expires_in == 120
    assert (claims["iss"], claims["sub"], claims["aud"], claims["scope"]) == (
        "b2b-auth", "b2b-bff", "b2b-oms", "orders:read")
    assert claims["exp"] - claims["iat"] == 120


# Nothing is signed for a request outside the client's permissions
@pytest.mark.parametrize("grant_type, secret, audience, scope, error", [
    ("password", "secret", "b2b-oms", "orders:read", "unsupported_grant_type"),
    ("client_credentials", "wrong", "b2b-oms", "orders:read", "invalid_client"),
    ("client_credentials", "ñ", "b2b-oms", "orders:read", "invalid_client"),
    ("client_credentials", "secret", "b2b-pim", "orders:read", "invalid_target"),
    ("client_credentials", "secret", "b2b-oms", "stock:reserve", "invalid_scope"),
    ("client_credentials", "secret", "b2b-oms", "orders:read stock:reserve", "invalid_scope"),
    ("client_credentials", "secret", "b2b-oms", " ", "invalid_scope"),
])
def test_rejects_what_the_client_is_not_granted(grant_type, secret, audience, scope, error):
    clients, key = Mock(), Mock()
    clients.find.return_value = CLIENT

    with pytest.raises(OAuthError) as rejection:
        service(clients, key).issue(grant_type, "b2b-bff", secret, audience, scope)

    assert rejection.value.error == error
    key.sign.assert_not_called()


# An unknown client gets the same answer as a wrong secret
def test_rejects_an_unknown_client():
    clients, key = Mock(), Mock()
    clients.find.return_value = None

    with pytest.raises(OAuthError) as rejection:
        service(clients, key).issue("client_credentials", "nobody", "unknown-client", "b2b-oms", "orders:read")

    assert (rejection.value.error, rejection.value.status) == ("invalid_client", 401)
    key.sign.assert_not_called()
