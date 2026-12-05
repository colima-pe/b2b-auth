from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import Mock
from uuid import UUID

import bcrypt
import pytest

from app.config.settings import Settings
from app.exception.oauth_error import OAuthError
from app.model.account import Account
from app.model.client import Client
from app.service.login_service import LoginService

NOW = datetime(2026, 12, 5, 15, 0, tzinfo=timezone.utc)
ID = UUID("00000000-0000-4000-8000-000000000001")
HASH = bcrypt.hashpw(b"secret", bcrypt.gensalt(rounds=4)).decode()
SETTINGS = Settings(private_key=Path("unused"), clients_file=Path("unused"), database_url="unused")


def account(active=True, locked_until=None):
    return Account(ID, HASH, active, locked_until)


def service(found, user_login=True):
    clients, accounts, key = Mock(), Mock(), Mock()
    clients.authenticate.return_value = Client("b2b-bff", "x", {}, user_login)
    accounts.find_by_email.return_value = found
    key.sign.return_value = "signed"
    return LoginService(clients, accounts, key, SETTINGS, clock=lambda: NOW), accounts, key


# A right password gives a token for the bff and forgets previous failures
def test_issues_a_user_token():
    logins, accounts, key = service(account(locked_until=NOW - timedelta(seconds=1)))

    response = logins.login("b2b-bff", "x", "a@demo.test", "secret")

    claims = key.sign.call_args.args[0]
    assert (response.subject, response.expires_in) == (ID, 3600)
    assert (claims["sub"], claims["aud"]) == (str(ID), "b2b-bff")
    accounts.clear_failures.assert_called_once_with(ID)


# A wrong password is counted towards the lock
@pytest.mark.parametrize("password", ["wrong", "ñ" * 72])
def test_counts_a_wrong_password(password):
    logins, accounts, key = service(account())

    with pytest.raises(OAuthError) as rejection:
        logins.login("b2b-bff", "x", "a@demo.test", password)

    assert rejection.value.error == "invalid_credentials"
    accounts.register_failure.assert_called_once_with(ID, 5, NOW + timedelta(minutes=15))
    key.sign.assert_not_called()


# Unknown, inactive and locked accounts get nothing, even with the right password
@pytest.mark.parametrize("found", [None, account(active=False), account(locked_until=NOW + timedelta(minutes=1))])
def test_rejects_accounts_that_cannot_enter(found):
    logins, accounts, key = service(found)

    with pytest.raises(OAuthError) as rejection:
        logins.login("b2b-bff", "x", "a@demo.test", "secret")

    assert (rejection.value.error, rejection.value.status) == ("invalid_credentials", 401)
    accounts.register_failure.assert_not_called()
    key.sign.assert_not_called()


# A client without that permission cannot try passwords
def test_rejects_a_client_that_cannot_sign_users_in():
    logins, accounts, key = service(account(), user_login=False)

    with pytest.raises(OAuthError) as rejection:
        logins.login("b2b-oms", "x", "a@demo.test", "secret")

    assert rejection.value.error == "unauthorized_client"
    accounts.find_by_email.assert_not_called()
