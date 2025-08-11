# helper/flights_utils.py

import os
import requests
from dotenv import load_dotenv, find_dotenv

# === Load environment variables ===
load_dotenv(find_dotenv())

# Only set SSL_CERT_FILE if REQUESTS_CA_BUNDLE exists
ca_bundle = os.getenv("REQUESTS_CA_BUNDLE")
if ca_bundle:
    os.environ["SSL_CERT_FILE"] = ca_bundle

def search_flights_google_flights_api(departure_id, arrival_id, outbound_date, return_date, api_key=None):
    if not api_key:
        api_key = os.getenv("GOOGLE_SEARCH_API")  # Use the correct key from your .env file

    url = "https://serpapi.com/search"
    params = {
        "engine": "google_flights",
        "departure_id": departure_id,
        "arrival_id": arrival_id,
        "outbound_date": outbound_date,
        "return_date": return_date,
        "currency": "USD",
        "hl": "en",
        "api_key": api_key,
        "deep_search": False
    }

    response = requests.get(url, params=params, verify=False)
    response.raise_for_status()
    result = response.json()

    return result.get("best_flights", []) + result.get("other_flights", []) 