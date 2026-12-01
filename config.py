import os
from dotenv import load_dotenv
load_dotenv()
BASE_URL = os.getenv(
    "BASE_URL",
    "https://restful-booker.herokuapp.com"
)
REQUEST_TIMEOUT = int(
    os.getenv("REQUEST_TIMEOUT", "15")
)
USERNAME = os.getenv("BOOKER_USERNAME", "admin")
PASSWORD = os.getenv("BOOKER_PASSWORD", "password123")
