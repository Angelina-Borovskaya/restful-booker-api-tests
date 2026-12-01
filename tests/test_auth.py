import pytest
from config import USERNAME, PASSWORD
pytestmark = pytest.mark.auth

@pytest.mark.smoke
@pytest.mark.positive
def test_create_token(api_client):
    """Проверяет получение токена с валидными учётными данными."""
    username = USERNAME
    password = PASSWORD

    response = api_client.create_token(username, password)
    assert response.status_code == 200, (
        f"Ожидался код 200, получен {response.status_code}"
    )

    response_body = response.json()
    assert "token" in response_body, (
        "В ответе отсутствует токен"
    )
    assert isinstance(response_body["token"], str), (
        "Токен должен быть строкой"
    )
    assert response_body["token"], (
        "Получен пустой токен"
    )

@pytest.mark.negative
@pytest.mark.parametrize(
    "username, password",
    [
        (USERNAME, "wrong_password"),
        ("wrong_user", PASSWORD),
        ("wrong_user", "wrong_password"),
        ("", PASSWORD),
        (USERNAME, ""),
        ("", "")
    ],
    ids=[
        "invalid_password",
        "invalid_username",
        "invalid_credentials",
        "empty_username",
        "empty_password",
        "empty_credentials"
    ]
)

def test_create_token_invalid_credentials(
    api_client, username, password):
    """Проверяет отказ в выдаче токена при невалидных учётных данных."""
    response = api_client.create_token(username, password)
    assert response.status_code == 200, (
        f"Ожидался код 200, получен {response.status_code}"
    )

    response_body = response.json()
    assert "token" not in response_body, (
        "Сервер выдал токен при невалидных учётных данных"
    )
    assert response_body.get("reason") == "Bad credentials", (
        "Получено некорректное сообщение об ошибке"
    )
