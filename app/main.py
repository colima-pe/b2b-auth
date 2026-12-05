import os
from collections.abc import Mapping
from contextlib import asynccontextmanager

from dotenv import load_dotenv
from fastapi import FastAPI

from app.config import database
from app.config.settings import Settings
from app.controller import login_controller, token_controller
from app.exception import handlers
from app.repository.account_repository import AccountRepository
from app.repository.client_repository import ClientRepository
from app.service.client_service import ClientService
from app.service.login_service import LoginService
from app.service.signing_key import SigningKey
from app.service.token_service import TokenService


def create_app(settings: Settings, env: Mapping[str, str]) -> FastAPI:
    key = SigningKey(settings.private_key)
    clients = ClientService(ClientRepository(settings.clients_file, env))
    database.migrate(settings.database_url)
    pool = database.pool(settings.database_url)

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        yield
        pool.close()

    docs = settings.docs_enabled
    app = FastAPI(title="Colima Auth", docs_url="/docs" if docs else None, redoc_url=None,
                  openapi_url="/openapi.json" if docs else None, lifespan=lifespan)
    tokens = TokenService(clients, key, settings.issuer, settings.token_lifetime_seconds)
    logins = LoginService(clients, AccountRepository(pool), key, settings)
    app.include_router(token_controller.router(tokens, key))
    app.include_router(login_controller.router(logins))
    handlers.register(app)

    @app.get("/health", include_in_schema=False)
    def health() -> dict:
        return {"status": "UP"}

    return app


# Entry point of uvicorn; the .env files only exist in local runs
def create_app_from_env() -> FastAPI:
    load_dotenv(".env")
    load_dotenv("../infra/.env")
    return create_app(Settings.from_env(os.environ), os.environ)
