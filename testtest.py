
import streamlit as st
import requests
import time

st.title("VWorld 연결 안정성 테스트")

urls = {
    "Google": "https://www.google.com",
    "VWorld 홈페이지": "https://www.vworld.kr",
    "VWorld API": "https://api.vworld.kr"
}

if st.button("10회 연결 테스트 시작"):

    for name, url in urls.items():

        st.subheader(name)

        success = 0
        fail = 0
        results = []

        progress = st.progress(0)

        for i in range(10):

            start = time.time()

            try:
                response = requests.get(
                    url,
                    timeout=(10, 20),
                    headers={
                        "User-Agent": "Mozilla/5.0"
                    }
                )

                elapsed = time.time() - start

                success += 1

                results.append({
                    "회차": i + 1,
                    "결과": "성공",
                    "상태코드": response.status_code,
                    "응답시간": round(elapsed, 2)
                })

            except Exception as e:

                elapsed = time.time() - start

                fail += 1

                results.append({
                    "회차": i + 1,
                    "결과": "실패",
                    "상태코드": "-",
                    "응답시간": round(elapsed, 2),
                    "오류": str(e)[:200]
                })

            progress.progress((i + 1) / 10)

            time.sleep(2)

        st.write(f"성공: {success}회 / 실패: {fail}회")

        st.dataframe(results)

        st.write(
            f"성공률: {success * 10}%"
        )
