from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.exception.oauth_error import OAuthError


def register(app: FastAPI) -> None:
    @app.exception_handler(OAuthError)
    def oauth_error(request: Request, error: OAuthError) -> JSONResponse:
        return _answer(error.status, error.error, error.description)

    @app.exception_handler(RequestValidationError)
    def invalid_request(request: Request, error: RequestValidationError) -> JSONResponse:
        # Names only: the values may hold a secret
        fields = ", ".join(str(detail["loc"][-1]) for detail in error.errors())
        return _answer(400, "invalid_request", f"Missing or invalid fields: {fields}")


def _answer(status: int, error: str, description: str) -> JSONResponse:
    return JSONResponse({"error": error, "error_description": description}, status_code=status)
