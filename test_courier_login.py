import os

import pytest
import requests
from dotenv import load_dotenv

load_dotenv()

BASE_URL = os.getenv("BASE_URL")


class TestCourierLogin:

    @pytest.mark.parametrize(
        "login_type, password_type, expected_status",
        [
            ("valid", "valid", 200),      # позитивный: существующий курьер
            ("missing", "valid", 400),    # негативный: не передан login
            ("valid", "missing", 400),    # негативный: не передан password
            ("invalid", "valid", 404),    # негативный: несуществующий login
        ],
    )
    def test_courier_login(
        self,
        courier,
        login_type,
        password_type,
        expected_status,
    ):
        # 1. Формируем login в зависимости от login_type
        if login_type == "valid":
            login = courier["login"]
        elif login_type == "missing":
            login = None  # ключ уберём из payload ниже
        else:  # "invalid"
            login = "nonexistent_courier_xyz"

        # 2. Формируем password в зависимости от password_type
        if password_type == "valid":
            password = courier["password"]
        elif password_type == "missing":
            password = None
        else:  # "invalid"
            password = "wrong_password"

        # 3. Собираем payload и убираем ключи для "missing"
        payload = {"login": login, "password": password}
        if login_type == "missing":
            payload.pop("login")
        if password_type == "missing":
            payload.pop("password")

        # 4. Отправляем POST /api/v1/courier/login
        response = requests.post(f"{BASE_URL}/api/v1/courier/login", json=payload)

        # 5. Проверяем статус
        assert response.status_code == expected_status
        print(f"Case: {login_type}/{password_type}, Status: {response.status_code}, Body: {response.text}")
        # 6. Проверяем тело ответа
        if expected_status == 200:
            body = response.json()
            assert "id" in body, "В успешном ответе отсутствует поле 'id'"
            assert body["id"] == courier["id"], (
                "Вернулся id не того курьера, которого создала фикстура"
            )
        else:
            resp_json = response.json()
            assert "message" in resp_json, "В ответе отсутствует поле 'message'"
            assert resp_json["message"], "Поле 'message' должно быть непустой строкой"