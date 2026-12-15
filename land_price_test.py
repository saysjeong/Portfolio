
import streamlit as st
import requests
import json
import time

from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

st.set_page_config(
    page_title="VWorld API 연결 테스트",
    page_icon="🌐"
)

st.title("VWorld API 연결 테스트")

st.info("VWorld 주소 좌표 변환 API 연결 상태를 확인합니다.")

# API Key 입력
api_key = st.text_input(
    "VWorld API Key",
    type="password"
)

# 요청 세션 및 재시도 설정
def create_session():

    session = requests.Session()

    retry_strategy = Retry(
        total=3,
        connect=3,
        read=2,
        backoff_factor=1,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"],
        raise_on_status=False
    )

    adapter = HTTPAdapter(
        max_retries=retry_strategy
    )

    session.mount("https://", adapter)
    session.mount("http://", adapter)

    return session


if st.button("VWorld 연결 테스트"):

    if not api_key:
        st.error("API Key를 입력하세요.")
        st.stop()

    url = "https://api.vworld.kr/req/address"

    params = {
        "service": "address",
        "request": "getcoord",
        "version": "2.0",
        "crs": "epsg:4326",
        "address": "서울특별시 성동구 마장동 336-7",
        "refine": "true",
        "simple": "false",
        "format": "json",
        "type": "PARCEL",
        "key": api_key
    }

    st.write("① VWorld 서버 접속 테스트 중...")

    session = create_session()

    try:

        with st.spinner("VWorld 서버 응답을 기다리는 중입니다..."):

            response = session.get(
                url,
                params=params,
                timeout=(10, 40),
                headers={
                    "User-Agent": "Mozilla/5.0"
                }
            )

        st.write("② HTTP 상태 코드")

        st.code(response.status_code)

        st.write("③ 요청 URL")

        # API Key 노출 방지
        safe_url = response.url.replace(
            api_key,
            "API_KEY_HIDDEN"
        )

        st.code(safe_url)

        st.write("④ VWorld 응답 내용")

        try:
            data = response.json()

            st.json(data)

            # API 결과 확인
            response_status = (
                data.get("response", {})
                .get("status", "")
            )

            if response_status == "OK":

                st.success("VWorld API 연결 및 주소 변환 성공!")

                point = (
                    data.get("response", {})
                    .get("result", {})
                    .get("point", {})
                )

                if point:
                    st.write("⑤ 변환된 좌표")

                    st.write("경도(X):", point.get("x"))
                    st.write("위도(Y):", point.get("y"))

            else:
                st.warning("서버 응답은 받았지만 API 처리 결과를 확인해야 합니다.")

                st.write("응답 상태:", response_status)

        except ValueError:

            st.error("JSON 형식의 응답이 아닙니다.")
            st.code(response.text[:5000])

    except requests.exceptions.Timeout as e:

        st.error("VWorld 서버 응답 시간 초과")
        st.code(str(e))

    except requests.exceptions.ConnectionError as e:

        st.error("VWorld 서버 연결 오류")
        st.code(str(e))

        st.warning(
            "서버 연결이 중간에 종료되었을 수 있습니다. "
            "네트워크 또는 VWorld 서버 상태를 확인하세요."
        )

    except requests.exceptions.RequestException as e:

        st.error("HTTP 요청 오류")
        st.code(str(e))

    except Exception as e:

        st.error("예상하지 못한 오류")
        st.code(str(e))

    finally:

        session.close()
