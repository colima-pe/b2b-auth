from pathlib import Path

import pytest

from app.repository.client_repository import ClientRepository
from tests.conftest import ENV


# Each service is registered with its own permissions
def test_loads_the_registered_clients():
    file = Path("clients.json")

    clients = ClientRepository(file, ENV)

    assert clients.find("b2b-oms").grants == {"b2b-pim": frozenset({"stock:reserve"})}
    assert clients.find("nobody") is None


# The service does not start with a client without secret
def test_requires_every_secret():
    env = {"B2B_BFF_CLIENT_SECRET": "only-one"}

    with pytest.raises(ValueError, match="B2B_OMS_CLIENT_SECRET"):
        ClientRepository(Path("clients.json"), env)
