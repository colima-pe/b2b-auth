from pathlib import Path

import yaml
from jsonschema import validate

CONTRACT = yaml.safe_load(Path("contracts/auth-token.yaml").read_text())


# Fails when the status is not documented or the body does not match its schema
def assert_matches(response, path: str, method: str) -> None:
    documented = CONTRACT["paths"][path][method]["responses"][str(response.status_code)]
    schema = documented["content"]["application/json"]["schema"]
    validate(response.json(), {**schema, "components": CONTRACT["components"]})
