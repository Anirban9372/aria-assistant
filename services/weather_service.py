import httpx
import asyncio
from config import WEATHER_CITY, WEATHER_COUNTRY


async def fetch_weather() -> dict:
    """
    Free weather via wttr.in — no API key ever needed.
    Returns temperature, condition, humidity, wind.
    """
    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.get(
            f"https://wttr.in/{WEATHER_CITY}?format=j1"
        )
        response.raise_for_status()
        data = response.json()

    current = data['current_condition'][0]
    area    = data['nearest_area'][0]

    return {
        'city':        WEATHER_CITY,
        'temp_c':      current['temp_C'],
        'temp_f':      current['temp_F'],
        'feels_like':  current['FeelsLikeC'],
        'humidity':    current['humidity'],
        'wind_kmph':   current['windspeedKmph'],
        'description': current['weatherDesc'][0]['value'],
        'visibility':  current['visibility'],
    }


async def format_weather(w: dict) -> str:
    return (
        f"Weather in {w['city']}:\n"
        f"  {w['description']}\n"
        f"  Temperature: {w['temp_c']}°C (feels like {w['feels_like']}°C)\n"
        f"  Humidity: {w['humidity']}%\n"
        f"  Wind: {w['wind_kmph']} km/h\n"
        f"  Visibility: {w['visibility']} km"
    )
