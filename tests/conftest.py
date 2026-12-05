from pathlib import Path

import psycopg
import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from testcontainers.postgres import PostgresContainer

from app.config.settings import Settings

ENV = {"B2B_BFF_CLIENT_SECRET": "bff-secret", "B2B_OMS_CLIENT_SECRET": "oms-secret"}


@pytest.fixture(scope="session")
def key_file(tmp_path_factory) -> Path:
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    file = tmp_path_factory.mktemp("keys") / "auth.key.pem"
    file.write_bytes(key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                                       serialization.NoEncryption()))
    return file


# A real PostgreSQL with the auth user and schema that infra creates; only component tests start it
@pytest.fixture(scope="session")
def database_url():
    with PostgresContainer("postgres:18-alpine", dbname="colima", driver=None) as postgres:
        with psycopg.connect(postgres.get_connection_url(), autocommit=True) as connection:
            connection.execute("CREATE ROLE auth LOGIN PASSWORD 'auth'")
            connection.execute("CREATE SCHEMA auth AUTHORIZATION auth")
        yield f"postgresql://auth:auth@{postgres.get_container_host_ip()}:{postgres.get_exposed_port(5432)}/colima"


# Throwaway key; the real client registry is the one under test
@pytest.fixture(scope="session")
def settings(key_file, database_url) -> Settings:
    return Settings(private_key=key_file, clients_file=Path("clients.json"), database_url=database_url)
