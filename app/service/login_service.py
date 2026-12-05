import uuid
from collections.abc import Callable
from datetime import datetime, timedelta, timezone

import bcrypt

from app.config.settings import Settings
from app.exception.oauth_error import OAuthError
from app.model.account import Account
from app.model.user_token_response import UserTokenResponse
from app.repository.account_repository import AccountRepository
from app.service.client_service import ClientService
from app.service.signing_key import SigningKey


class LoginService:

    def __init__(self, clients: ClientService, accounts: AccountRepository, key: SigningKey, settings: Settings,
                 clock: Callable[[], datetime] = lambda: datetime.now(timezone.utc)):
        self._clients = clients
        self._accounts = accounts
        self._key = key
        self._settings = settings
        self._clock = clock
        self._unknown_hash = bcrypt.hashpw(b"unknown-user", bcrypt.gensalt(rounds=10)).decode()

    def login(self, client_id: str, client_secret: str, email: str, password: str) -> UserTokenResponse:
        if not self._clients.authenticate(client_id, client_secret).user_login:
            raise OAuthError("unauthorized_client", "The client cannot sign users in")
        now = self._clock()
        account = self._accounts.find_by_email(email)
        # Always compare a hash so unknown emails take the same time
        matches = _matches(password, account.password_hash if account else self._unknown_hash)
        if account is None or not account.active or _locked(account, now):
            raise _rejected()
        if not matches:
            self._accounts.register_failure(account.id, self._settings.max_failed_attempts,
                                            now + timedelta(minutes=self._settings.lock_minutes))
            raise _rejected()
        self._accounts.clear_failures(account.id)
        return self._token(account, now)

    def _token(self, account: Account, now: datetime) -> UserTokenResponse:
        issued = int(now.timestamp())
        lifetime = self._settings.user_token_lifetime_seconds
        token = self._key.sign({
            "iss": self._settings.issuer, "sub": str(account.id), "aud": self._settings.user_audience,
            "iat": issued, "exp": issued + lifetime, "jti": str(uuid.uuid4()),
        })
        return UserTokenResponse(access_token=token, token_type="Bearer", expires_in=lifetime, subject=account.id)


# BCrypt only reads 72 bytes and refuses longer passwords
def _matches(password: str, password_hash: str) -> bool:
    secret = password.encode()
    return len(secret) <= 72 and bcrypt.checkpw(secret, password_hash.encode())


def _locked(account: Account, now: datetime) -> bool:
    return account.locked_until is not None and account.locked_until > now


# Unknown, inactive, locked and wrong password answer the same
def _rejected() -> OAuthError:
    return OAuthError("invalid_credentials", "Invalid email or password", status=401)
