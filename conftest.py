import os
import uuid
import pytest
import requests
from dotenv import load_dotenv

# 1. Загружаем переменные окружения
load_dotenv()

# 2. Получаем BASE_URL и сразу проверяем его наличие
BASE_URL = os.getenv("BASE_URL")
if not BASE_URL:
    raise RuntimeError(
        "❌ Переменная окружения BASE_URL не найдена! "
        "Проверьте, что файл .env существует в корне проекта и содержит строку BASE_URL=..."
    )
print(f"✅ BASE_URL установлен: {BASE_URL}")


def generate_courier_data():
    login = f"courier_{uuid.uuid4().hex[:10]}"
    password = "pass1234"
    return {
        "login": login,
        "password": password,
    }


@pytest.fixture
def courier():
    print("🚀 Начало фикстуры courier: генерация данных...")
    courier_data = generate_courier_data()
    print(f"📦 Сгенерирован курьер: login={courier_data['login']}")

    # --- Шаг 1: Создание курьера ---
    print("📥 Отправка запроса на создание курьера...")
    create_response = requests.post(
        f"{BASE_URL}/api/v1/courier", 
        json=courier_data
    )
    print(f"📥 Create response: {create_response.status_code} — {create_response.text[:150]}")
    assert create_response.status_code == 201, (
        f"Не удалось создать курьера. Ожидался статус 201, получен {create_response.status_code}. "
        f"Ответ: {create_response.text}"
    )

    # --- Шаг 2: Авторизация для получения ID ---
    print("🔐 Отправка запроса на авторизацию для получения ID...")
    login_response = requests.post(
        f"{BASE_URL}/api/v1/courier/login",
        json={"login": courier_data["login"], "password": courier_data["password"]}
    )
    print(f"🔐 Login response: {login_response.status_code} — {login_response.text[:150]}")
    assert login_response.status_code == 200, (
        f"Не удалось авторизоваться. Ожидался статус 200, получен {login_response.status_code}. "
        f"Ответ: {login_response.text}"
    )

    login_body = login_response.json()
    assert "id" in login_body, (
        f"В ответе при логине отсутствует поле 'id'. Тело ответа: {login_body}"
    )
    courier_id = login_body["id"]
    print(f"🆔 Получен ID курьера: {courier_id}")

    # --- Yield: передача данных в тест ---
    yield {**courier_data, "id": courier_id}

    # --- Teardown: удаление курьера ---
    print(f"🗑️ Удаление курьера с ID {courier_id}...")
    delete_response = requests.delete(f"{BASE_URL}/api/v1/courier/{courier_id}")
    print(f"🗑️ Delete response: {delete_response.status_code} — {delete_response.text[:150]}")
    
    if delete_response.status_code not in (200, 404):
        # 404 допустим, если курьер был удалён кем-то другим или тест упал посередине
        print(f"⚠️ Предупреждение: курьер не удалён корректно. Статус: {delete_response.status_code}, ответ: {delete_response.text}")
        #Конец