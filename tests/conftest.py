"""Las pruebas sin modelo usan la agenda en un archivo JSON temporal y el registro en memoria, aunque el .env
tenga DATABASE_URL. Las de Postgres (test_postgres.py) usan TEST_DATABASE_URL."""
import pytest


@pytest.fixture(autouse=True)
def sin_postgres(request, monkeypatch, tmp_path):
    monkeypatch.setenv("RESERVAS_ARCHIVO", str(tmp_path / "reservas.json"))
    if request.module.__name__.split(".")[-1] != "test_postgres":
        monkeypatch.delenv("DATABASE_URL", raising=False)
