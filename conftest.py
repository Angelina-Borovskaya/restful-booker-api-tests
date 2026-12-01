from datetime import date, timedelta
import pytest
from clients.booker_client import BookerClient
from config import BASE_URL, REQUEST_TIMEOUT, USERNAME, PASSWORD

@pytest.fixture(scope="session")
def base_url():
    """Возвращает базовый URL сервиса Restful Booker."""
    return BASE_URL

@pytest.fixture(scope="session")
def api_client(base_url):
    """Создаёт API-клиент для взаимодействия с Restful Booker."""
    return BookerClient(
        base_url=base_url,
        timeout=REQUEST_TIMEOUT
    )

@pytest.fixture(scope="function")
def auth_token(api_client):
    """Получает токен авторизации для выполнения защищённых запросов."""
    response = api_client.create_token(
        USERNAME,
        PASSWORD
    )
    assert response.status_code == 200, (
        f"Не удалось выполнить аутентификацию: {response.status_code}"
    )

    token = response.json().get("token")
    assert isinstance(token, str), "Токен должен быть строкой"
    assert token, "Не удалось получить токен авторизации"
    return token

@pytest.fixture
def booking_data():
    """Формирует валидные тестовые данные бронирования с динамическими датами."""
    checkin = date.today() + timedelta(days=30)
    checkout = checkin + timedelta(days=5)

    return {
        "firstname": "Anna",
        "lastname": "Test",
        "totalprice": 150,
        "depositpaid": True,
        "bookingdates": {
            "checkin": checkin.isoformat(),
            "checkout": checkout.isoformat()
        },
        "additionalneeds": "Breakfast"
    }


@pytest.fixture
def booking_factory(api_client, auth_token):
    """Предоставляет функцию создания бронирований и выполняет их очистку после завершения теста."""
    created_ids = []

    def create_booking(payload):
        response = api_client.create_booking(payload)

        if response.status_code == 200:
            booking_id = response.json().get("bookingid")

            if isinstance(booking_id, int):
                created_ids.append(booking_id)

        return response

    yield create_booking

    for booking_id in created_ids:
        get_response = api_client.get_booking(booking_id)

        if get_response.status_code == 404:
            continue
        assert get_response.status_code == 200, (
            f"Не удалось получить бронирование {booking_id}"
        )

        delete_response = api_client.delete_booking(
            booking_id,
            token=auth_token
        )
        assert delete_response.status_code == 201, (
            f"Не удалось удалить бронирование {booking_id}"
        )

        check_response = api_client.get_booking(booking_id)
        assert check_response.status_code == 404, (
            f"Бронирование {booking_id} не было удалено"
        )


@pytest.fixture
def created_booking(booking_factory, booking_data):
    """Создаёт тестовое бронирование и возвращает его идентификатор и исходные данные."""
    response = booking_factory(booking_data)
    assert response.status_code == 200, (
        f"Не удалось создать тестовое бронирование: {response.status_code}"
    )

    booking_id = response.json()["bookingid"]
    return booking_id, booking_data
