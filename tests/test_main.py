from dataclasses import replace

import pytest
from fastapi.testclient import TestClient

from app.main import create_app, create_app_from_env
from tests.conftest import ENV
from tests.contracts import CONTRACT

pytestmark = pytest.mark.component


# Fails when an endpoint is added or removed without updating the contract
def test_exposes_exactly_the_endpoints_of_the_contract(settings):
    paths = create_app(settings, ENV).openapi()["paths"]

    assert {(path, method) for path, methods in paths.items() for method in methods} == {
        (path, method) for path, methods in CONTRACT["paths"].items() for method in methods}


def test_reports_health_and_can_hide_the_docs(settings):
    client = TestClient(create_app(replace(settings, docs_enabled=False), ENV))

    assert client.get("/health").json() == {"status": "UP"}
    assert client.get("/docs").status_code == 404


def test_starts_from_environment_variables(settings, monkeypatch):
    monkeypatch.setenv("AUTH_PRIVATE_KEY_LOCATION", str(settings.private_key))
    for name, value in ENV.items():
        monkeypatch.setenv(name, value)

    assert TestClient(create_app_from_env()).get("/health").status_code == 200
