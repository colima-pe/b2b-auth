.DEFAULT_GOAL := test
.PHONY: run test test-u test-ct

run:
	uv run uvicorn --factory app.main:create_app_from_env --port 8083 --reload

# Unit and component tests, with the coverage check
test:
	uv run pytest --cov --cov-report=term-missing --cov-fail-under=80

# Unit tests only
test-u:
	uv run pytest -m "not component"

# Component tests only
test-ct:
	uv run pytest -m component
