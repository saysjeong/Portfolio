import requests
import streamlit as st

st.title("중계 진단")
addr = st.text_input("지번 주소", "서울특별시 중구 태평로1가 31")

base = {"service": "address", "request": "getcoord", "address": addr}
cases = {
    "A 최소 (type=parcel)": {**base, "type": "parcel"},
    "B type=PARCEL": {**base, "type": "PARCEL"},
    "C 앱과 동일": {**base, "version": "2.0", "crs": "epsg:4326",
                  "refine": "true", "simple": "false",
                  "format": "json", "type": "PARCEL"},
    "D 도로명(성공했던 요청)": {"service": "address", "request": "getcoord",
                  "type": "road", "address": "서울특별시 중구 세종대로 110"},
}

if st.button("진단 실행"):
    for name, p in cases.items():
        r = requests.get(
            st.secrets["RELAY_URL"],
            params={**p, "path": "address"},
            headers={"x-relay-token": st.secrets["RELAY_TOKEN"]},
            timeout=15,
        )
        html = "<!DOCTYPE" in r.text[:50]
        st.write(name, "| 상태:", r.status_code, "| HTML 응답:", html)
        import re
        txt = re.sub(r"<script.*?</script>|<style.*?</style>|<[^>]+>", " ", r.text, flags=re.S)
        st.code(re.sub(r"\s+", " ", txt)[:300])
        
if st.button("중계 서버 지역 확인"):
    r = requests.get(st.secrets["RELAY_URL"], params={"path": "debug"},
                     headers={"x-relay-token": st.secrets["RELAY_TOKEN"]}, timeout=15)
    st.write(r.text)
