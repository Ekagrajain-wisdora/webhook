import os
from flask import Flask, request, jsonify, render_template_string, send_file
import datetime
import json

app = Flask(__name__)

# 🔒 Secret key
SECRET_KEY = "mahadev"

# 📁 Log file
LOG_FILE = "alerts_log.txt"

# 🖥️ Dynamic port for Render
PORT = int(os.environ.get("PORT", 5000))

# HTML template for log viewer
LOG_HTML = """
<!DOCTYPE html>
<html>
<head>
  <title>TradingView Alerts Logs</title>
  <style>
    body { font-family: Arial, sans-serif; background: #f4f4f9; color: #333; padding: 20px; }
    h2 { color: #444; }
    pre { background: #fff; padding: 15px; border-radius: 5px; overflow-x: auto; }
    .log-entry { border-bottom: 1px solid #ccc; margin-bottom: 10px; padding-bottom: 5px; }
    a { text-decoration: none; color: #007bff; }
  </style>
</head>
<body>
  <h2>📩 TradingView Alerts Logs</h2>
  <p><a href="/download_logs">Download Full Log</a></p>
  {% for entry in logs %}
    <div class="log-entry"><pre>{{ entry }}</pre></div>
  {% endfor %}
</body>
</html>
"""

@app.route('/webhook', methods=['POST', 'GET'])
def webhook():
    if request.method == 'GET':
        return "<h3>✅ Webhook server running!</h3><p>Send POST request to /webhook with TradingView alert JSON.</p>"

    data = request.get_json()
    if not data:
        return jsonify({"status":"error","message":"No JSON received"}), 400

    if data.get("secret") != SECRET_KEY:
        return jsonify({"status":"error","message":"Invalid secret key"}), 403

    # Timestamp
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Log entry
    log_entry = f"[{timestamp}] {json.dumps(data, indent=2)}\n"

    # Append to file
    with open(LOG_FILE, "a") as f:
        f.write(log_entry + "\n")

    # Print to console
    print(log_entry)

    return jsonify({"status":"success","message":"Alert received"}), 200

# ✅ Serve logs in browser
@app.route('/logs', methods=['GET'])
def show_logs():
    if not os.path.exists(LOG_FILE):
        return "<p>No logs yet.</p>"

    with open(LOG_FILE, "r") as f:
        lines = f.read().strip().split("\n\n")[-50:]  # last 50 entries

    return render_template_string(LOG_HTML, logs=lines)

# ✅ Download logs as file
@app.route('/download_logs', methods=['GET'])
def download_logs():
    if not os.path.exists(LOG_FILE):
        return "No logs to download.", 404
    return send_file(LOG_FILE, as_attachment=True)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=PORT)
