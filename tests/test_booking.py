from datetime import date, timedelta
import pytest
pytestmark = pytest.mark.booking

#Получаем список бронирований(R)
@pytest.mark.smoke
@pytest.mark.positive
def test_get_booking_ids(api_client):
    response = api_client.get_booking_ids()
    assert response.status_code == 200, (
        f"Ожидался код 200, получен {response.status_code}"
    )

    response_body = response.json()
    assert isinstance(response_body, list), (
        "Ответ должен содержать список бронирований"
    )

    for booking in response_body:
        assert "bookingid" in booking, (
            "В элементе списка отсутствует идентификатор"
        )
        assert isinstance(booking["bookingid"], int), (
            "Идентификатор бронирования должен быть целым числом"
        )

#Создаем бронирование, с валидными данными(C)
@pytest.mark.smoke
@pytest.mark.positive
def test_create_booking(booking_factory, booking_data):
    response = booking_factory(booking_data)
    assert response.status_code == 200, (
        f"Ожидался код 200, получен {response.status_code}"
    )

    response_body = response.json()
    assert "bookingid" in response_body, (
        "В ответе отсутствует идентификатор бронирования"
    )
    assert isinstance(response_body["bookingid"], int), (
        "Идентификатор должен быть целым числом"
    )
    assert response_body["bookingid"] > 0, (
        "Идентификатор должен быть положительным числом"
    )
    assert "booking" in response_body, (
        "В ответе отсутствуют данные бронирования"
    )
    assert response_body["booking"] == booking_data, (
        "Данные созданного бронирования не совпадают с отправленными"
    )

#Получаем бронирование по id(R)
@pytest.mark.smoke
@pytest.mark.positive
def test_get_booking_by_id(api_client, created_booking):
    booking_id, original_data = created_booking

    response = api_client.get_booking(booking_id)
    assert response.status_code == 200, (
        f"Ожидался код 200, получен {response.status_code}"
    )
    assert response.json() == original_data, (
        "Полученные данные бронирования не совпадают с исходными"
    )

#Обновляем бронирование, полностью (U)
@pytest.mark.positive
def test_update_booking(api_client, auth_token, created_booking):
    booking_id, original_data = created_booking

    original_checkin = date.fromisoformat(
        original_data["bookingdates"]["checkin"]
    )

    new_checkin = original_checkin + timedelta(days=10)
    new_checkout = new_checkin + timedelta(days=7)

    updated_data = {
        "firstname": "Maria",
        "lastname": "Updated",
        "totalprice": 350,
        "depositpaid": False,
        "bookingdates": {
            "checkin": new_checkin.isoformat(),
            "checkout": new_checkout.isoformat()
        },
        "additionalneeds": "Dinner"
    }

    response = api_client.update_booking(
        booking_id,
        updated_data,
        token=auth_token
    )
    assert response.status_code == 200, (
        f"Ожидался код 200, получен {response.status_code}"
    )
    assert response.json() == updated_data, (
        "Данные в ответе не совпадают с обновлёнными"
    )

    # Проверка сохранения изменений
    get_response = api_client.get_booking(booking_id)
    assert get_response.status_code == 200, (
        "Не удалось получить обновлённое бронирование"
    )
    assert get_response.json() == updated_data, (
        "Обновлённые данные не были корректно сохранены"
    )

#Обновляем бронирование, частично (U)
@pytest.mark.positive
def test_partial_update_booking(
    api_client, auth_token, created_booking):
    booking_id, original_data = created_booking

    updated_fields = {
        "firstname": "Elena",
        "totalprice": 500
    }

    expected_data = original_data.copy()
    expected_data.update(updated_fields)

    response = api_client.partial_update_booking(
        booking_id,
        updated_fields,
        token=auth_token
    )

    assert response.status_code == 200, (
        f"Ожидался код 200, получен {response.status_code}"
    )
    assert response.json() == expected_data, (
        "Частичное обновление выполнено некорректно"
    )

    # Проверка сохранения изменений
    get_response = api_client.get_booking(booking_id)
    assert get_response.status_code == 200, (
        "Не удалось получить обновлённое бронирование"
    )
    assert get_response.json() == expected_data, (
        "Изменения не сохранены или изменились другие поля"
    )

#Удаляем бронирование (D)
@pytest.mark.positive
def test_delete_booking(api_client, auth_token, created_booking):
    booking_id, _ = created_booking

    response = api_client.delete_booking(
        booking_id,
        token=auth_token
    )
    assert response.status_code == 201, (
        f"Ожидался код 201, получен {response.status_code}"
    )

    # Проверка удаления
    get_response = api_client.get_booking(booking_id)
    assert get_response.status_code == 404, (
        "Удалённое бронирование всё ещё доступно"
    )

@pytest.mark.negative
@pytest.mark.parametrize(
    "method",
    ["PUT", "PATCH", "DELETE"]
)
@pytest.mark.parametrize(
    "token",
    [None, "invalid_token"],
    ids=["no_token", "invalid_token"]
)

#Обновляем/удаляем бронирование (негативные)
def test_booking_without_valid_auth(
    api_client, created_booking, method, token):
    booking_id, original_data = created_booking

    if method == "PUT":
        updated_data = original_data.copy()
        updated_data["totalprice"] = 999

        response = api_client.update_booking(
            booking_id,
            updated_data,
            token=token
        )
    elif method == "PATCH":
        response = api_client.partial_update_booking(
            booking_id,
            {"totalprice": 999},
            token=token
        )
    else:
        response = api_client.delete_booking(
            booking_id,
            token=token
        )
    assert response.status_code == 403, (
        f"Метод {method}: ожидался код 403, "
        f"получен {response.status_code}"
    )

    # Проверка неизменности исходных данных
    get_response = api_client.get_booking(booking_id)
    assert get_response.status_code == 200, (
        "Бронирование стало недоступно после запрещённой операции"
    )
    assert get_response.json() == original_data, (
        "Данные бронирования изменились без валидной авторизации"
    )