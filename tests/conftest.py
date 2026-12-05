from pathlib import Path

import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

from app.config.settings import Settings

ENV = {"B2B_BFF_CLIENT_SECRET": "bff-secret", "B2B_OMS_CLIENT_SECRET": "oms-secret"}


# Throwaway key; the real client registry is the one under test
@pytest.fixture(scope="session")
def settings(tmp_path_factory) -> Settings:
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    file = tmp_path_factory.mktemp("keys") / "auth.key.pem"
    file.write_bytes(key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                                       serialization.NoEncryption()))
    return Settings(private_key=file, clients_file=Path("clients.json"))
