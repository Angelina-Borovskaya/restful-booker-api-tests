import requests

class BookerClient:
    """Клиент для взаимодействия с REST API сервиса Restful Booker."""
    def __init__(self, base_url, timeout=15):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def _request(self, method, endpoint, **kwargs):
        """Формирует и отправляет HTTP-запрос к API."""
        url = f"{self.base_url}{endpoint}"

        return requests.request(
            method=method,
            url=url,
            timeout=self.timeout,
            **kwargs
        )

    def health_check(self):
        """Проверяет доступность сервиса."""
        return self._request("GET", "/ping")

    def create_token(self, username, password):
        """Отправляет запрос на получение токена."""
        payload = {
            "username": username,
            "password": password
        }

        return self._request(
            "POST",
            "/auth",
            json=payload
        )

    def get_booking_ids(self, params=None):
        """Получает список идентификаторов бронирований."""
        return self._request(
            "GET",
            "/booking",
            params=params
        )

    def get_booking(self, booking_id):
        """Получает данные бронирования по идентификатору."""
        return self._request(
            "GET",
            f"/booking/{booking_id}"
        )

    def create_booking(self, payload):
        """Отправляет запрос на создание бронирования."""
        return self._request(
            "POST",
            "/booking",
            json=payload
        )

    def update_booking(self, booking_id, payload, token=None):
        """Отправляет запрос на полное обновление бронирования."""
        if token is not None:
            cookies = {"token": token}
        else:
            cookies = {}

        return self._request(
            "PUT",
            f"/booking/{booking_id}",
            json=payload,
            cookies=cookies
        )

    def partial_update_booking(self, booking_id, payload, token=None):
        """Отправляет запрос на частичное обновление бронирования."""
        cookies = {"token": token} if token is not None else {}

        return self._request(
            "PATCH",
            f"/booking/{booking_id}",
            json=payload,
            cookies=cookies
        )

    def delete_booking(self, booking_id, token=None):
        """Отправляет запрос на удаление бронирования."""
        cookies = {"token": token} if token is not None else {}

        return self._request(
            "DELETE",
            f"/booking/{booking_id}",
            cookies=cookies
        )