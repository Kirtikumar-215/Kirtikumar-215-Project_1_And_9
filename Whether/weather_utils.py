"""
weather_utils.py
----------------
Utility functions for fetching, processing, and formatting weather data 
from the OpenWeatherMap API for the Streamlit application.
"""

from datetime import datetime, timezone, timedelta
import requests
import pandas as pd

# OpenWeatherMap Base URLs
CURRENT_WEATHER_URL = "https://api.openweathermap.org/data/2.5/weather"
FORECAST_URL = "https://api.openweathermap.org/data/2.5/forecast"

# Mapping weather condition groups/IDs to dynamic emojis & badges
WEATHER_EMOJI_MAP = {
    "Clear": "☀️",
    "Clouds": "☁️",
    "Rain": "🌧️",
    "Drizzle": "🌦️",
    "Thunderstorm": "🌩️",
    "Snow": "❄️",
    "Mist": "🌫️",
    "Smoke": "🌫️",
    "Haze": "🌫️",
    "Dust": "🧹",
    "Fog": "🌫️",
    "Sand": "⏳",
    "Ash": "🌋",
    "Squall": "💨",
    "Tornado": "🌪️"
}

def get_weather_emoji(main_condition: str, icon_code: str = "") -> str:
    """
    Returns an appropriate emoji based on the main weather condition string
    and optional OpenWeatherMap icon code.
    """
    # Night icon check (ends with 'n')
    is_night = icon_code.endswith("n") if icon_code else False

    if main_condition == "Clear":
        return "🌙" if is_night else "☀️"
    elif main_condition == "Clouds":
        return "🌥️" if is_night else "⛅"

    return WEATHER_EMOJI_MAP.get(main_condition, "🌡️")


def format_timestamp(timestamp: int, tz_offset_seconds: int = 0, fmt: str = "%I:%M %p") -> str:
    """
    Converts a UTC Unix timestamp and timezone offset into a formatted local time string.
    """
    utc_dt = datetime.fromtimestamp(timestamp, tz=timezone.utc)
    local_dt = utc_dt + timedelta(seconds=tz_offset_seconds)
    return local_dt.strftime(fmt)


def fetch_current_weather(city: str, api_key: str, units: str = "metric") -> dict:
    """
    Fetches the current weather data for a given city from OpenWeatherMap API.

    Returns:
        dict: Parsed dictionary containing formatted weather metrics or error details.
    """
    if not api_key:
        return {"error": "API Key missing. Please provide a valid OpenWeatherMap API Key."}

    params = {
        "q": city,
        "appid": api_key.strip(),
        "units": units
    }

    try:
        response = requests.get(CURRENT_WEATHER_URL, params=params, timeout=10)
        data = response.json()

        if response.status_code == 200:
            tz_offset = data.get("timezone", 0)
            sys_data = data.get("sys", {})
            main_data = data.get("main", {})
            wind_data = data.get("wind", {})
            weather_data = data.get("weather", [{}])[0]

            temp_unit = "°C" if units == "metric" else "°F"
            speed_unit = "m/s" if units == "metric" else "mph"

            main_condition = weather_data.get("main", "Unknown")
            icon_code = weather_data.get("icon", "")

            return {
                "success": True,
                "city": data.get("name"),
                "country": sys_data.get("country", ""),
                "temp": round(main_data.get("temp", 0), 1),
                "feels_like": round(main_data.get("feels_like", 0), 1),
                "temp_min": round(main_data.get("temp_min", 0), 1),
                "temp_max": round(main_data.get("temp_max", 0), 1),
                "humidity": main_data.get("humidity", 0),
                "pressure": main_data.get("pressure", 0),
                "wind_speed": wind_data.get("speed", 0),
                "description": weather_data.get("description", "").title(),
                "main_condition": main_condition,
                "emoji": get_weather_emoji(main_condition, icon_code),
                "icon_url": f"https://openweathermap.org/img/wn/{icon_code}@2x.png" if icon_code else "",
                "sunrise": format_timestamp(sys_data.get("sunrise", 0), tz_offset, "%I:%M %p"),
                "sunset": format_timestamp(sys_data.get("sunset", 0), tz_offset, "%I:%M %p"),
                "units": {
                    "temp": temp_unit,
                    "speed": speed_unit
                }
            }
        elif response.status_code == 404:
            return {"error": f"City '{city}' not found. Please check the spelling and try again."}
        elif response.status_code == 401:
            return {"error": "Invalid API Key. Please verify your OpenWeatherMap API Key."}
        else:
            return {"error": data.get("message", "An unexpected API error occurred.").capitalize()}

    except requests.exceptions.Timeout:
        return {"error": "Network timeout. Please check your internet connection and try again."}
    except requests.exceptions.RequestException as e:
        return {"error": f"Connection error: {str(e)}"}


def fetch_forecast(city: str, api_key: str, units: str = "metric") -> dict:
    """
    Fetches 5-day / 3-hour forecast data for a city and formats it into a pandas DataFrame.

    Returns:
        dict: Containing 'df' pandas DataFrame and list of daily summary dicts.
    """
    if not api_key:
        return {"error": "API Key missing."}

    params = {
        "q": city,
        "appid": api_key.strip(),
        "units": units
    }

    try:
        response = requests.get(FORECAST_URL, params=params, timeout=10)
        data = response.json()

        if response.status_code == 200:
            tz_offset = data.get("city", {}).get("timezone", 0)
            forecast_list = data.get("list", [])

            rows = []
            for item in forecast_list:
                dt_txt = item.get("dt_txt")
                dt_timestamp = item.get("dt", 0)
                main = item.get("main", {})
                weather = item.get("weather", [{}])[0]
                wind = item.get("wind", {})

                local_time_str = format_timestamp(dt_timestamp, tz_offset, "%b %d, %I:%M %p")
                short_day = format_timestamp(dt_timestamp, tz_offset, "%a %d")
                hour_str = format_timestamp(dt_timestamp, tz_offset, "%I %p")

                rows.append({
                    "datetime_str": local_time_str,
                    "date_short": short_day,
                    "hour": hour_str,
                    "dt_timestamp": dt_timestamp,
                    "temp": round(main.get("temp", 0), 1),
                    "feels_like": round(main.get("feels_like", 0), 1),
                    "humidity": main.get("humidity", 0),
                    "wind_speed": wind.get("speed", 0),
                    "condition": weather.get("main", ""),
                    "description": weather.get("description", "").title(),
                    "emoji": get_weather_emoji(weather.get("main", ""), weather.get("icon", ""))
                })

            df = pd.DataFrame(rows)

            # Extract daily summary (e.g. max/min temp per day)
            df['day_name'] = df['dt_timestamp'].apply(lambda x: format_timestamp(x, tz_offset, "%A (%b %d)"))
            daily_summary = []
            
            for day, group in df.groupby('day_name', sort=False):
                top_condition = group['condition'].mode()[0] if not group['condition'].empty else "Clear"
                daily_summary.append({
                    "day": day,
                    "max_temp": group['temp'].max(),
                    "min_temp": group['temp'].min(),
                    "condition": top_condition,
                    "emoji": get_weather_emoji(top_condition),
                    "avg_humidity": round(group['humidity'].mean())
                })

            return {
                "success": True,
                "df": df,
                "daily_summary": daily_summary
            }
        else:
            return {"error": data.get("message", "Failed to fetch forecast.").capitalize()}

    except requests.exceptions.RequestException:
        return {"error": "Failed to connect to forecast service."}
