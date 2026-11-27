import os
import socket
from datetime import datetime
from flask import Flask, request, render_template_string

app = Flask(__name__)

SOCKET_HOST = os.environ.get('SOCKET_HOST', 'socket_server')  # ชื่อ service ใน docker-compose
SOCKET_PORT = int(os.environ.get('SOCKET_PORT', 12345))

history = []  # เก็บประวัติข้อความล่าสุด

PAGE = """
<!doctype html>
<html lang="th">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Socket Messenger</title>
<style>
  :root {
    --bg1: #1e1b4b; --bg2: #4c1d95;
    --card: #ffffff; --text: #1f2937; --muted: #6b7280;
    --accent: #7c3aed; --accent2: #6d28d9;
    --ok-bg: #ecfdf5; --ok: #047857; --err-bg: #fef2f2; --err: #b91c1c;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0; min-height: 100vh; padding: 40px 16px;
    font-family: "Segoe UI", "Noto Sans Thai", Tahoma, sans-serif;
    background: linear-gradient(135deg, var(--bg1), var(--bg2));
    color: var(--text);
  }
  .wrap { max-width: 640px; margin: 0 auto; }
  header { color: #fff; text-align: center; margin-bottom: 24px; }
  header h1 { margin: 0 0 6px; font-size: 28px; }
  header p { margin: 0; opacity: .8; font-size: 14px; }
  .card {
    background: var(--card); border-radius: 16px; padding: 24px;
    box-shadow: 0 20px 40px rgba(0,0,0,.25); margin-bottom: 20px;
  }
  label { font-weight: 600; display: block; margin-bottom: 8px; }
  textarea {
    width: 100%; min-height: 110px; padding: 12px 14px; font: inherit;
    border: 2px solid #e5e7eb; border-radius: 10px; resize: vertical;
    transition: border-color .15s;
  }
  textarea:focus { outline: none; border-color: var(--accent); }
  .row { display: flex; justify-content: space-between; align-items: center; margin-top: 12px; }
  .hint { color: var(--muted); font-size: 13px; }
  button {
    background: var(--accent); color: #fff; border: 0; border-radius: 10px;
    padding: 10px 22px; font: inherit; font-weight: 600; cursor: pointer;
    transition: background .15s, transform .05s;
  }
  button:hover { background: var(--accent2); }
  button:active { transform: scale(.97); }
  .result { border-radius: 12px; padding: 16px; margin-top: 18px; }
  .result.ok { background: var(--ok-bg); border-left: 4px solid var(--ok); }
  .result.err { background: var(--err-bg); border-left: 4px solid var(--err); }
  .result h3 { margin: 0 0 6px; font-size: 13px; text-transform: uppercase;
               letter-spacing: .05em; color: var(--muted); }
  .result p { margin: 0 0 12px; white-space: pre-wrap; word-break: break-word; }
  .result p:last-child { margin-bottom: 0; }
  .result.ok .resp { color: var(--ok); font-weight: 600; }
  .result.err .resp { color: var(--err); font-weight: 600; }
  h2 { margin: 0 0 12px; font-size: 18px; }
  ul { list-style: none; margin: 0; padding: 0; }
  li { padding: 10px 0; border-top: 1px solid #f3f4f6; }
  li:first-child { border-top: 0; }
  .msg { white-space: pre-wrap; word-break: break-word; }
  .reply { color: var(--accent); font-size: 14px; margin-top: 2px; white-space: pre-wrap; }
  .time { color: var(--muted); font-size: 12px; float: right; }
  .empty { color: var(--muted); font-size: 14px; }
  footer { text-align: center; color: rgba(255,255,255,.6); font-size: 12px; }
</style>
</head>
<body>
<div class="wrap">
  <header>
    <h1>💬 Socket Messenger</h1>
    <p>Flask → TCP Socket Server ({{ host }}:{{ port }})</p>
  </header>

  <div class="card">
    <form method="post">
      <label for="message">ข้อความ</label>
      <textarea id="message" name="message" placeholder="พิมพ์ข้อความที่จะส่งไปยัง socket server..." required autofocus></textarea>
      <div class="row">
        <span class="hint">Ctrl + Enter เพื่อส่ง</span>
        <button type="submit">ส่งข้อความ ➤</button>
      </div>
    </form>

    {% if result %}
    <div class="result {{ 'ok' if result.ok else 'err' }}">
      <h3>Message sent</h3>
      <p>{{ result.message }}</p>
      <h3>Response from server</h3>
      <p class="resp">{{ result.response }}</p>
    </div>
    {% endif %}
  </div>

  <div class="card">
    <h2>ประวัติล่าสุด</h2>
    {% if history %}
    <ul>
      {% for h in history %}
      <li>
        <span class="time">{{ h.time }}</span>
        <div class="msg">{{ h.message }}</div>
        <div class="reply">↳ {{ h.response }}</div>
      </li>
      {% endfor %}
    </ul>
    {% else %}
    <p class="empty">ยังไม่มีข้อความ</p>
    {% endif %}
  </div>

  <footer>Chapter 3 · Exercise 2 · Flask + Socket API + Docker</footer>
</div>
<script>
  document.getElementById('message').addEventListener('keydown', function (e) {
    if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) this.form.submit();
  });
</script>
</body>
</html>
"""


def send_to_socket(message):
    """ส่งข้อความไปยัง socket server และคืนค่า (สำเร็จหรือไม่, ข้อความตอบกลับ)"""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client_socket:
            client_socket.settimeout(5)
            client_socket.connect((SOCKET_HOST, SOCKET_PORT))
            client_socket.sendall(message.encode('utf-8'))
            response = client_socket.recv(1024).decode('utf-8')
        return True, response
    except OSError as e:
        return False, f"เชื่อมต่อ socket server ไม่ได้: {e}"


@app.route('/', methods=['GET', 'POST'])
def index():
    result = None
    if request.method == 'POST':
        message = request.form.get('message', '').strip()
        if message:
            ok, response = send_to_socket(message)
            result = {'ok': ok, 'message': message, 'response': response}
            history.insert(0, {
                'time': datetime.now().strftime('%H:%M:%S'),
                'message': message,
                'response': response,
            })
            del history[10:]

    return render_template_string(
        PAGE,
        result=result,
        history=history,
        host=SOCKET_HOST,
        port=SOCKET_PORT,
    )


if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5000)