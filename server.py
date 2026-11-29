import asyncio
import websockets
import time
import threading
import os
from flask import Flask, render_template_string, Response

app = Flask(__name__)
latest_frame = None

HTML = """
<!DOCTYPE html>
<html>
<head><title>Live Cam</title></head>
<body style="background:black; text-align:center; color:red;">
    <h1>Live Camera Feed</h1>
    <img src="/video_feed" style="max-width: 100%; height: auto; margin-top: 20px;">
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML)

@app.route('/video_feed')
def video_feed():
    def generate():
        global latest_frame
        while True:
            if latest_frame:
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n\r\n' + latest_frame + b'\r\n')
            time.sleep(0.05)
    return Response(generate(), mimetype='multipart/x-mixed-replace; boundary=frame')

async def handle_ws(websocket):
    global latest_frame
    async for message in websocket:
        latest_frame = message

async def main_ws():
    # Render по умолчанию дает порт 10000 для WebSocket
    port = 10000
    async with websockets.serve(handle_ws, "0.0.0.0", port):
        print(f"WebSocket server running on port {port}")
        await asyncio.Future()

# Запускаем WebSocket в фоновом потоке
def run_ws():
    asyncio.run(main_ws())

if __name__ == "__main__":
    # Запускаем WebSocket
    threading.Thread(target=run_ws, daemon=True).start()
    
    # Запускаем Flask на порту, который даст Render (или 8080)
    port = int(os.environ.get("PORT", 8080))
    app.run(host='0.0.0.0', port=port)
