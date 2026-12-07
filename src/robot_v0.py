import base64
import os
import threading
import time

import cv2
import numpy as np
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.responses import HTMLResponse, StreamingResponse
from pydantic import BaseModel

load_dotenv()

# ================= 可选：接入你自己的大模型 API =================
# 在根目录创建 .env 填入以下变量；留空则自动运行离线演示模式
LLM_API_KEY = os.getenv("LLM_API_KEY", "").strip()
LLM_BASE_URL = os.getenv("LLM_BASE_URL", "https://api.deepseek.com/v1").strip()
LLM_MODEL = os.getenv("LLM_MODEL", "deepseek-chat").strip()
# ===============================================================

app = FastAPI(title="My AI Robot V0 (Zero-Cost Simulator)")


class MockGimbal:
    """硬件抽象层：迁移到树莓派 5 时，只需替换为飞特总线舵机串口驱动"""

    def __init__(self):
        self.yaw = 0.0    # 水平摇头角度 (-90 ~ +90)
        self.pitch = 0.0  # 垂直抬头角度 (-45 ~ +45)
        self.auto_track = True
        self.lock = threading.Lock()

    def move_delta(self, dyaw: float, dpitch: float):
        with self.lock:
            self.yaw = max(-90.0, min(90.0, self.yaw + dyaw))
            self.pitch = max(-45.0, min(45.0, self.pitch + dpitch))

    def center(self):
        with self.lock:
            self.yaw = 0.0
            self.pitch = 0.0

    def state(self):
        with self.lock:
            return {
                "yaw": round(self.yaw, 1),
                "pitch": round(self.pitch, 1),
                "auto_track": self.auto_track,
            }


gimbal = MockGimbal()
latest_jpeg = None
frame_lock = threading.Lock()
chat_history = [
    {
        "role": "system",
        "content": "你是一个运行在用户自研桌面小机器人里的个人AI助手，回答简短、自然、有温度。",
    }
]


def camera_worker():
    global latest_jpeg
    cap = cv2.VideoCapture(0)
    face_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    )
    t0 = time.time()

    while True:
        ret, frame = cap.read() if cap.isOpened() else (False, None)
        if not ret:
            # 无摄像头时生成模拟动态目标，确保零硬件也能跑通全链路
            frame = np.zeros((480, 640, 3), dtype=np.uint8)
            cx = int(320 + 140 * np.sin(time.time() - t0))
            cv2.circle(frame, (cx, 240), 45, (80, 200, 120), -1)
            cv2.putText(
                frame,
                "NO WEBCAM - DEMO MODE",
                (160, 50),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (200, 200, 200),
                2,
            )
        else:
            frame = cv2.flip(frame, 1)
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = face_cascade.detectMultiScale(gray, 1.2, 5, minSize=(60, 60))
            h, w = frame.shape[:2]

            if len(faces) > 0:
                x, y, fw, fh = max(faces, key=lambda b: b[2] * b[3])
                cv2.rectangle(frame, (x, y), (x + fw, y + fh), (0, 255, 140), 2)
                err_x = (x + fw / 2 - w / 2) / (w / 2)
                err_y = (y + fh / 2 - h / 2) / (h / 2)

                if gimbal.auto_track:
                    # 简易比例追踪（死区 0.08 防止舵机微抖）
                    dyaw = -err_x * 4.0 if abs(err_x) > 0.08 else 0.0
                    dpitch = -err_y * 3.0 if abs(err_y) > 0.08 else 0.0
                    gimbal.move_delta(dyaw, dpitch)

        st = gimbal.state()
        hud = (
            f"Yaw: {st['yaw']:+.1f} deg | Pitch: {st['pitch']:+.1f} deg | "
            f"Mode: {'AUTO' if st['auto_track'] else 'MANUAL'}"
        )
        cv2.putText(
            frame, hud, (12, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (0, 255, 255), 2
        )

        ok, buf = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 75])
        if ok:
            with frame_lock:
                latest_jpeg = buf.tobytes()
        time.sleep(0.03)


threading.Thread(target=camera_worker, daemon=True).start()


def mjpeg_generator():
    while True:
        with frame_lock:
            jpg = latest_jpeg
        if jpg:
            yield b"--frame\r\nContent-Type: image/jpeg\r\n\r\n" + jpg + b"\r\n"
        time.sleep(0.04)


@app.get("/video_feed")
def video_feed():
    return StreamingResponse(
        mjpeg_generator(), media_type="multipart/x-mixed-replace; boundary=frame"
    )


@app.post("/api/control/{cmd}")
def control(cmd: str):
    if cmd == "left":
        gimbal.auto_track = False
        gimbal.move_delta(-10, 0)
    elif cmd == "right":
        gimbal.auto_track = False
        gimbal.move_delta(10, 0)
    elif cmd == "up":
        gimbal.auto_track = False
        gimbal.move_delta(0, 8)
    elif cmd == "down":
        gimbal.auto_track = False
        gimbal.move_delta(0, -8)
    elif cmd == "center":
        gimbal.center()
    elif cmd == "toggle_auto":
        gimbal.auto_track = not gimbal.auto_track
    return gimbal.state()


class ChatReq(BaseModel):
    message: str
    with_vision: bool = False


@app.post("/api/chat")
def chat(req: ChatReq):
    st = gimbal.state()
    if not LLM_API_KEY:
        reply = (
            f"【离线模拟模式】我收到了你的消息：「{req.message}」。"
            f"当前虚拟云台角度 Yaw={st['yaw']}°, Pitch={st['pitch']}°。"
            f"在 .env 中填入你自己的大模型 API_KEY 后，这里就会直接由你的专属 AI 回答！"
        )
        return {"reply": reply}

    from openai import OpenAI

    client = OpenAI(api_key=LLM_API_KEY, base_url=LLM_BASE_URL)
    with frame_lock:
        snapshot = latest_jpeg

    if req.with_vision and snapshot:
        b64 = base64.b64encode(snapshot).decode("utf-8")
        user_content = [
            {"type": "text", "text": req.message},
            {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64}"}},
        ]
    else:
        user_content = req.message

    chat_history.append({"role": "user", "content": user_content})
    resp = client.chat.completions.create(model=LLM_MODEL, messages=chat_history[-10:])
    reply = resp.choices[0].message.content
    chat_history.append({"role": "assistant", "content": reply})
    return {"reply": reply}


@app.get("/", response_class=HTMLResponse)
def index():
    return """<!doctype html>
<html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>My AI Robot V0</title>
<style>
body{font-family:system-ui,sans-serif;background:#111;color:#eee;margin:0;padding:12px;max-width:640px;margin:auto}
img{width:100%;border-radius:12px;border:1px solid #333}
.pad{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin:12px 0}
button{padding:12px;border:none;border-radius:10px;background:#2a2a35;color:#fff;font-size:15px;cursor:pointer}
button:active{background:#4f46e5}
#log{background:#1b1b22;border-radius:10px;padding:10px;height:180px;overflow-y:auto;font-size:14px;margin-bottom:8px}
.row{display:flex;gap:8px}
input{flex:1;padding:10px;border-radius:8px;border:1px solid #333;background:#1b1b22;color:#fff}
</style></head><body>
<h3>My AI Robot V0 — 远程监控与控制台</h3>
<img src="/video_feed" />
<div class="pad">
  <button onclick="ctrl('toggle_auto')">切换自动追踪</button>
  <button onclick="ctrl('up')">▲ 抬头</button>
  <button onclick="ctrl('center')">◎ 回中</button>
  <button onclick="ctrl('left')">◀ 左转</button>
  <button onclick="ctrl('down')">▼ 低头</button>
  <button onclick="ctrl('right')">▶ 右转</button>
</div>
<div id="log"></div>
<div class="row">
  <input id="msg" placeholder="对你的 AI 助手说点什么..." />
  <button onclick="send(false)">发送</button>
  <button onclick="send(true)">看画面问</button>
</div>
<script>
async function ctrl(c){ await fetch('/api/control/'+c,{method:'POST'}); }
async function send(vision){
  const el=document.getElementById('msg'); const m=el.value.trim(); if(!m)return;
  const log=document.getElementById('log');
  log.innerHTML += `<div><b>你：</b>${m}</div>`; el.value='';
  const r=await fetch('/api/chat',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({message:m,with_vision:vision})});
  const d=await r.json();
  log.innerHTML += `<div style="color:#7dd3fc"><b>AI：</b>${d.reply}</div>`;
  log.scrollTop=log.scrollHeight;
}
</script></body></html>"""


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
