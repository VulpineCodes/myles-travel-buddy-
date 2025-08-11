import os
import requests
from dotenv import load_dotenv, find_dotenv

load_dotenv(find_dotenv())
UNSPLASH_ACCESS_KEY = os.getenv("UNSPLASH_ACCESS_KEY")

UNSPLASH_URL = "https://api.unsplash.com/search/photos"

def get_unsplash_image(query):
    if not UNSPLASH_ACCESS_KEY:
        return None
    params = {
        "query": query,
        "client_id": UNSPLASH_ACCESS_KEY,
        "per_page": 1,
        "orientation": "landscape"
    }
    try:
        resp = requests.get(UNSPLASH_URL, params=params)
        resp.raise_for_status()
        data = resp.json()
        if data["results"]:
            return data["results"][0]["urls"]["regular"]
    except Exception as e:
        print(f"Unsplash API error: {e}")
    return None 