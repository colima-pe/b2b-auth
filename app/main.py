import os
from collections.abc import Mapping

from dotenv import load_dotenv
from fastapi import FastAPI

from app.config.settings import Settings
from app.controller import token_controller
from app.exception import handlers
from app.repository.client_repository import ClientRepository
from app.service.signing_key import SigningKey
from app.service.token_service import TokenService


def create_app(settings: Settings, env: Mapping[str, str]) -> FastAPI:
    docs = settings.docs_enabled
    app = FastAPI(title="Colima Auth", docs_url="/docs" if docs else None, redoc_url=None,
                  openapi_url="/openapi.json" if docs else None)
    key = SigningKey(settings.private_key)
    tokens = TokenService(ClientRepository(settings.clients_file, env), key,
                          settings.issuer, settings.token_lifetime_seconds)
    app.include_router(token_controller.router(tokens, key))
    handlers.register(app)

    @app.get("/health", include_in_schema=False)
    def health() -> dict:
        return {"status": "UP"}

    return app


# Entry point of uvicorn; .env only exists in local runs
def create_app_from_env() -> FastAPI:
    load_dotenv(".env")
    return create_app(Settings.from_env(os.environ), os.environ)
