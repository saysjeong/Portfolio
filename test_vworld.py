import requests
import streamlit as st

st.title("VWorld 연결 테스트")

if st.button("테스트 실행"):
    params = {
        "service": "address",
        "request": "getcoord",
        "type": "road",
        "address": "서울특별시 중구 세종대로 110",
        "key": st.secrets["VWORLD_KEY"],
        "domain": st.secrets["VWORLD_DOMAIN"],
    }
    try:
        r = requests.get("https://api.vworld.kr/req/address",
                         params=params, timeout=10)
        st.write("상태 코드:", r.status_code)
        st.code(r.text[:500].replace(params["key"], "***"))
    except requests.RequestException as e:
        st.error(f"연결 실패: {type(e).__name__}")
