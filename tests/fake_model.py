"""A fake of OpenAI's Responses API: it asks for one shell command, then replies with a text."""

import json
import threading
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

COMMAND = "echo from-the-shell"
REPLY = "The fake model has read the output."


class Responses(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *args):
        pass

    def reply(self, content_type, body):
        self.send_response(200)
        self.send_header("content-type", content_type)
        self.send_header("content-length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        self.reply("application/json", b'{"object": "list", "data": [], "models": []}')

    def do_POST(self):
        request = json.loads(self.rfile.read(int(self.headers["content-length"])))
        self.server.requests.append(request)
        tools = [tool.get("name") for tool in request.get("tools", [])]
        done = any(
            item.get("type") == "function_call_output" for item in request["input"]
        )
        if done or not tools:
            text = {"type": "output_text", "text": REPLY}
            item = {
                "type": "message",
                "role": "assistant",
                "id": "message",
                "content": [text],
            }
        elif "exec_command" in tools:
            item = call("exec_command", {"cmd": COMMAND})
        else:
            item = call("shell_command", {"command": COMMAND})
        usage = {"input_tokens": 1, "output_tokens": 1, "total_tokens": 2}
        events = [
            {"type": "response.created", "response": {"id": "response"}},
            {"type": "response.output_item.done", "output_index": 0, "item": item},
            {
                "type": "response.completed",
                "response": {"id": "response", "usage": usage},
            },
        ]
        body = "".join(
            f"event: {event['type']}\ndata: {json.dumps(event)}\n\n" for event in events
        )
        self.reply("text/event-stream", body.encode())


def call(name, arguments):
    return {
        "type": "function_call",
        "id": "call",
        "call_id": "call",
        "name": name,
        "arguments": json.dumps(arguments),
    }


@contextmanager
def fake_model():
    server = ThreadingHTTPServer(("127.0.0.1", 0), Responses)
    server.requests = []
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        yield server
    finally:
        server.shutdown()
        server.server_close()
