from typing import Annotated

from fastapi import APIRouter, Depends, Response
from fastapi.security import HTTPBasic, HTTPBasicCredentials

from app.exception.oauth_error import OAuthError
from app.model.login_request import LoginRequest
from app.model.user_token_response import UserTokenResponse
from app.service.login_service import LoginService

client_credentials = HTTPBasic(auto_error=False)


def router(logins: LoginService) -> APIRouter:
    routes = APIRouter()

    @routes.post("/users/token")
    def user_token(
            response: Response,
            request: LoginRequest,
            client: Annotated[HTTPBasicCredentials | None, Depends(client_credentials)],
    ) -> UserTokenResponse:
        if client is None:
            raise OAuthError("invalid_client", "Client credentials are required", status=401)
        response.headers["Cache-Control"] = "no-store"
        return logins.login(client.username, client.password, request.email, request.password)

    return routes
