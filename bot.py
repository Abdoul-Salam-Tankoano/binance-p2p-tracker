import requests
import pandas as pd
import json
from datetime import datetime
import os

# Configuration
FIAT_CURRENCIES = ['MAD', 'XOF'] 
ASSET = 'USDT'
TRADE_TYPE = 'BUY'
PAY_TYPES = [] 
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
    "Content-Type": "application/json"
}

def fetch_p2p_price(fiat, asset, trade_type, pay_types=[]):
    url = "https://p2p.binance.com/bapi/c2c/v2/friendly/c2c/adv/search"
    payload = {
        "asset": asset, "fiat": fiat, "merchantCheck": False, "page": 1,
        "payTypes": pay_types, "publisherType": None, "rows": 10, "tradeType": trade_type
    }
    try:
        response = requests.post(url, headers=HEADERS, json=payload, timeout=10)
        data = response.json()
        if data['code'] == '000000' and data['data']:
            results = []
            for ad in ads:
                results.append({
                    "timestamp": datetime.now().isoformat(),
                    "fiat": fiat,
                    "price": float(ad['adv']['price']),
                    "advertiser": ad['advertiser']['nickName'],
                    "payment_methods": ", ".join([m['identifier'] for m in ad['adv']['tradeMethods']])
                })
            return results
    except Exception as e:
        print(f"Error fetching {fiat}: {e}")
    return []

def main():
    all_data = []
    for fiat in FIAT_CURRENCIES:
        print(f"Checking {fiat}...")
        prices = fetch_p2p_price(fiat, ASSET, TRADE_TYPE, PAY_TYPES)
        if prices:
            all_data.extend(prices)
    
    if all_data:
        df = pd.DataFrame(all_data)
        file_exists = os.path.isfile('p2p_prices.csv')
        # If file exists, read it to ensure columns match or append
        df.to_csv('p2p_prices.csv', mode='a', header=not file_exists, index=False)
        print("Data saved.")

if __name__ == "__main__":
    main()
