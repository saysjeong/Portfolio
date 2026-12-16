import requests
import streamlit as st

st.title("VWorld 중계 테스트")

if st.button("테스트 실행"):
    params = {
        "service": "address",
        "request": "getcoord",
        "type": "road",
        "address": "서울특별시 중구 세종대로 110",
    }
    try:
        r = requests.get(
            st.secrets["RELAY_URL"],
            params=params,
            headers={"x-relay-token": st.secrets["RELAY_TOKEN"]},
            timeout=15,
        )
        st.write("상태 코드:", r.status_code)
        st.code(r.text[:500])
    except requests.RequestException as e:
        st.error(f"연결 실패: {type(e).__name__}")
