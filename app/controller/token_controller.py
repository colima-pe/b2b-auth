from typing import Annotated

from fastapi import APIRouter, Form, Response

from app.model.token_response import TokenResponse
from app.service.signing_key import SigningKey
from app.service.token_service import TokenService


def router(tokens: TokenService, key: SigningKey) -> APIRouter:
    routes = APIRouter()

    @routes.post("/oauth/token")
    def issue_token(
            response: Response,
            grant_type: Annotated[str, Form()],
            client_id: Annotated[str, Form()],
            client_secret: Annotated[str, Form()],
            audience: Annotated[str, Form()],
            scope: Annotated[str, Form()],
    ) -> TokenResponse:
        response.headers["Cache-Control"] = "no-store"
        return tokens.issue(grant_type, client_id, client_secret, audience, scope)

    @routes.get("/.well-known/jwks.json")
    def keys() -> dict:
        return {"keys": [key.public_jwk]}

    return routes
