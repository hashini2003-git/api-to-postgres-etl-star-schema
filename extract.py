import requests


def extract_markets(per_page=100):
    """CoinGecko එකෙන් top coins ගන්නවා. Raw data list එකක් return කරනවා."""
    url = "https://api.coingecko.com/api/v3/coins/markets"
    params = {
        "vs_currency": "usd",
        "order": "market_cap_desc",
        "per_page": per_page,
        "page": 1,
    }
    response = requests.get(url, params=params, timeout=30)
    response.raise_for_status()  # 200 නොවෙන්නේ නම් error එකක් දානවා
    return response.json()


if __name__ == "__main__":
    data = extract_markets(5)
    print(f"Fetched {len(data)} coins")
    print(data[0]["id"], data[0]["current_price"])