# WeatherMate AI

멀티 에이전트 기반 날씨 맞춤형 옷차림 추천 시스템입니다.
기존 Streamlit 날씨 챗봇을 확장해 LangGraph로 전문 에이전트의 작업 흐름을 구성했습니다.

## 주요 기능
- 서울, 부산, 제주, 대구, 인천, 도쿄, 오사카 예보 조회
- 오늘부터 최대 15일 뒤까지 날짜 선택
- 편안한 캐주얼 / 단정한 오피스 / 활동적인 아웃도어 스타일 선택
- 기온, 강수확률, 풍속에 따른 옷차림 제안
- 총괄, 날씨 조회, 날씨 분석, 코디, 검증 에이전트의 실행 로그
- API 호출 실패 시 임의 예보를 생성하지 않고 대체 안내 제공

## 기술 구성
- Python
- Streamlit
- LangGraph
- Open-Meteo Forecast API

## 실행 방법 (Windows)
1. Python 3.10 이상을 설치합니다.
2. 프로젝트 폴더에서 터미널을 엽니다.
3. 가상환경을 생성하고 활성화합니다.

```bash
python -m venv .venv
.venv\Scripts\Activate.ps1
```

4. 라이브러리를 설치합니다.

```bash
pip install -r requirements.txt
```

5. 앱을 실행합니다.

```bash
python -m streamlit run app.py
```

## 파일 구성
- `app.py`: Streamlit 화면
- `weather.py`: Open-Meteo API 호출 및 날씨 데이터 처리
- `agents.py`: 날씨 분석, 코디 추천, 결과 검증 전문 에이전트
- `graph.py`: LangGraph 상태와 에이전트 실행 순서 구성

## 에이전트 실행 흐름
사용자 입력 → 총괄 에이전트 → 날씨 조회 에이전트 → 날씨 분석 에이전트
→ 코디 추천 에이전트 → 검증 에이전트 → 최종 화면

## 오류 처리
- API 요청은 제한 시간 12초를 적용합니다.
- 일시적인 요청 실패는 최대 2회 시도합니다.
- 재시도 후에도 실패하면 오류 상태를 전달하고 임의의 날씨 수치를 표시하지 않습니다.
- 날씨 데이터가 없는 경우 일반적인 안전 안내만 제공합니다.

## 설계상 유의사항
현재 버전은 LangGraph 기반의 역할 분담형 규칙 기반 에이전트 워크플로우입니다.
외부 LLM API를 호출하는 구조는 아니며, 각 에이전트의 판단 규칙과 실행 흐름을 투명하게 확인할 수 있습니다.
향후 사용자 피드백 학습, 시간대별 예보, LLM 기반 자연어 설명 기능을 확장할 수 있습니다.

## 데이터 출처
Open-Meteo Forecast API: https://open-meteo.com/
