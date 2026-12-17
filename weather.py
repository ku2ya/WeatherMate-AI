"""Open-Meteo 날씨 데이터 수집 모듈.

API 키가 필요 없는 Open-Meteo Forecast API를 사용합니다.
실제 API 응답을 그대로 사용하며, 임의의 날씨 데이터로 대체하지 않습니다.
"""
from __future__ import annotations

from datetime import date, timedelta
from typing import Any

import requests

CITIES: dict[str, dict[str, float | str]] = {
    "서울": {"latitude": 37.5665, "longitude": 126.9780, "timezone": "Asia/Seoul"},
    "부산": {"latitude": 35.1796, "longitude": 129.0756, "timezone": "Asia/Seoul"},
    "제주": {"latitude": 33.4996, "longitude": 126.5312, "timezone": "Asia/Seoul"},
    "대구": {"latitude": 35.8714, "longitude": 128.6014, "timezone": "Asia/Seoul"},
    "인천": {"latitude": 37.4563, "longitude": 126.7052, "timezone": "Asia/Seoul"},
    "도쿄": {"latitude": 35.6762, "longitude": 139.6503, "timezone": "Asia/Tokyo"},
    "오사카": {"latitude": 34.6937, "longitude": 135.5023, "timezone": "Asia/Tokyo"},
}

WEATHER_LABELS = {
    0: "맑음", 1: "대체로 맑음", 2: "부분적으로 흐림", 3: "흐림",
    45: "안개", 48: "착빙성 안개",
    51: "약한 이슬비", 53: "이슬비", 55: "강한 이슬비",
    56: "약한 어는 이슬비", 57: "강한 어는 이슬비",
    61: "약한 비", 63: "비", 65: "강한 비",
    66: "약한 어는 비", 67: "강한 어는 비",
    71: "약한 눈", 73: "눈", 75: "강한 눈", 77: "싸락눈",
    80: "약한 소나기", 81: "소나기", 82: "강한 소나기",
    85: "약한 눈 소나기", 86: "강한 눈 소나기",
    95: "뇌우", 96: "우박을 동반한 뇌우", 99: "강한 우박 뇌우",
}


class WeatherServiceError(RuntimeError):
    """날씨 API 호출 또는 응답 처리 실패."""


def get_weather(city: str, target_date: date, timeout: int = 12) -> dict[str, Any]:
    """선택한 도시와 날짜의 일별 예보를 조회합니다."""
    if city not in CITIES:
        raise WeatherServiceError(f"지원하지 않는 지역입니다: {city}")

    today = date.today()
    day_offset = (target_date - today).days
    if day_offset < 0 or day_offset > 15:
        raise WeatherServiceError("조회 가능한 날짜는 오늘부터 15일 뒤까지입니다.")

    location = CITIES[city]
    params = {
        "latitude": location["latitude"],
        "longitude": location["longitude"],
        "daily": (
            "weather_code,temperature_2m_max,temperature_2m_min,"
            "precipitation_probability_max,wind_speed_10m_max"
        ),
        "forecast_days": 16,
        "timezone": location["timezone"],
    }

    last_error: Exception | None = None
    for attempt in range(2):
        try:
            response = requests.get(
                "https://api.open-meteo.com/v1/forecast",
                params=params,
                timeout=timeout,
            )
            response.raise_for_status()
            payload = response.json()
            daily = payload.get("daily", {})
            dates = daily.get("time", [])
            if target_date.isoformat() not in dates:
                raise WeatherServiceError("선택한 날짜의 예보 데이터가 응답에 없습니다.")

            index = dates.index(target_date.isoformat())
            code = int(daily["weather_code"][index])
            return {
                "city": city,
                "date": target_date.isoformat(),
                "weather_code": code,
                "weather": WEATHER_LABELS.get(code, "날씨 정보"),
                "temp_max": float(daily["temperature_2m_max"][index]),
                "temp_min": float(daily["temperature_2m_min"][index]),
                "precipitation_probability": int(
                    daily["precipitation_probability_max"][index] or 0
                ),
                "wind_speed": float(daily["wind_speed_10m_max"][index]),
                "source": "Open-Meteo",
            }
        except (requests.RequestException, ValueError, KeyError, TypeError) as exc:
            last_error = exc
        except WeatherServiceError:
            raise

    raise WeatherServiceError(
        f"날씨 정보를 가져오지 못했습니다. 잠시 후 다시 시도해 주세요. ({last_error})"
    )
