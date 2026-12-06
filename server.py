import asyncio
import websockets
import time
import threading
import os
import base64
from flask import Flask, render_template_string, request

app = Flask(__name__)
latest_frame = None

HTML = """
<!DOCTYPE html>
<html>
<head><title>Live Cam</title></head>
<body style="background:black; text-align:center; color:red;">
    <h1>Live Camera Feed</h1>
    <img id="cam" src="" style="max-width: 100%; height: auto; margin-top: 20px;">
    <script>
        setInterval(() => {
            fetch('/get_frame')
                .then(r => r.text())
                .then(b64 => {
                    if (b64) document.getElementById('cam').src = 'data:image/jpeg;base64,' + b64;
                });
        }, 100);
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML)

@app.route('/upload', methods=['POST'])
def upload():
    global latest_frame
    latest_frame = request.data
    return "OK", 200

@app.route('/get_frame')
def get_frame():
    global latest_frame
    if latest_frame:
        return base64.b64encode(latest_frame).decode('utf-8')
    return ""

async def handle_ws(websocket, path=None):
    global latest_frame
    async for message in websocket:
        latest_frame = message

async def main_ws():
    # WebSocket на 8080 (внутренний порт, чтобы не конфликтовать)
    async with websockets.serve(handle_ws, "0.0.0.0", 8080):
        print("WebSocket server on 8080")
        await asyncio.Future()

def run_ws():
    asyncio.run(main_ws())

if __name__ == "__main__":
    # WebSocket в фоне
    threading.Thread(target=run_ws, daemon=True).start()
    
    # Flask на порту Render (10000)
    port = int(os.environ.get("PORT", 10000))
    print(f"Flask running on port {port}")
    app.run(host='0.0.0.0', port=port)
