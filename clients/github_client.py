import requests
from config import GITHUB_TOKEN, BASE_URL

headers = {
    "Authorization": f"token {GITHUB_TOKEN}",
    "Accept": "application/vnd.github+json"
}

def github_get(endpoint: str):
    url = f"{BASE_URL}{endpoint}"
    response = requests.get(url, headers=headers)
    response.raise_for_status()
    return response.json()


def github_get_raw(endpoint: str):
    """Get raw response (used for logs download)"""
    url = f"{BASE_URL}{endpoint}"
    response = requests.get(url, headers=headers)
    response.raise_for_status()
    return response.content