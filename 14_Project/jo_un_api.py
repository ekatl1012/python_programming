import requests

def get_joun():
    try:
        url = "https://api.adviceslip.com/advice"
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        data = response.json()
        return data.get("slip", {}).get("advice", "")
    except Exception as e:
        print(f"OPEN API 오류 발생: {e}")
        return ""

import requests

def get_rest_api_data():
    url = "https://rest-api-test-self.vercel.app/api/4"
    try:
        response = requests.get(url)
        if response.status_code == 200:
            return response.json()
    except Exception as e:
        print(f"Error: {e}")
    return []
