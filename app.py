"""WeatherMate AI - Streamlit 사용자 인터페이스."""
from __future__ import annotations

from datetime import date, timedelta

import streamlit as st

from graph import run_workflow
from weather import CITIES

st.set_page_config(
    page_title="WeatherMate AI",
    page_icon="🌤️",
    layout="wide",
)

st.title("🌤️ WeatherMate AI")
st.subheader("멀티 에이전트 기반 날씨 맞춤형 옷차림 추천")
st.caption(
    "총괄·날씨 조회·날씨 분석·코디·검증 에이전트가 순서대로 협업합니다."
)

with st.sidebar:
    st.header("추천 조건")
    city = st.selectbox("지역", list(CITIES.keys()), index=0)
    date_choice = st.radio(
        "날짜 선택",
        ["오늘", "내일", "모레", "직접 선택"],
        horizontal=False,
    )
    if date_choice == "오늘":
        target_date = date.today()
    elif date_choice == "내일":
        target_date = date.today() + timedelta(days=1)
    elif date_choice == "모레":
        target_date = date.today() + timedelta(days=2)
    else:
        target_date = st.date_input(
            "예보 날짜",
            value=date.today() + timedelta(days=3),
            min_value=date.today(),
            max_value=date.today() + timedelta(days=15),
        )
    style = st.selectbox(
        "선호 스타일",
        ["편안한 캐주얼", "단정한 오피스", "활동적인 아웃도어"],
        index=0,
    )
    run_button = st.button("옷차림 추천받기", type="primary", use_container_width=True)

st.info(
    "사용 방법: 왼쪽에서 지역·날짜·스타일을 선택한 뒤 "
    "‘옷차림 추천받기’를 눌러 주세요."
)

if run_button:
    with st.spinner("전문 에이전트들이 협업하고 있습니다..."):
        try:
            result = run_workflow(city, target_date, style)
            st.session_state["last_result"] = result
        except Exception as exc:
            st.error(f"워크플로우 실행 중 예기치 못한 오류가 발생했습니다: {exc}")
            st.stop()

result = st.session_state.get("last_result")

if result:
    st.divider()
    st.header(f"📍 {city} · {target_date.strftime('%Y년 %m월 %d일')}")
    weather = result.get("weather_data")

    if weather:
        metric_cols = st.columns(4)
        metric_cols[0].metric("날씨", weather["weather"])
        metric_cols[1].metric("최고 기온", f'{weather["temp_max"]:.1f}°C')
        metric_cols[2].metric("최저 기온", f'{weather["temp_min"]:.1f}°C')
        metric_cols[3].metric("강수확률", f'{weather["precipitation_probability"]}%')
        st.caption(
            f'최대 풍속: {weather["wind_speed"]:.1f} km/h · '
            f'데이터 출처: {weather["source"]}'
        )
    else:
        st.warning(
            "실시간 날씨 데이터를 가져오지 못했습니다. "
            "임의의 예보를 표시하지 않고 일반적인 안전 안내만 제공합니다."
        )
        if result.get("weather_error"):
            with st.expander("오류 내용 확인"):
                st.code(result["weather_error"])

    analysis = result.get("weather_analysis")
    if analysis:
        st.subheader("날씨 분석")
        st.write(
            f'체감 참고 구간: **{analysis["temperature_range"]}** · '
            f'기온 상태: **{analysis["temperature_level"]}**'
        )
        st.write("주의 요소: " + " / ".join(analysis["risks"]))

    outfit = result.get("outfit", {})
    st.subheader("👕 맞춤 옷차림 추천")
    col1, col2 = st.columns(2)
    with col1:
        st.markdown(f'**상의**  \n{outfit.get("top", "-")}')
        st.markdown(f'**하의**  \n{outfit.get("bottom", "-")}')
    with col2:
        st.markdown(f'**겉옷**  \n{outfit.get("outer", "-")}')
        st.markdown("**함께 챙길 것**")
        for item in outfit.get("items", []):
            st.write(f"- {item}")
    st.info(outfit.get("reason", ""))

    validation = result.get("validation", {})
    if validation.get("passed"):
        st.success("검증 완료: " + validation.get("message", ""))
    else:
        st.warning(validation.get("message", "추천 결과를 확인해 주세요."))

    with st.expander("🤖 에이전트 실행 로그 보기", expanded=True):
        for index, log in enumerate(result.get("agent_log", []), start=1):
            st.write(f"{index}. {log}")

    st.caption(
        "안내: 본 서비스는 예보 기반의 참고용 옷차림 추천입니다. "
        "실제 외출 전 최신 기상특보와 시간대별 예보를 확인하세요."
    )
else:
    st.markdown(
        """
        ### 이런 기능을 제공합니다
        - 여러 지역의 오늘부터 최대 15일 뒤까지 예보 조회
        - 기온·강수확률·풍속을 고려한 옷차림 추천
        - 선호 스타일에 따른 추천 조정
        - 에이전트별 실행 로그와 결과 검증
        - API 장애 시 임의의 날씨를 만들지 않는 안전한 대체 안내
        """
    )
