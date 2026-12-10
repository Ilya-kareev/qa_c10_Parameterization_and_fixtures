import os
import pytest
import requests
from dotenv import load_dotenv

load_dotenv()
BASE_URL = os.getenv("BASE_URL")

# Ожидаемые тексты ошибок — обновлены под реальный ответ API
EXPECTED_MESSAGES = {
    "missing-login": "Недостаточно данных для входа",
    "missing-password": "Недостаточно данных для входа",
    "invalid-login": "Учетная запись не найдена",
}

@pytest.mark.parametrize(
    "payload_case, expected_status",
    [
        ("valid", 200),
        ("missing-login", 400),
        ("missing-password", 400),
        ("invalid-login", 404),
    ],
)
def test_assertions_detect_wrong_response(courier, payload_case, expected_status):
    """Проверяет, что негативные сценарии логина возвращают корректный текст ошибки."""
    # Формируем payload на основе данных из фикстуры
    if payload_case == "valid":
        payload = {"login": courier["login"], "password": courier["password"]}
    elif payload_case == "missing-login":
        payload = {"login": None, "password": courier["password"]}
    elif payload_case == "missing-password":
        payload = {"login": courier["login"], "password": None}
    elif payload_case == "invalid-login":
        payload = {
            "login": f"{courier['login']}_invalid",
            "password": "some_password"
        }
    else:
        raise ValueError(f"Неизвестный кейс: {payload_case}")

    response = requests.post(f"{BASE_URL}/api/v1/courier/login", json=payload)
    print(f"Response body: {response.text}")

    # Проверка статус-кода
    assert response.status_code == expected_status, (
        f"Ожидался статус {expected_status}, получен {response.status_code}: {response.text}"
    )

    resp_json = response.json()

    # Проверка message только для негативных сценариев
    if expected_status != 200:
        assert "message" in resp_json, "В ответе отсутствует поле 'message'"

        expected_message = EXPECTED_MESSAGES.get(payload_case)
        if expected_message is None:
            raise ValueError(f"Не определён ожидаемый текст для кейса: {payload_case}")

        assert resp_json["message"] == expected_message, (
            f"Текст ошибки не соответствует ожидаемому. "
            f"Ожидалось: '{expected_message}', получено: '{resp_json['message']}'"
        )
    else:
        # Проверка наличия id в теле ответа при успешном логине
        assert "id" in resp_json, (
            f"В успешном ответе отсутствует поле 'id'. Тело ответа: {resp_json}"
        )
        assert isinstance(resp_json["id"], int), (
            f"Поле 'id' должно быть целым числом, получено: {type(resp_json['id']).__name__} "
            f"(значение: {resp_json['id']!r})"
        )
        assert resp_json["id"] > 0, (
            f"Поле 'id' должно быть положительным числом, получено: {resp_json['id']}"
        )
        