import pytest

@pytest.mark.smoke
@pytest.mark.positive
def test_health_check(api_client):
    """Проверяет доступность API сервиса Restful Booker."""
    response = api_client.health_check()
    assert response.status_code == 201, (
        f"Ожидался код 201, получен {response.status_code}"
    )
