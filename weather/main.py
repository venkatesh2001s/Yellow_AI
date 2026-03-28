import asyncio
import aiohttp
import json
import os
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("OPENWEATHER_API_KEY")

URL = "http://api.openweathermap.org/data/2.5/weather"

async def fetch_weather(session, city):
    try:
        params = {"q": city, "appid": API_KEY}
        async with session.get(URL, params=params) as response:
            if response.status != 200:
                print(f"Error fetching {city}")
                return city, None
            data = await response.json()
            return city, data["weather"][0]["main"]
    except Exception as e:
        print(f"Exception for {city}: {e}")
        return city, None

def generate_apology(name, city, weather):
    return f"Hi {name}, your order to {city} is delayed due to {weather.lower()}. We appreciate your patience!"

async def main():
    with open("orders.json") as f:
        orders = json.load(f)

    async with aiohttp.ClientSession() as session:
        tasks = [fetch_weather(session, order["city"]) for order in orders]
        results = await asyncio.gather(*tasks)

    weather_map = dict(results)

    for order in orders:
        weather = weather_map.get(order["city"])

        if weather in ["Rain", "Snow", "Extreme"]:
            order["status"] = "Delayed"
            print(generate_apology(order["customer"], order["city"], weather))
        elif weather is None:
            order["status"] = "Error"

    with open("updated_orders.json", "w") as f:
        json.dump(orders, f, indent=2)

if __name__ == "__main__":
    asyncio.run(main())
