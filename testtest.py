
import requests
import streamlit as st

st.subheader("VWorld 네트워크 진단")

test_urls = [
    "https://www.google.com",
    "https://www.vworld.kr",
    "https://api.vworld.kr"
]

for url in test_urls:
    try:
        r = requests.get(
            url,
            timeout=15
        )

        st.success(
            f"{url} : 접속 성공 ({r.status_code})"
        )

    except Exception as e:
        st.error(f"{url} : 접속 실패")
        st.code(str(e))
