
import os
import pytest
import requests
from dotenv import load_dotenv

BASE_URL = os.getenv("BASE_URL")
LOGIN_URL = f"{BASE_URL}/api/v1/courier/login"


# Предполагается, что фикстура courier определена в conftest.py
# (из предыдущего ответа)


# Тестовые данные для параметризации
# Каждый кейс: (id_кейса, payload, ожидаемый_статус, проверка_тела)
LOGIN_CASES = [
    (
        "success",
        "valid_credentials",          # маркер: взять логин/пароль из фикстуры courier
        200,
        "has_id",
    ),
    (
        "no_login",
        {"password": "some_password"},
        400,
        "message",
    ),
    (
        "no_password",
        {"login": "some_login"},
        400,
        "message",                    # примечание: сервер может вернуть 504 — см. ниже
    ),
    (
        "wrong_credentials",
        {"login": "nonexistent_user_xyz", "password": "wrong_pass"},
        404,
        "message",
    ),
]


@pytest.mark.parametrize(
    "case_id, payload_or_marker, expected_status, body_check",
    LOGIN_CASES,
    ids=[c[0] for c in LOGIN_CASES],
)
def test_courier_login(courier, case_id, payload_or_marker, expected_status, body_check):
    """
    Параметризованный тест авторизации курьера.
    Проверяет статус-код и тело ответа для каждого сценария.
    """
    # Подготовка payload: для успешного кейса берём данные созданного курьера
    if payload_or_marker == "valid_credentials":
        payload = {
            "login": courier["login"],
            "password": courier["password"],
        }
    else:
        payload = payload_or_marker

    # Отправка запроса
    response = requests.post(LOGIN_URL, json=payload)

    # 1. Проверка HTTP-статуса
    assert response.status_code == expected_status, (
        f"[{case_id}] Ожидался статус {expected_status}, "
        f"получен {response.status_code}. Тело: {response.text}"
    )

    # 2. Проверка тела ответа
    response_json = response.json()

    if body_check == "has_id":
        # Успешная авторизация: ответ должен содержать поле id
        assert "id" in response_json, (
            f"[{case_id}] В ответе отсутствует поле 'id'. Тело: {response_json}"
        )
        assert isinstance(response_json["id"], int), (
            f"[{case_id}] Поле 'id' должно быть числом. Получено: {type(response_json['id'])}"
        )

    elif body_check == "message":
        # Негативные сценарии: ответ должен содержать поле message с текстом ошибки
        assert "message" in response_json, (
            f"[{case_id}] В ответе отсутствует поле 'message'. Тело: {response_json}"
        )
        assert isinstance(response_json["message"], str) and response_json["message"], (
            f"[{case_id}] Поле 'message' должно быть непустой строкой. "
            f"Получено: {response_json['message']!r}"
        )
        #Готово
        