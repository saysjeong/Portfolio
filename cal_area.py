"""건축 도면 면적 계산기 (10cm 격자) - Streamlit 버전

실행: streamlit run cal_area.py
"""

import streamlit as st

# 화면과 마우스·키보드 동작(HTML/JavaScript)
APP_HTML = r"""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8" />
  <title>건축 도면 면적 계산기 (10cm 격자)</title>
  <style>
    [data-testid="stMainBlockContainer"] { padding-top: 0.5rem; padding-bottom: 0.5rem; }
    body {
      font-family: 'Pretendard', -apple-system, BlinkMacSystemFont, sans-serif;
      margin: 0;
      padding: 8px 20px;
  <!--    background-color: #f9fafb;                                                <!--                                                -->
      color: #111827;
      display: flex;
      flex-direction: column;
      align-items: center;
    #  min-height: 100vh;
      box-sizing: border-box;
    }
    .container {
      display: flex;
      flex-direction: column;
      align-items: center;
      width: 100%;
      max-width: 960px;
    }
    h2 {
      margin: 0 0 16px 0;
      width: 100%;
      text-align: center;
    }
    .toolbar {
      display: flex;
      gap: 12px;
      align-items: center;
      margin-bottom: 14px;
      flex-wrap: wrap;
      background: #ffffff;                                                <!--                                                -->
      padding: 12px 16px;
      border: 1px solid #d1d5db;
      border-radius: 8px;
      width: 100%;
      box-sizing: border-box;
    }
    .size-group {
      display: flex;
      align-items: center;
      gap: 6px;
      font-size: 14px;
    }
    input[type="number"] {
      width: 65px;
      padding: 6px 8px;
      border: 1px solid #d1d5db;
      border-radius: 6px;
      font-size: 14px;
    }
    button {
      padding: 7px 14px;
      border: 1px solid #d1d5db;
      border-radius: 6px;
      background: #ffffff;                                                <!--                                                -->
      cursor: pointer;
      font-size: 14px;
      font-weight: 500;
    }
    button:hover {
      background: #f3f4f6;                                                <!--                                                -->
    }
    button.primary {
      background: #2563eb;                                                <!--                                                -->
      color: #ffffff;
      border-color: #2563eb;
    }
    button.primary:hover {
      background: #1d4ed8;                                                <!--                                                -->
    }
    .hint {
      font-size: 13px;
      color: #6b7280;
    }
    .info-box {
      margin-left: auto;
      font-size: 16px;
      font-weight: 600;
    }
    .highlight {
      color: #2563eb;
      font-size: 20px;
    }
    canvas {
      border: 1px solid #9ca3af;
      background: #ffffff;                                                <!--                                                -->   
      cursor: crosshair;
      display: block;
    }
  </style>
</head>
<body>

  <div class="container">
    <h2>건축 도면 면적 계산기 (10cm 격자)</h2>
<!--    st.title("🏠 개별공시지가 조회 시스템(ver 0.9)")   -->

    <div class="toolbar">
      <div class="size-group">
        <label>가로(m):</label>
        <input type="number" id="widthM" value="12" min="1" max="100" step="0.5" />
        <label>세로(m):</label>
        <input type="number" id="heightM" value="8" min="1" max="100" step="0.5" />
        <button class="primary" onclick="applyCanvasSize()">도면 크기 적용</button>
      </div>

      <button onclick="undoPoint()">마지막 점 취소 (ESC)</button>
      <button onclick="resetPoints()">초기화</button>

      <label style="font-size: 14px; cursor: pointer;">
        <input type="checkbox" id="snapToggle" checked /> 10cm 격자 스냅
      </label>

      <span class="hint">※ <b>Shift</b>/<b>Ctrl</b>: 수평·수직 고정 | <b>ESC</b>: 실행 취소</span>

      <div class="info-box">
        꼭짓점: <span id="pointCount">0</span>개 |
        면적: <span id="areaM" class="highlight">0.00</span> m²
      </div>
    </div>

    <canvas id="gridCanvas"></canvas>
  </div>

  <script>
    const canvas = document.getElementById('gridCanvas');
    const ctx = canvas.getContext('2d');
    const snapToggle = document.getElementById('snapToggle');

    const PADDING = 30; // 격자와 캔버스 테두리 사이 여백(px)


    let totalWidthM = 10;
    let totalHeightM = 8;
    let pixelsPerMeter = 80;

    let points = [];
    let mousePos = null;

    function applyCanvasSize() {
      const w = parseFloat(document.getElementById('widthM').value);
      const h = parseFloat(document.getElementById('heightM').value);
      if (isNaN(w) || isNaN(h) || w <= 0 || h <= 0) {
        alert('올바른 가로, 세로 크기(m)를 입력하세요.');
        return;
      }
      totalWidthM = w;
      totalHeightM = h;

      const maxCanvasWidth = 960;
      const maxCanvasHeight = 640;
      pixelsPerMeter = Math.min(maxCanvasWidth / totalWidthM, maxCanvasHeight / totalHeightM);

      canvas.width = Math.round(totalWidthM * pixelsPerMeter) + PADDING * 2;
      canvas.height = Math.round(totalHeightM * pixelsPerMeter) + PADDING * 2;

      resetPoints();
    }

    function toPx(meterVal) {
      return PADDING + meterVal * pixelsPerMeter;
    }

    function getMeterPos(e) {
  const rect = canvas.getBoundingClientRect();

  // 캔버스 테두리와 격자 여백을 빼서 도면상의 좌표로 변환
  const pxX = e.clientX - rect.left - canvas.clientLeft - PADDING;
  const pxY = e.clientY - rect.top - canvas.clientTop - PADDING;

  let mx = pxX / pixelsPerMeter;
  let my = pxY / pixelsPerMeter;

  if (snapToggle.checked) {
    mx = Math.round(mx * 10) / 10;
    my = Math.round(my * 10) / 10;
  }

  // 도면 경계 안으로 제한
  mx = Math.max(0, Math.min(totalWidthM, mx));
  my = Math.max(0, Math.min(totalHeightM, my));

  if ((e.shiftKey || e.ctrlKey) && points.length > 0) {
    const last = points[points.length - 1];
    const dx = Math.abs(mx - last.x);
    const dy = Math.abs(my - last.y);

    if (dx >= dy) {
      my = last.y;
    } else {
      mx = last.x;
    }
  }

  return { x: mx, y: my };
}

    function draw() {
      ctx.clearRect(0, 0, canvas.width, canvas.height);

      const totalCols = Math.round(totalWidthM * 10);
      const totalRows = Math.round(totalHeightM * 10);

      for (let i = 0; i <= totalCols; i++) {
  const x = toPx(i / 10);
  ctx.beginPath();
  ctx.moveTo(x, PADDING);
  ctx.lineTo(x, PADDING + totalHeightM * pixelsPerMeter);
  ctx.strokeStyle = (i % 10 === 0) ? '#cbd5e1' : '#f1f5f9';
  ctx.lineWidth = (i % 10 === 0) ? 1.2 : 1;
  ctx.stroke();
}

for (let j = 0; j <= totalRows; j++) {
  const y = toPx(j / 10);
  ctx.beginPath();
  ctx.moveTo(PADDING, y);
  ctx.lineTo(PADDING + totalWidthM * pixelsPerMeter, y);
  ctx.strokeStyle = (j % 10 === 0) ? '#cbd5e1' : '#f1f5f9';
  ctx.lineWidth = (j % 10 === 0) ? 1.2 : 1;
  ctx.stroke();
}

      if (points.length > 0) {
        ctx.beginPath();
        ctx.moveTo(toPx(points[0].x), toPx(points[0].y));
        for (let i = 1; i < points.length; i++) {
          ctx.lineTo(toPx(points[i].x), toPx(points[i].y));
        }
        if (points.length >= 3) {
          ctx.closePath();
          ctx.fillStyle = 'rgba(37, 99, 235, 0.18)';
          ctx.fill();
        }
        ctx.strokeStyle = '#2563eb';
        ctx.lineWidth = 2;
        ctx.stroke();

        for (let i = 1; i < points.length; i++) {
          drawLengthLabel(points[i - 1], points[i], '#1e40af');
        }
        if (points.length >= 3) {
          drawLengthLabel(points[points.length - 1], points[0], '#1e40af');
        }

        points.forEach((p, idx) => {
          ctx.beginPath();
          ctx.arc(toPx(p.x), toPx(p.y), 5, 0, Math.PI * 2);
          ctx.fillStyle = idx === 0 ? '#dc2626' : '#2563eb';
          ctx.fill();
        });
      }

      if (mousePos) {
        ctx.beginPath();
        ctx.arc(toPx(mousePos.x), toPx(mousePos.y), 4, 0, Math.PI * 2);
        ctx.fillStyle = 'rgba(220, 38, 38, 0.6)';
        ctx.fill();

        if (points.length > 0) {
          const lastPoint = points[points.length - 1];
          ctx.beginPath();
          ctx.setLineDash([5, 5]);
          ctx.moveTo(toPx(lastPoint.x), toPx(lastPoint.y));
          ctx.lineTo(toPx(mousePos.x), toPx(mousePos.y));
          ctx.strokeStyle = '#dc2626';
          ctx.lineWidth = 1.5;
          ctx.stroke();
          ctx.setLineDash([]);

          drawLengthLabel(lastPoint, mousePos, '#dc2626');
        }
      }

      updateInfo();
    }

    function drawLengthLabel(p1, p2, color) {
      const dx = p2.x - p1.x;
      const dy = p2.y - p1.y;
      const distM = Math.hypot(dx, dy);
      if (distM < 0.01) return;

      const midX = toPx((p1.x + p2.x) / 2);
      const midY = toPx((p1.y + p2.y) / 2);
      const text = `${distM.toFixed(2)}m`;

      ctx.font = 'bold 12px Pretendard, sans-serif';
      const textWidth = ctx.measureText(text).width;

      ctx.fillStyle = 'rgba(255, 255, 255, 0.85)';
      ctx.fillRect(midX - textWidth / 2 - 4, midY - 10, textWidth + 8, 18);

      ctx.fillStyle = color;
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(text, midX, midY);
    }

    function calculateAreaM2() {
      if (points.length < 3) return 0;
      let area = 0;
      for (let i = 0; i < points.length; i++) {
        const j = (i + 1) % points.length;
        area += points[i].x * points[j].y;
        area -= points[j].x * points[i].y;
      }
      return Math.abs(area) / 2;
    }

    function updateInfo() {
      document.getElementById('pointCount').textContent = points.length;
      document.getElementById('areaM').textContent = calculateAreaM2().toFixed(2);
    }

    canvas.addEventListener('click', (e) => {
      const mPos = getMeterPos(e);
      points.push(mPos);
      draw();
    });

    canvas.addEventListener('mousemove', (e) => {
      mousePos = getMeterPos(e);
      draw();
    });

    canvas.addEventListener('mouseleave', () => {
      mousePos = null;
      draw();
    });

    window.addEventListener('keydown', (e) => {
      if (e.key === 'Escape') {
        undoPoint();
      }
    });

    function undoPoint() {
      points.pop();
      draw();
    }

    function resetPoints() {
      points = [];
      draw();
    }

    applyCanvasSize();
  </script>
</body>
</html>
"""

st.set_page_config(page_title="건축 도면 면적 계산기", layout="wide")
st.html("""
<style>
  header[data-testid="stHeader"] { display: none; }
  [data-testid="stMainBlockContainer"] { padding-top: 1rem; padding-bottom: 0.1rem; }
</style>
""")
st.iframe(APP_HTML, height="content")
