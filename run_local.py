"""
Auxilia CBT App - Local Runner
Runs a local web client mirroring the Auxilia Compose UI and bridges to LM Studio.
"""

import http.server
import json
import socketserver
import subprocess
import urllib.request
import webbrowser
from typing import Any, Dict

PORT = 8000
LM_STUDIO_API = "http://127.0.0.1:1234/v1/chat/completions"
DEFAULT_MODEL = "cbt_bot"

HTML_CONTENT = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Auxilia CBT Companion</title>
    <style>
        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
        }
        body {
            background-color: #F5F7FA;
            height: 100vh;
            display: flex;
            flex-direction: column;
        }
        .header {
            background: #ffffff;
            box-shadow: 0 2px 4px rgba(0, 0, 0, 0.08);
            padding: 16px 24px;
            display: flex;
            align-items: center;
            gap: 14px;
            z-index: 10;
        }
        .logo {
            width: 44px;
            height: 44px;
            border-radius: 50%;
            background: linear-gradient(135deg, #00796B, #26A69A);
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
            font-size: 22px;
            font-weight: 700;
            box-shadow: 0 2px 6px rgba(0, 121, 107, 0.25);
        }
        .title-container {
            flex: 1;
        }
        .header h1 {
            font-size: 20px;
            font-weight: 600;
            color: #1a1a1a;
        }
        .status-badge {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            font-size: 12px;
            color: #2E7D32;
            background: #E8F5E9;
            padding: 3px 10px;
            border-radius: 12px;
            margin-top: 4px;
        }
        .status-dot {
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background-color: #2E7D32;
        }
        .chat-container {
            flex: 1;
            overflow-y: auto;
            padding: 24px;
            display: flex;
            flex-direction: column;
            gap: 12px;
            max-width: 900px;
            width: 100%;
            margin: 0 auto;
        }
        .chat-bubble {
            max-width: 75%;
            padding: 14px 18px;
            border-radius: 14px;
            font-size: 15px;
            line-height: 1.5;
            white-space: pre-wrap;
            word-wrap: break-word;
            box-shadow: 0 1px 3px rgba(0,0,0,0.06);
        }
        .chat-bubble.user {
            align-self: flex-end;
            background-color: #00796B;
            color: #ffffff;
            border-bottom-right-radius: 4px;
        }
        .chat-bubble.assistant {
            align-self: flex-start;
            background-color: #ffffff;
            color: #1a1a1a;
            border-bottom-left-radius: 4px;
            border: 1px solid #ECEFF1;
        }
        .typing-indicator {
            align-self: flex-start;
            color: #78909C;
            font-size: 14px;
            font-style: italic;
            padding: 6px 12px;
            display: none;
        }
        .input-bar {
            background: #ffffff;
            border-top: 1px solid #E0E0E0;
            padding: 16px 24px;
        }
        .input-inner {
            max-width: 900px;
            margin: 0 auto;
            display: flex;
            gap: 12px;
        }
        .text-input {
            flex: 1;
            padding: 14px 18px;
            font-size: 15px;
            border: 1px solid #CFD8DC;
            border-radius: 10px;
            outline: none;
            transition: border-color 0.2s;
        }
        .text-input:focus {
            border-color: #00796B;
            box-shadow: 0 0 0 2px rgba(0, 121, 107, 0.15);
        }
        .send-btn {
            background-color: #00796B;
            color: white;
            border: none;
            border-radius: 10px;
            padding: 0 24px;
            font-size: 15px;
            font-weight: 600;
            cursor: pointer;
            transition: background-color 0.2s;
        }
        .send-btn:hover:not(:disabled) {
            background-color: #00695C;
        }
        .send-btn:disabled {
            background-color: #B2DFDB;
            cursor: not-allowed;
        }
    </style>
</head>
<body>
    <div class="header">
        <div class="logo">A</div>
        <div class="title-container">
            <h1>Auxilia CBT Companion</h1>
            <div class="status-badge" id="statusBadge">
                <span class="status-dot"></span>
                <span id="statusText">Connected to LM Studio (cbt_bot)</span>
            </div>
        </div>
    </div>

    <div class="chat-container" id="chatContainer">
        <div class="chat-bubble assistant">Hello! I am Auxilia, your CBT therapy companion. How are you feeling today? Share whatever is on your mind.</div>
    </div>

    <div class="typing-indicator" id="typingIndicator">Auxilia is typing...</div>

    <div class="input-bar">
        <form class="input-inner" id="chatForm">
            <input type="text" class="text-input" id="userInput" placeholder="How are you feeling today?" autocomplete="off" />
            <button type="submit" class="send-btn" id="sendBtn">Send</button>
        </form>
    </div>

    <script>
        const chatContainer = document.getElementById('chatContainer');
        const userInput = document.getElementById('userInput');
        const sendBtn = document.getElementById('sendBtn');
        const typingIndicator = document.getElementById('typingIndicator');
        const chatForm = document.getElementById('chatForm');

        const messages = [
            { role: "system", content: "You are Auxilia, a supportive CBT therapy companion. Help the user reframe negative thoughts." }
        ];

        function appendBubble(role, text) {
            const bubble = document.createElement('div');
            bubble.className = `chat-bubble ${role}`;
            bubble.textContent = text;
            chatContainer.appendChild(bubble);
            chatContainer.scrollTop = chatContainer.scrollHeight;
        }

        chatForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const text = userInput.value.trim();
            if (!text) return;

            appendBubble('user', text);
            messages.push({ role: "user", content: text });
            userInput.value = '';
            userInput.disabled = true;
            sendBtn.disabled = true;
            typingIndicator.style.display = 'block';

            try {
                const response = await fetch('/api/chat', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ messages })
                });

                const data = await response.json();
                if (data.reply) {
                    appendBubble('assistant', data.reply);
                    messages.push({ role: "assistant", content: data.reply });
                } else if (data.error) {
                    appendBubble('assistant', `⚠️ Error: ${data.error}`);
                }
            } catch (err) {
                appendBubble('assistant', `⚠️ Could not reach LM Studio: ${err.message}`);
            } finally {
                typingIndicator.style.display = 'none';
                userInput.disabled = false;
                sendBtn.disabled = false;
                userInput.focus();
            }
        });
    </script>
</body>
</html>
"""

class ReusableThreadingTCPServer(socketserver.ThreadingMixIn, socketserver.TCPServer):
    allow_reuse_address = True
    daemon_threads = True


class AuxiliaHandler(http.server.BaseHTTPRequestHandler):
    def _send_json(self, status_code: int, payload: Dict[str, Any]):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/" or self.path.startswith("/index"):
            content = HTML_CONTENT.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(content)))
            self.end_headers()
            self.wfile.write(content)
        elif self.path == "/api/health":
            self._send_json(200, {"status": "ok", "model": DEFAULT_MODEL})
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        if self.path != "/api/chat":
            self.send_response(404)
            self.end_headers()
            return

        try:
            content_length = int(self.headers.get("Content-Length", 0))
        except ValueError:
            self._send_json(400, {"error": "Invalid Content-Length header"})
            return

        if content_length <= 0:
            self._send_json(400, {"error": "Empty request body"})
            return

        body = self.rfile.read(content_length)
        try:
            data = json.loads(body.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as e:
            self._send_json(400, {"error": f"Invalid JSON payload: {e}"})
            return

        messages = data.get("messages")
        if not isinstance(messages, list) or len(messages) == 0:
            self._send_json(400, {"error": "'messages' must be a non-empty list"})
            return

        try:
            payload = {
                "model": DEFAULT_MODEL,
                "messages": messages,
                "temperature": 0.7,
            }
            req = urllib.request.Request(
                LM_STUDIO_API,
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"},
            )
            with urllib.request.urlopen(req, timeout=60) as resp:
                resp_json = json.loads(resp.read().decode("utf-8"))
                reply = resp_json["choices"][0]["message"]["content"]
                self._send_json(200, {"reply": reply})
        except Exception as e:
            self._send_json(502, {"error": str(e)})

def check_or_start_lm_studio():
    # Test if LM Studio is responding
    try:
        with urllib.request.urlopen("http://127.0.0.1:1234/v1/models", timeout=2) as resp:
            print("[OK] LM Studio local server is active.")
            return True
    except Exception:
        print("[INFO] LM Studio server is not responding on port 1234. Attempting to start via 'lms' CLI...")
        try:
            subprocess.run(["lms", "server", "start"], check=True)
            subprocess.run(["lms", "load", DEFAULT_MODEL, "-y"], check=True)
            print("[OK] LM Studio server and model started successfully!")
            return True
        except Exception as e:
            print(f"[WARN] Could not automatically start LM Studio: {e}")
            print("Please ensure LM Studio is open and the Local Server is started on port 1234.")
            return False

def main():
    print("=" * 60)
    print(" Starting Auxilia CBT Companion (Local LM Studio Bridge)")
    print("=" * 60)
    
    check_or_start_lm_studio()
    
    url = f"http://localhost:{PORT}"
    print(f"\n[READY] Auxilia CBT UI available at: {url}")
    print("Opening browser automatically...\n")
    
    try:
        webbrowser.open(url)
    except Exception:
        pass

    with ReusableThreadingTCPServer(("", PORT), AuxiliaHandler) as httpd:
        print("Press Ctrl+C to stop the local server.\n")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nShutting down server.")

if __name__ == "__main__":
    main()

