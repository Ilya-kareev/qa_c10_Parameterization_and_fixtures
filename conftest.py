import os
import uuid
import pytest
import requests
from dotenv import load_dotenv

load_dotenv()

BASE_URL = os.getenv("BASE_URL")
if not BASE_URL:
    print("⚠️ BASE_URL не найден в .env — используется заглушка")
    BASE_URL = "http://localhost:8080"  # замените на актуальный URL API
print(f"✅ BASE_URL установлен: {BASE_URL}")

def generate_courier_data():
    login = f"courier_{uuid.uuid4().hex[:10]}"
    password = "pass1234"
    return {"login": login, "password": password}

@pytest.fixture
def courier():
    courier_data = generate_courier_data()

    create_response = requests.post(f"{BASE_URL}/api/v1/courier", json=courier_data)
    assert create_response.status_code == 201

    login_response = requests.post(
        f"{BASE_URL}/api/v1/courier/login",
        json={"login": courier_data["login"], "password": courier_data["password"]}
    )
    assert login_response.status_code == 200
    courier_id = login_response.json()["id"]

    yield {**courier_data, "id": courier_id}

    delete_response = requests.delete(f"{BASE_URL}/api/v1/courier/{courier_id}")
    if delete_response.status_code not in (200, 404):
        print(f"Ошибка при удалении курьера: {delete_response.status_code}") 