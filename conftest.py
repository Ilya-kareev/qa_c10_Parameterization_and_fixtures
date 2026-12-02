import os
import uuid

import pytest
import requests
from dotenv import load_dotenv

load_dotenv()

BASE_URL = os.getenv("BASE_URL")


def generate_courier_data():
    """Генерирует уникальные данные курьера."""
    login = f"courier_{uuid.uuid4().hex[:10]}"
    password = "pass1234"
    first_name = "TestCourier"
    return {
        "login": login,
        "password": password,
        "firstName": first_name
    }


@pytest.fixture
def courier():
    """
    Фикстура:
    1. Генерирует уникального курьера.
    2. Создаёт его через API.
    3. Передаёт данные тесту.
    4. После теста удаляет курьера (yield + teardown).
    """
    courier_data = generate_courier_data()

    # Создание курьера
    response = requests.post(f"{BASE_URL}/api/v1/courier", json=courier_data)
    assert response.status_code == 201, (
        f"Не удалось создать курьера: {response.status_code} {response.text}"
    )

    # Получение ID курьера (нужен для удаления)
    login_response = requests.post(
        f"{BASE_URL}/api/v1/courier/login",
        json={
            "login": courier_data["login"],
            "password": courier_data["password"]
        }
    )
    assert login_response.status_code == 200, (
        f"Не удалось авторизоваться: {login_response.status_code} {login_response.text}"
    )
    courier_id = login_response.json()["id"]

    # Передаём тесту и данные, и id
    yield {**courier_data, "id": courier_id}

    # Teardown: удаление курьера после теста
    delete_response = requests.delete(f"{BASE_URL}/api/v1/courier/{courier_id}")
    assert delete_response.status_code == 200, (
        f"Не удалось удалить курьера: {delete_response.status_code} {delete_response.text}"
    )
    #готово