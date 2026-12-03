import os

import pytest
import requests
from dotenv import load_dotenv

load_dotenv()

BASE_URL = os.getenv("BASE_URL")


@pytest.mark.parametrize(
    "payload, expected_status",
    [
        pytest.param(
            {"login": "valid_courier_login", "password": "valid_password"},
            200,
            id="valid",
        ),
        pytest.param(
            {"password": "valid_password"},
            400,
            id="missing-login",
        ),
        pytest.param(
            {"login": "valid_courier_login"},
            400,
            id="missing-password",
        ),
        pytest.param(
            {"login": "nonexistent_courier_xyz", "password": "some_password"},
            404,
            id="invalid-login",
        ),
    ],
)
def test_assertions_detect_wrong_response(payload, expected_status):
    """Проверяет, что негативные сценарии логина возвращают поле message."""
    response = requests.post(f"{BASE_URL}/api/v1/courier/login", json=payload)

    # Вывод тела ответа перед проверками — помогает диагностировать падения
    print(f"Response body: {response.text}")

    # Проверка статус-кода
    assert response.status_code == expected_status, (
        f"Ожидался статус {expected_status}, получен {response.status_code}: "
        f"{response.text}"
    )

    # Проверка message только для негативных сценариев
    if expected_status != 200:
        resp_json = response.json()
        assert "message" in resp_json, "В ответе отсутствует поле 'message'"
        assert resp_json["message"], "Поле 'message' должно быть непустой строкой"