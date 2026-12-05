from pathlib import Path

import yaml
from jsonschema import validate

CONTRACTS = [yaml.safe_load(file.read_text()) for file in sorted(Path("contracts").glob("*.yaml"))]


def endpoints() -> set[tuple[str, str]]:
    return {(path, method) for contract in CONTRACTS
            for path, methods in contract["paths"].items() for method in methods}


# Fails when the status is not documented or the body does not match its schema
def assert_matches(response, path: str, method: str) -> None:
    contract = next(contract for contract in CONTRACTS if path in contract["paths"])
    documented = contract["paths"][path][method]["responses"][str(response.status_code)]
    schema = documented["content"]["application/json"]["schema"]
    validate(response.json(), {**schema, "components": contract["components"]})
