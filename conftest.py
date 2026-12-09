import os
import uuid
import pytest
import requests
from dotenv import load_dotenv

load_dotenv()

BASE_URL = os.getenv("BASE_URL")


# 1. Сначала объявляем вспомогательную функцию
def generate_courier_data():
    login = f"courier_{uuid.uuid4().hex[:10]}"
    password = "pass1234"
    return {
        "login": login,
        "password": password,
    }


# 2. Потом определяем фикстуру, которая её использует
@pytest.fixture
def courier():
    courier_data = generate_courier_data()

    # Создание курьера
    create_response = requests.post(f"{BASE_URL}/api/v1/courier", json=courier_data)
    assert create_response.status_code == 201, f"Не удалось создать курьера: {create_response.text}"

    # Авторизация для получения ID
    login_response = requests.post(
        f"{BASE_URL}/api/v1/courier/login",
        json={"login": courier_data["login"], "password": courier_data["password"]}
    )
    assert login_response.status_code == 200, f"Не удалось авторизоваться: {login_response.text}"

    # Проверяем наличие id в ответе при логине
    login_body = login_response.json()
    assert "id" in login_body, f"В ответе при логине отсутствует поле 'id': {login_body}"
    courier_id = login_body["id"]

    # Данные для тестов
    yield {**courier_data, "id": courier_id}

    # Teardown: удаление курьера
    delete_response = requests.delete(f"{BASE_URL}/api/v1/courier/{courier_id}")
    # Игнорируем ошибку, если курьер уже удалён (для стабильности тестов)
    if delete_response.status_code not in (200, 404):
        print(f"Ошибка при удалении курьера: {delete_response.status_code}, {delete_response.text}")