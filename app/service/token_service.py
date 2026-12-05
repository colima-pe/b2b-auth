import uuid
from collections.abc import Callable
from datetime import datetime, timezone

from app.exception.oauth_error import OAuthError
from app.model.token_response import TokenResponse
from app.service.client_service import ClientService
from app.service.signing_key import SigningKey


class TokenService:

    def __init__(self, clients: ClientService, key: SigningKey, issuer: str, lifetime_seconds: int,
                 clock: Callable[[], datetime] = lambda: datetime.now(timezone.utc)):
        self._clients = clients
        self._key = key
        self._issuer = issuer
        self._lifetime = lifetime_seconds
        self._clock = clock

    def issue(self, grant_type: str, client_id: str, client_secret: str, audience: str, scope: str) -> TokenResponse:
        if grant_type != "client_credentials":
            raise OAuthError("unsupported_grant_type", "Only client_credentials is supported")
        client = self._clients.authenticate(client_id, client_secret)
        allowed = client.grants.get(audience)
        if allowed is None:
            raise OAuthError("invalid_target", "The client cannot call that audience")
        scopes = scope.split()
        if not scopes or not allowed.issuperset(scopes):
            raise OAuthError("invalid_scope", "The client is not granted those scopes")
        granted = " ".join(scopes)
        now = int(self._clock().timestamp())
        token = self._key.sign({
            "iss": self._issuer, "sub": client.id, "aud": audience, "scope": granted,
            "iat": now, "exp": now + self._lifetime, "jti": str(uuid.uuid4()),
        })
        return TokenResponse(access_token=token, token_type="Bearer", expires_in=self._lifetime, scope=granted)
