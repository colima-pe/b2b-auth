import hmac

from app.exception.oauth_error import OAuthError
from app.model.client import Client
from app.repository.client_repository import ClientRepository


class ClientService:
    """Identifies the service that is calling."""

    def __init__(self, clients: ClientRepository):
        self._clients = clients

    def authenticate(self, client_id: str, client_secret: str) -> Client:
        client = self._clients.find(client_id)
        # Unknown clients also compare a secret, so both failures look alike
        expected = client.secret if client else "unknown-client"
        matches = hmac.compare_digest(expected.encode(), client_secret.encode())
        if client is None or not matches:
            raise OAuthError("invalid_client", "Unknown client or wrong secret", status=401)
        return client
