import httpx
from fastapi import HTTPException, status


class ExternalWeatherService:
    def __init__(self):
        self.base_url = "https://api.open-meteo.com/v1/forecast"

    async def get_weather(self, latitude: float = 55.7558, longitude: float = 37.6173):
        params = {
            "latitude": latitude,
            "longitude": longitude,
            "current": "temperature_2m,precipitation,wind_speed_10m",
            "timezone": "auto",
        }

        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(self.base_url, params=params)
        except httpx.TimeoutException:
            raise HTTPException(
                status_code=status.HTTP_504_GATEWAY_TIMEOUT,
                detail="External weather API timeout",
            )
        except httpx.RequestError:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="External weather API unavailable",
            )

        if response.status_code != 200:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="External weather API bad response",
            )

        data = response.json()
        current = data.get("current") or {}

        return {
            "source": "Open-Meteo",
            "latitude": data.get("latitude"),
            "longitude": data.get("longitude"),
            "timezone": data.get("timezone"),
            "temperature": current.get("temperature_2m"),
            "precipitation": current.get("precipitation"),
            "wind_speed": current.get("wind_speed_10m"),
            "units": data.get("current_units") or {},
        }
