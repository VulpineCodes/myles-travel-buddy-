import requests
import os
from dotenv import load_dotenv, find_dotenv

RESTCOUNTRIES_API = "https://restcountries.com/v3.1/name/"

def get_country_info(name):
    try:
        res = requests.get(f"{RESTCOUNTRIES_API}{name}", verify=False)
        if res.status_code == 200:
            data = res.json()[0]
            return {
                "name": data.get("name", {}).get("common", name),
                "capital": data.get("capital", ["N/A"])[0],
                "region": data.get("region", "N/A"),
                "languages": ", ".join(data.get("languages", {}).values()),
                "flag": data.get("flag", "🌍")
            }
    except Exception as e:
        print(f"Error fetching country info: {e}")
    return None 