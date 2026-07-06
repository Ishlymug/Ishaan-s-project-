"""
LAN Messenger - Website Version
--------------------------------
Run this on ONE computer on your network. It starts a small local
website that anyone on the same Wi-Fi/network can open in their
browser (phone, laptop, tablet - anything with a browser) to chat.

HOW TO USE:
1. Install Flask (only needed once):
       pip install flask
   (If "pip" doesn't work, try "pip3 install flask")

2. Run this file on one computer:
       python3 lan_chat_website.py

3. It will print an address like:
       Running on http://192.168.1.42:5000
   That "192.168.1.42" part is YOUR computer's address on the network.

4. On ANY device connected to the same Wi-Fi/network (phone, another
   laptop, etc.), open a web browser and go to that same address,
   e.g.:
       http://192.168.1.42:5000
   Everyone who opens that page can chat with everyone else.

NOTES:
- The computer running this script must stay on and running for the
  chat to keep working - it's acting as the little "server."
- Your firewall may ask permission the first time - allow it.
- All devices must be on the same local network.
- Messages are stored in memory only - closing the server clears the
  chat history.
"""

from flask import Flask, request, jsonify
import socket
import time

app = Flask(__name__)

# Simple in-memory message store: list of {"sender": ..., "text": ..., "time": ...}
messages = []

# --- The webpage itself (HTML + CSS + JavaScript) ---
PAGE = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>LAN Chat</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            max-width: 500px;
            margin: 0 auto;
            padding: 15px;
            background: #f4f4f4;
        }
        h2 { text-align: center; color: #333; }
        #chat-box {
            background: white;
            border: 1px solid #ccc;
            border-radius: 8px;
            height: 400px;
            overflow-y: auto;
            padding: 10px;
            margin-bottom: 10px;
        }
        .msg { margin-bottom: 8px; }
        .msg .sender { font-weight: bold; color: #2a6fbb; }
        .msg .time { font-size: 0.75em; color: #999; margin-left: 6px; }
        #input-row { display: flex; gap: 5px; }
        #name-input, #text-input {
            padding: 8px;
            border: 1px solid #ccc;
            border-radius: 5px;
            font-size: 14px;
        }
        #name-input { width: 100px; }
        #text-input { flex: 1; }
        button {
            padding: 8px 16px;
            border: none;
            background: #2a6fbb;
            color: white;
            border-radius: 5px;
            cursor: pointer;
            font-size: 14px;
        }
        button:hover { background: #1e5490; }
    </style>
</head>
<body>
    <h2>LAN Chat</h2>
    <div id="chat-box"></div>
    <div id="input-row">
        <input id="name-input" type="text" placeholder="Your name">
        <input id="text-input" type="text" placeholder="Type a message..." onkeydown="if(event.key==='Enter') sendMessage()">
        <button onclick="sendMessage()">Send</button>
    </div>

    <script>
        let lastCount = 0;

        // Remember name between visits on this device
        document.getElementById('name-input').value = localStorage.getItem('lanChatName') || '';

        function sendMessage() {
            const nameInput = document.getElementById('name-input');
            const textInput = document.getElementById('text-input');
            const name = nameInput.value.trim() || 'Anonymous';
            const text = textInput.value.trim();
            if (!text) return;

            localStorage.setItem('lanChatName', name);

            fetch('/send', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({sender: name, text: text})
            });

            textInput.value = '';
        }

        function loadMessages() {
            fetch('/messages')
                .then(res => res.json())
                .then(data => {
                    if (data.length === lastCount) return;
                    lastCount = data.length;

                    const box = document.getElementById('chat-box');
                    box.innerHTML = '';
                    data.forEach(m => {
                        const div = document.createElement('div');
                        div.className = 'msg';
                        div.innerHTML = `<span class="sender">${escapeHtml(m.sender)}:</span> ${escapeHtml(m.text)} <span class="time">${m.time}</span>`;
                        box.appendChild(div);
                    });
                    box.scrollTop = box.scrollHeight;
                });
        }

        function escapeHtml(str) {
            const div = document.createElement('div');
            div.innerText = str;
            return div.innerHTML;
        }

        // Poll for new messages every 1.5 seconds
        setInterval(loadMessages, 1500);
        loadMessages();
    </script>
</body>
</html>
"""


@app.route("/")
def home():
    return PAGE


@app.route("/messages")
def get_messages():
    return jsonify(messages)


@app.route("/send", methods=["POST"])
def send_message():
    data = request.get_json()
    sender = (data.get("sender") or "Anonymous").strip()[:30]
    text = (data.get("text") or "").strip()[:500]

    if text:
        messages.append({
            "sender": sender,
            "text": text,
            "time": time.strftime("%H:%M")
        })
        # Keep only the last 200 messages so memory doesn't grow forever
        if len(messages) > 200:
            del messages[0:len(messages) - 200]

    return jsonify({"status": "ok"})


def get_local_ip():
    """Find this computer's local network IP to display to the user."""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


if __name__ == "__main__":
    local_ip = get_local_ip()
    print("=" * 50)
    print("LAN Chat is starting...")
    print(f"On THIS computer, open:   http://localhost:8080")
    print(f"On OTHER devices, open:   http://{local_ip}:8080")
    print("(Other devices must be on the same Wi-Fi/network)")
    print("=" * 50)
    app.run(host="0.0.0.0", port=8080, debug=False)