import asyncio
import websockets
import base64
import time
from flask import Flask, render_template_string, Response
import threading

app = Flask(__name__)
latest_frame = None

HTML = """
<!DOCTYPE html>
<html>
<head><title>Live Cam</title></head>
<body style="background:black; text-align:center;">
    <h1 style="color:red;">Live Camera Feed</h1>
    <img src="/video_feed" style="max-width: 100%; height: auto;">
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
        latest_frame = message  # Получаем кадр в байтах

start_server = websockets.serve(handle_ws, "0.0.0.0", 10000)

def run_flask():
    app.run(host='0.0.0.0', port=8080)

if __name__ == "__main__":
    threading.Thread(target=run_flask).start()
    asyncio.get_event_loop().run_until_complete(start_server)
    asyncio.get_event_loop().run_forever()
