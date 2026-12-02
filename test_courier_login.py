import os
import uuid

import pytest
import requests
from dotenv import load_dotenv

BASE_URL = os.getenv("BASE_URL")
LOGIN_URL = f"{BASE_URL}/api/v1/courier/login"


# ---------------------------------------------------------------------------
# Параметризация: (case_id, payload, expected_status, body_check)
# body_check: "has_id" | "message"
# ---------------------------------------------------------------------------
LOGIN_CASES = [
    ("success", "valid_credentials", 200, "has_id"),
    ("no_login", {"password": "some_password"}, 400, "message"),
    ("no_password", {"login": "some_login"}, 400, "message"),
    ("wrong_credentials", {"login": "nonexistent_user_xyz", "password": "wrong_pass"}, 404, "message"),
]


@pytest.mark.parametrize(
    "case_id, payload_or_marker, expected_status, body_check",
    LOGIN_CASES,
    ids=[c[0] for c in LOGIN_CASES],
)
def test_courier_login(courier, case_id, payload_or_marker, expected_status, body_check):
    # Подготовка payload
    if payload_or_marker == "valid_credentials":
        payload = {"login": courier["login"], "password": courier["password"]}
    else:
        payload = payload_or_marker

    response = requests.post(LOGIN_URL, json=payload)
    response_json = response.json()

    # 1. Проверка статус-кода — безусловный assert
    assert response.status_code == expected_status, (
        f"[{case_id}] Ожидался статус {expected_status}, "
        f"получен {response.status_code}. Тело: {response.text}"
    )

    # 2. Проверка тела ответа — безусловные assert, без if/try вокруг
    if body_check == "has_id":
        assert "id" in response_json, (
            f"[{case_id}] В ответе отсутствует поле 'id'. Тело: {response_json}"
        )
        assert isinstance(response_json["id"], int), (
            f"[{case_id}] Поле 'id' должно быть числом. "
            f"Получено: {type(response_json['id'])}"
        )
    elif body_check == "message":
        assert "message" in response_json, (
            f"[{case_id}] В ответе отсутствует поле 'message'. Тело: {response_json}"
        )
        assert isinstance(response_json["message"], str) and response_json["message"].strip(), (
            f"[{case_id}] Поле 'message' должно быть непустой строкой. "
            f"Получено: {response_json.get('message')!r}"
        )