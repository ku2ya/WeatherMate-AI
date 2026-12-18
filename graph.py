
"""LangGraph 기반 멀티 에이전트 워크플로우."""

from __future__ import annotations

from datetime import date
from typing import Any, TypedDict

from langgraph.graph import END, START, StateGraph

from agents import (
    outfit_recommendation_agent,
    validation_agent,
    weather_analysis_agent,
)
from weather import get_weather


# 에이전트들이 작업 과정에서 공유하는 데이터의 구조를 정의합니다.
# 각 에이전트는 이 상태를 전달받고 필요한 정보를 추가하거나 수정합니다.
class WeatherMateState(TypedDict, total=False):
    city: str
    target_date: date
    style: str
    weather_data: dict[str, Any] | None
    weather_error: str | None
    weather_analysis: dict[str, Any] | None
    outfit: dict[str, Any]
    validation: dict[str, Any]
    agent_log: list[str]


def supervisor_agent(state: WeatherMateState) -> dict[str, Any]:
    """사용자 요청을 확인하고 다음 전문 에이전트에 전달합니다."""

    # 사용자가 선택한 지역과 날짜를 확인합니다.
    city = state.get("city")
    target_date = state.get("target_date")

    # 필수 입력값이 누락되면 오류 메시지를 반환합니다.
    if not city or not target_date:
        return {
            "weather_error": "지역과 날짜를 모두 입력해 주세요.",
            "agent_log": ["총괄 에이전트: 필수 입력값 확인 실패"],
        }

    # 입력값이 정상적으로 확인되면 다음 작업을 진행하도록 기록합니다.
    return {
        "agent_log": state.get("agent_log", []) + [
            f"총괄 에이전트: {city} / {target_date.isoformat()} 요청 접수 및 작업 분배"
        ]
    }


def weather_agent_node(state: WeatherMateState) -> dict[str, Any]:
    """날씨 API를 호출하고 조회 결과 또는 오류 정보를 상태에 저장합니다."""

    # 이전 단계에서 오류가 발생했다면 날씨 조회를 진행하지 않습니다.
    if state.get("weather_error"):
        return {"weather_data": None}

    try:
        # Open-Meteo API를 통해 선택한 지역과 날짜의 날씨 정보를 가져옵니다.
        data = get_weather(state["city"], state["target_date"])

        # 날씨 조회에 성공하면 결과와 에이전트 실행 기록을 반환합니다.
        return {
            "weather_data": data,
            "agent_log": state.get("agent_log", []) + [
                "날씨 조회 에이전트: Open-Meteo 예보 수신 성공"
            ],
        }

    except Exception as exc:
        # API 조회에 실패하면 오류 내용을 저장하고 대체 안내 경로로 전환합니다.
        return {
            "weather_data": None,
            "weather_error": str(exc),
            "agent_log": state.get("agent_log", []) + [
                "날씨 조회 에이전트: API 조회 실패, 대체 안내 경로로 전환"
            ],
        }


def build_graph():
    """총괄 → 날씨 조회 → 날씨 분석 → 코디 → 검증 순서로 그래프를 구성합니다."""

    # 멀티 에이전트가 공유할 상태 구조를 기반으로 워크플로우를 생성합니다.
    workflow = StateGraph(WeatherMateState)

    # 각 에이전트를 워크플로우의 노드로 등록합니다.
    workflow.add_node("supervisor", supervisor_agent)
    workflow.add_node("weather", weather_agent_node)
    workflow.add_node("analysis", weather_analysis_agent)
    workflow.add_node("outfit", outfit_recommendation_agent)
    workflow.add_node("validation", validation_agent)

    # 시작 노드부터 각 에이전트의 실행 순서를 연결합니다.
    workflow.add_edge(START, "supervisor")
    workflow.add_edge("supervisor", "weather")
    workflow.add_edge("weather", "analysis")
    workflow.add_edge("analysis", "outfit")
    workflow.add_edge("outfit", "validation")

    # 검증 에이전트의 작업이 끝나면 워크플로우를 종료합니다.
    workflow.add_edge("validation", END)

    # 구성한 그래프를 실행 가능한 형태로 컴파일합니다.
    return workflow.compile()


# 애플리케이션에서 사용할 멀티 에이전트 그래프를 생성합니다.
weather_mate_graph = build_graph()


def run_workflow(city: str, target_date: date, style: str) -> dict[str, Any]:
    """앱에서 호출하는 단일 진입점입니다."""

    # 사용자 입력값을 바탕으로 워크플로우의 초기 상태를 설정합니다.
    initial_state: WeatherMateState = {
        "city": city,
        "target_date": target_date,
        "style": style,
        "agent_log": [],
        "weather_data": None,
        "weather_error": None,
        "weather_analysis": None,
        "outfit": {},
        "validation": {},
    }

    # 초기 상태를 그래프에 전달하고 모든 에이전트의 작업 결과를 반환합니다.
    return weather_mate_graph.invoke(initial_state)