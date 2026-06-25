import os 
from dotenv import load_dotenv

load_dotenv()

BEARER = os.getenv("BEARER")
AUTH_TOKEN = os.getenv("AUTH_TOKEN")
CT0 = os.getenv("CT0")

HEADERS = {
    "Authorization": f"Bearer {BEARER}",
    "X-Csrf-Token": f"{CT0}",
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/149.0.0.0 Safari/537.36",
    "Cookie": f"ct0={CT0}; auth_token={AUTH_TOKEN}",
}
