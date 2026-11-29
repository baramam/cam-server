import asyncio
import websockets
import time
from flask import Flask, render_template_string, Response
import threading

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
    async with websockets.serve(handle_ws, "0.0.0.0", 10000):
        await asyncio.Future()

def run_flask():
    # Запускаем Flask на 8080
    app.run(host='0.0.0.0', port=8080)

if __name__ == "__main__":
    # Запускаем Flask в отдельном потоке
    flask_thread = threading.Thread(target=run_flask)
    flask_thread.daemon = True
    flask_thread.start()
    
    # Запускаем WebSocket сервер в основном потоке
    asyncio.run(main_ws())
