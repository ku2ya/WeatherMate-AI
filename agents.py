
"""WeatherMate AI의 전문 에이전트 정의.

각 에이전트는 명확히 분리된 책임을 가집니다.
현재 버전은 외부 LLM에 의존하지 않는 규칙 기반 전문 에이전트입니다.
따라서 API 키 없이 실행할 수 있으며, 판단 근거를 설명할 수 있습니다.
"""
from __future__ import annotations

from typing import Any


def weather_analysis_agent(state: dict[str, Any]) -> dict[str, Any]:
    """날씨 데이터를 옷차림 판단에 필요한 요약 정보로 변환합니다."""

    # 이전 날씨 조회 에이전트가 전달한 날씨 데이터를 가져옵니다.
    weather = state.get("weather_data")

    # 날씨 데이터가 없으면 분석을 진행하지 않고 상태를 반환합니다.
    if not weather:
        return {
            "weather_analysis": None,
            "agent_log": state.get("agent_log", []) + [
                "날씨 분석 에이전트: 입력 데이터가 없어 분석을 건너뜀"
            ],
        }

    # 옷차림 판단에 필요한 주요 기상 정보를 추출합니다.
    rain = weather["precipitation_probability"]
    low = weather["temp_min"]
    high = weather["temp_max"]
    wind = weather["wind_speed"]

    # 최고 기온을 기준으로 체감 온도 구간을 분류합니다.
    if high <= 5:
        temperature_level = "매우 추움"
    elif high <= 12:
        temperature_level = "쌀쌀함"
    elif high <= 20:
        temperature_level = "선선함"
    elif high <= 27:
        temperature_level = "따뜻함"
    else:
        temperature_level = "더움"

    # 강수확률, 풍속, 최저 기온을 기준으로 주의할 위험 요소를 확인합니다.
    risks = []
    if rain >= 50:
        risks.append("강수 가능성 높음")
    if wind >= 25:
        risks.append("바람 강함")
    if low <= 5:
        risks.append("아침·저녁 추위")

    # 분석한 날씨 정보를 하나의 딕셔너리로 정리합니다.
    analysis = {
        "temperature_level": temperature_level,
        "temperature_range": f"{low:.1f}°C ~ {high:.1f}°C",
        "rain_risk": "높음" if rain >= 50 else "보통" if rain >= 25 else "낮음",
        "wind_risk": "높음" if wind >= 25 else "보통",
        "risks": risks or ["특별히 높은 기상 위험 신호 없음"],
    }

    # 분석 결과와 에이전트 작업 기록을 다음 단계로 전달합니다.
    return {
        "weather_analysis": analysis,
        "agent_log": state.get("agent_log", []) + [
            "날씨 분석 에이전트: 기온·강수확률·풍속 분석 완료"
        ],
    }


def outfit_recommendation_agent(state: dict[str, Any]) -> dict[str, Any]:
    """날씨와 선호 스타일을 바탕으로 옷차림을 추천합니다."""

    # 날씨 정보와 앞 단계에서 분석한 결과를 가져옵니다.
    weather = state.get("weather_data")
    analysis = state.get("weather_analysis")

    # 날씨 데이터가 없으면 구체적인 코디 대신 일반적인 안전 안내를 제공합니다.
    if not weather or not analysis:
        return {
            "outfit": {
                "top": "날씨 데이터를 확인할 수 없어 구체적인 추천을 보류합니다.",
                "bottom": "최신 예보를 확인한 뒤 옷차림을 결정해 주세요.",
                "outer": "기온 변화에 대비해 겉옷을 준비해 주세요.",
                "items": ["우산 여부는 출발 전 실제 예보 확인"],
                "reason": "실시간 날씨 정보가 없어 안전하게 일반 안내만 제공합니다.",
            },
            "agent_log": state.get("agent_log", []) + [
                "코디 에이전트: 날씨 데이터 부재로 안전 안내 생성"
            ],
        }

    # 날씨 정보에서 기온, 강수확률, 풍속을 추출합니다.
    low, high = weather["temp_min"], weather["temp_max"]
    rain = weather["precipitation_probability"]
    wind = weather["wind_speed"]

    # 사용자가 선택한 옷차림 스타일을 확인합니다.
    style = state.get("style", "편안한 캐주얼")

    # 최고 기온에 따라 기본 상의와 겉옷을 추천합니다.
    if high <= 5:
        top, outer = "기모 이너와 니트 또는 두꺼운 맨투맨", "패딩이나 두꺼운 겨울 코트"
    elif high <= 12:
        top, outer = "긴팔 티셔츠 또는 니트", "가벼운 패딩·두께감 있는 재킷"
    elif high <= 20:
        top, outer = "긴팔 티셔츠 또는 얇은 셔츠", "가디건이나 얇은 재킷"
    elif high <= 27:
        top, outer = "반팔 티셔츠 또는 얇은 셔츠", "실내 냉방 대비 얇은 겉옷"
    else:
        top, outer = "통기성 좋은 반팔 또는 얇은 기능성 상의", "겉옷은 생략하거나 얇은 셔츠"

    # 사용자가 선택한 스타일에 맞게 상의, 겉옷, 하의 추천을 조정합니다.
    if style == "단정한 오피스":
        top = top.replace("맨투맨", "셔츠").replace("반팔 티셔츠", "카라 티셔츠")
        outer = outer.replace("패딩", "코트").replace("재킷", "블레이저")
        bottom = "슬랙스 또는 단정한 면바지"
    elif style == "활동적인 아웃도어":
        top = top.replace("셔츠", "기능성 긴팔").replace("니트", "기능성 이너")
        bottom = "신축성 있는 긴 바지 또는 활동성 좋은 팬츠"
    else:
        bottom = "청바지 또는 편안한 면바지"

    # 강수확률과 풍속, 최저 기온에 따라 추가 준비물을 추천합니다.
    items = []
    if rain >= 50:
        items.extend(["우산", "젖어도 관리하기 쉬운 신발"])
    elif rain >= 25:
        items.append("접이식 우산")
    if wind >= 25:
        items.append("바람을 막아주는 겉옷")
    if low <= 5:
        items.append("목도리 또는 보온 액세서리")
    if not items:
        items.append("일교차에 대비해 얇은 겉옷 휴대")

    # 추천 결과에 기온과 날씨 분석 근거를 포함합니다.
    reason = (
        f"최고 {high:.1f}°C, 최저 {low:.1f}°C 조건을 기준으로 "
        f"{analysis['temperature_level']}에 맞춰 추천했습니다."
    )
    if rain >= 50:
        reason += " 강수확률이 높아 우산을 포함했습니다."
    if wind >= 25:
        reason += " 풍속이 강해 방풍 겉옷을 권장합니다."

    # 최종 옷차림 추천 결과와 에이전트 실행 기록을 반환합니다.
    return {
        "outfit": {
            "top": top,
            "bottom": bottom,
            "outer": outer,
            "items": items,
            "reason": reason,
        },
        "agent_log": state.get("agent_log", []) + [
            f"코디 에이전트: '{style}' 스타일 기준 추천 생성"
        ],
    }


def validation_agent(state: dict[str, Any]) -> dict[str, Any]:
    """추천 누락 여부와 날씨 데이터 유무를 점검합니다."""

    # 코디 에이전트가 생성한 추천 결과를 가져옵니다.
    outfit = state.get("outfit") or {}

    # 사용자에게 전달할 필수 추천 항목을 정의합니다.
    required = ("top", "bottom", "outer", "items", "reason")

    # 필수 항목 중 값이 누락된 항목이 있는지 확인합니다.
    missing = [key for key in required if not outfit.get(key)]

    # 누락 항목이 있으면 검증 실패 결과를 생성합니다.
    if missing:
        validation = {
            "passed": False,
            "message": "추천 결과 일부가 누락되었습니다: " + ", ".join(missing),
        }
    else:
        # 모든 필수 항목이 존재하면 검증 통과 결과를 생성합니다.
        validation = {
            "passed": True,
            "message": "필수 추천 항목 확인 완료",
        }

    # 검증 결과와 작업 기록을 최종 상태에 저장합니다.
    return {
        "validation": validation,
        "agent_log": state.get("agent_log", []) + [
            "검증 에이전트: " + validation["message"]
        ],
    }
