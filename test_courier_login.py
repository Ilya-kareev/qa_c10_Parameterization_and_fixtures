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
            ("invalid", "invalid123", 404),    # негативный: несуществующий login
        ],
    )
    def test_courier_login(
        self,
        courier,
        login_type,
        password_type,
        expected_status,
    ):
        # Подготовка login и password под каждый сценарий
        if login_type == "valid":
            login = courier["login"]
        elif login_type == "missing":
            login = None  # отсутствует в payload
        else:  # invalid
            login = "nonexistent_courier_login_xyz"

        if password_type == "valid":
            password = courier["password"]
        elif password_type == "missing":
            password = None
        else:  # invalid
            password = "wrong_password"

        payload = {
            "login": login,
            "password": password,
        }
        # Для сценариев "missing" ключ в payload должен отсутствовать,
        # а не быть None — иначе API может вернуть другую ошибку
        if login_type == "missing":
            payload.pop("login")
        if password_type == "missing":
            payload.pop("password")

        # Отправка запроса на логин курьера
        response = requests.post(f"{BASE_URL}/api/v1/courier/login", json=payload)

        # Проверка ожидаемого статус-кода
        assert response.status_code == expected_status

        # Дополнительные проверки тела ответа для позитивного сценария
        if expected_status == 200:
            assert "id" in response.json()