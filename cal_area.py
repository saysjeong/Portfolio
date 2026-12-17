"""건축 도면 면적 계산기 (10cm 격자) - Tkinter 버전"""

import math
import tkinter as tk
from tkinter import font, messagebox, ttk

PADDING = 30          # 격자와 캔버스 테두리 사이 여백(px)
MAX_WIDTH = 960       # 도면 최대 표시 폭(px)
MAX_HEIGHT = 640      # 도면 최대 표시 높이(px)
MAX_SIZE_M = 100      # 입력 가능한 최대 크기(m)

SHIFT_MASK = 0x0001
CTRL_MASK = 0x0004


class AreaCalculator:
    def __init__(self, root):
        self.root = root
        root.title("건축 도면 면적 계산기 (10cm 격자)")

        self.total_w = 12.0
        self.total_h = 8.0
        self.ppm = 80.0          # pixels per meter
        self.points = []         # [(x_m, y_m), ...]
        self.mouse_pos = None

        family = font.nametofont("TkDefaultFont").actual("family")
        self.label_font = (family, 9, "bold")

        self._build_ui(family)
        self.apply_canvas_size()

    # ---------- 화면 구성 ----------
    def _build_ui(self, family):
        ttk.Label(self.root, text="건축 도면 면적 계산기 (10cm 격자)",
                  font=(family, 16, "bold")).pack(pady=(16, 10))

        row1 = ttk.Frame(self.root)
        row1.pack(fill="x", padx=20)

        self.width_var = tk.StringVar(value="12")
        self.height_var = tk.StringVar(value="8")
        self.snap_var = tk.BooleanVar(value=True)

        for text, var in (("가로(m):", self.width_var), ("세로(m):", self.height_var)):
            ttk.Label(row1, text=text).pack(side="left")
            ttk.Spinbox(row1, textvariable=var, from_=1, to=MAX_SIZE_M,
                        increment=0.5, width=6).pack(side="left", padx=(4, 10))

        ttk.Button(row1, text="도면 크기 적용",
                   command=self.apply_canvas_size).pack(side="left")
        ttk.Button(row1, text="마지막 점 취소 (ESC)",
                   command=self.undo_point).pack(side="left", padx=(12, 0))
        ttk.Button(row1, text="초기화",
                   command=self.reset_points).pack(side="left", padx=(6, 0))
        ttk.Checkbutton(row1, text="10cm 격자 스냅",
                        variable=self.snap_var).pack(side="left", padx=(12, 0))

        row2 = ttk.Frame(self.root)
        row2.pack(fill="x", padx=20, pady=(8, 10))

        ttk.Label(row2, text="※ Shift/Ctrl: 수평·수직 고정 | ESC: 실행 취소",
                  foreground="#6b7280").pack(side="left")

        self.area_var = tk.StringVar()
        ttk.Label(row2, textvariable=self.area_var, foreground="#2563eb",
                  font=(family, 13, "bold")).pack(side="right", padx=(20, 0))

        self.canvas = tk.Canvas(self.root, bg="white", cursor="crosshair",
                                highlightthickness=0, bd=0)
        self.canvas.pack(padx=20, pady=(0, 20))

        self.canvas.bind("<Button-1>", self.on_click)
        self.canvas.bind("<Motion>", self.on_move)
        self.canvas.bind("<Leave>", self.on_leave)
        self.root.bind("<Escape>", lambda e: self.undo_point())

    # ---------- 도면 크기 ----------
    def apply_canvas_size(self):
        try:
            w = float(self.width_var.get())
            h = float(self.height_var.get())
        except ValueError:
            w = h = 0

        if not (0 < w <= MAX_SIZE_M and 0 < h <= MAX_SIZE_M):
            messagebox.showwarning(
                "입력 오류",
                f"올바른 가로, 세로 크기(0 초과 {MAX_SIZE_M}m 이하)를 입력하세요.")
            return

        self.total_w, self.total_h = w, h

        # 화면이 작으면 창이 잘리지 않도록 도면 표시 크기를 줄임
        max_w = min(MAX_WIDTH, self.root.winfo_screenwidth() - 120)
        max_h = min(MAX_HEIGHT, self.root.winfo_screenheight() - 300)
        self.ppm = min(max_w / w, max_h / h)

        self.canvas.config(width=round(w * self.ppm) + PADDING * 2,
                           height=round(h * self.ppm) + PADDING * 2)
        self.reset_points()

    # ---------- 좌표 변환 ----------
    def to_px(self, meter):
        return PADDING + meter * self.ppm

    def get_meter_pos(self, event):
        mx = (event.x - PADDING) / self.ppm
        my = (event.y - PADDING) / self.ppm

        if self.snap_var.get():
            mx = math.floor(mx * 10 + 0.5) / 10
            my = math.floor(my * 10 + 0.5) / 10

        # 도면 경계 안으로 제한
        mx = max(0.0, min(self.total_w, mx))
        my = max(0.0, min(self.total_h, my))

        # Shift/Ctrl: 직전 점 기준 수평·수직 고정
        if event.state & (SHIFT_MASK | CTRL_MASK) and self.points:
            last_x, last_y = self.points[-1]
            if abs(mx - last_x) >= abs(my - last_y):
                my = last_y
            else:
                mx = last_x

        return mx, my

    # ---------- 이벤트 ----------
    def on_click(self, event):
        self.canvas.focus_set()
        self.points.append(self.get_meter_pos(event))
        self.draw()

    def on_move(self, event):
        self.mouse_pos = self.get_meter_pos(event)
        self.draw()

    def on_leave(self, _event):
        self.mouse_pos = None
        self.draw()

    def undo_point(self):
        if self.points:
            self.points.pop()
        self.draw()

    def reset_points(self):
        self.points = []
        self.draw()

    # ---------- 그리기 ----------
    def draw(self):
        c = self.canvas
        c.delete("all")
        coords = [(self.to_px(x), self.to_px(y)) for x, y in self.points]

        # 면적 채우기 (격자가 비쳐 보이도록 격자보다 먼저 그림)
        if len(coords) >= 3:
            c.create_polygon(coords, fill="#dbe6fc", outline="")

        self._draw_grid()

        if coords:
            if len(coords) >= 2:
                closed = coords + coords[:1] if len(coords) >= 3 else coords
                c.create_line(closed, fill="#2563eb", width=2)

            for p1, p2 in zip(self.points, self.points[1:]):
                self._draw_length_label(p1, p2, "#1e40af")
            if len(self.points) >= 3:
                self._draw_length_label(self.points[-1], self.points[0], "#1e40af")

            for i, (x, y) in enumerate(coords):
                color = "#dc2626" if i == 0 else "#2563eb"
                c.create_oval(x - 5, y - 5, x + 5, y + 5, fill=color, outline="")

        if self.mouse_pos:
            x, y = self.to_px(self.mouse_pos[0]), self.to_px(self.mouse_pos[1])
            c.create_oval(x - 4, y - 4, x + 4, y + 4, fill="#e86767", outline="")

            if self.points:
                c.create_line(*coords[-1], x, y, fill="#dc2626", dash=(5, 5))
                self._draw_length_label(self.points[-1], self.mouse_pos, "#dc2626")

        self.area_var.set(
            f"꼭짓점: {len(self.points)}개 | 면적: {self.calculate_area():.2f} m²")

    def _draw_grid(self):
        c = self.canvas
        right = self.to_px(self.total_w)
        bottom = self.to_px(self.total_h)

        def style(i):
            return "#cbd5e1" if i % 10 == 0 else "#f1f5f9"

        for i in range(round(self.total_w * 10) + 1):
            x = self.to_px(i / 10)
            c.create_line(x, PADDING, x, bottom, fill=style(i))

        for j in range(round(self.total_h * 10) + 1):
            y = self.to_px(j / 10)
            c.create_line(PADDING, y, right, y, fill=style(j))

    def _draw_length_label(self, p1, p2, color):
        dist = math.dist(p1, p2)
        if dist < 0.01:
            return

        mid_x = self.to_px((p1[0] + p2[0]) / 2)
        mid_y = self.to_px((p1[1] + p2[1]) / 2)

        text_id = self.canvas.create_text(
            mid_x, mid_y, text=f"{dist:.2f}m", fill=color, font=self.label_font)
        x1, y1, x2, y2 = self.canvas.bbox(text_id)
        bg_id = self.canvas.create_rectangle(
            x1 - 3, y1 - 1, x2 + 3, y2 + 1, fill="white", outline="")
        self.canvas.tag_lower(bg_id, text_id)

    # ---------- 면적 계산 (신발끈 공식) ----------
    def calculate_area(self):
        if len(self.points) < 3:
            return 0.0
        area = 0.0
        for (x1, y1), (x2, y2) in zip(self.points, self.points[1:] + self.points[:1]):
            area += x1 * y2 - x2 * y1
        return abs(area) / 2


if __name__ == "__main__":
    root = tk.Tk()
    AreaCalculator(root)
    root.mainloop()
