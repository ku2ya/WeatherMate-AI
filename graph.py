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
    city = state.get("city")
    target_date = state.get("target_date")
    if not city or not target_date:
        return {
            "weather_error": "지역과 날짜를 모두 입력해 주세요.",
            "agent_log": ["총괄 에이전트: 필수 입력값 확인 실패"],
        }
    return {
        "agent_log": state.get("agent_log", []) + [
            f"총괄 에이전트: {city} / {target_date.isoformat()} 요청 접수 및 작업 분배"
        ]
    }


def weather_agent_node(state: WeatherMateState) -> dict[str, Any]:
    """날씨 API를 호출합니다. 실패 시 오류를 상태에 저장합니다."""
    if state.get("weather_error"):
        return {"weather_data": None}
    try:
        data = get_weather(state["city"], state["target_date"])
        return {
            "weather_data": data,
            "agent_log": state.get("agent_log", []) + [
                "날씨 조회 에이전트: Open-Meteo 예보 수신 성공"
            ],
        }
    except Exception as exc:
        return {
            "weather_data": None,
            "weather_error": str(exc),
            "agent_log": state.get("agent_log", []) + [
                "날씨 조회 에이전트: API 조회 실패, 대체 안내 경로로 전환"
            ],
        }


def build_graph():
    """총괄 → 날씨 조회 → 날씨 분석 → 코디 → 검증 순서로 그래프를 구성합니다."""
    workflow = StateGraph(WeatherMateState)
    workflow.add_node("supervisor", supervisor_agent)
    workflow.add_node("weather", weather_agent_node)
    workflow.add_node("analysis", weather_analysis_agent)
    workflow.add_node("outfit", outfit_recommendation_agent)
    workflow.add_node("validation", validation_agent)

    workflow.add_edge(START, "supervisor")
    workflow.add_edge("supervisor", "weather")
    workflow.add_edge("weather", "analysis")
    workflow.add_edge("analysis", "outfit")
    workflow.add_edge("outfit", "validation")
    workflow.add_edge("validation", END)
    return workflow.compile()


weather_mate_graph = build_graph()


def run_workflow(city: str, target_date: date, style: str) -> dict[str, Any]:
    """앱에서 호출하는 단일 진입점."""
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
    return weather_mate_graph.invoke(initial_state)
