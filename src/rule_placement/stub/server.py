"""A fake model API with canned replies. No model is involved.

It runs inside a container without a network, next to the real agent binary. For each
command in the list it answers with one shell tool call. Then it answers "done".
It logs every request, so the check can read what the agent told the "model".

Usage: server.py <port> <commands.json> <requests.jsonl> [status]
With a status such as 401 it refuses every model call with that HTTP status.
"""

import json
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

PREFIX = "stub_call_"


def _results_so_far(body: dict) -> int:
    """Count the tool results for our calls in the conversation."""
    ids = set()
    for message in body.get("messages", []):
        content = message.get("content")
        for block in content if isinstance(content, list) else []:
            if block.get("type") == "tool_result":
                ids.add(block.get("tool_use_id"))
    for item in body.get("input", []) if isinstance(body.get("input"), list) else []:
        if str(item.get("type", "")).endswith("_call_output"):
            ids.add(item.get("call_id"))
    return len([i for i in ids if str(i).startswith(PREFIX)])


def has_tools(body: dict) -> bool:
    """Codex can send its tools as an input item."""
    items = body.get("input") if isinstance(body.get("input"), list) else []
    return bool(body.get("tools")) or any(item.get("type") == "additional_tools" for item in items)


def anthropic_events(body: dict, command: str | None, index: int) -> list[dict]:
    if command is None:
        block, stop = {"type": "text", "text": ""}, "end_turn"
        delta = {"type": "text_delta", "text": "done"}
    else:
        block, stop = {"type": "tool_use", "id": f"{PREFIX}{index}", "name": "Bash", "input": {}}, "tool_use"
        call = {"command": command, "description": "Run a command"}
        delta = {"type": "input_json_delta", "partial_json": json.dumps(call)}
    message = {
        "id": f"msg_stub_{index}",
        "type": "message",
        "role": "assistant",
        "model": body.get("model", "stub"),
        "content": [],
        "stop_reason": None,
        "stop_sequence": None,
        "usage": {"input_tokens": 100, "output_tokens": 1, "cache_read_input_tokens": 20},
    }
    return [
        {"type": "message_start", "message": message},
        {"type": "content_block_start", "index": 0, "content_block": block},
        {"type": "content_block_delta", "index": 0, "delta": delta},
        {"type": "content_block_stop", "index": 0},
        {
            "type": "message_delta",
            "delta": {"stop_reason": stop, "stop_sequence": None},
            "usage": {"output_tokens": 10},
        },
        {"type": "message_stop"},
    ]


def openai_events(body: dict, command: str | None, index: int) -> list[dict]:
    if command is None:
        item = {
            "type": "message",
            "id": f"msg_stub_{index}",
            "role": "assistant",
            "status": "completed",
            "content": [{"type": "output_text", "text": "done", "annotations": []}],
        }
    else:
        # Codex runs this model in "code mode": the shell is called from JavaScript.
        script = f"const r = await tools.exec_command({json.dumps({'cmd': command})}); text(r.output);"
        item = {
            "type": "custom_tool_call",
            "id": f"ctc_stub_{index}",
            "call_id": f"{PREFIX}{index}",
            "namespace": "functions",
            "name": "exec",
            "input": script,
            "status": "completed",
        }
    usage = {
        "input_tokens": 100,
        "input_tokens_details": {"cached_tokens": 20},
        "output_tokens": 10,
        "output_tokens_details": {"reasoning_tokens": 0},
        "total_tokens": 110,
    }
    response = {"id": f"resp_stub_{index}", "object": "response", "status": "in_progress", "output": []}
    done = {**response, "status": "completed", "output": [item], "usage": usage}
    return [
        {"type": "response.created", "response": response},
        {"type": "response.output_item.added", "output_index": 0, "item": item},
        {"type": "response.output_item.done", "output_index": 0, "item": item},
        {"type": "response.completed", "response": done},
    ]


def make_handler(commands: list[str], log: Path, status: int):
    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, *args) -> None:
            pass

        def _send(self, code: int, content_type: str, data: bytes) -> None:
            self.send_response(code)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def _json(self, code: int, value: dict) -> None:
            self._send(code, "application/json", json.dumps(value).encode())

        def do_GET(self) -> None:
            # 426 tells Codex to use plain HTTP and not a WebSocket.
            code = 426 if self.path.endswith("/responses") else 404
            self._json(code, {"error": {"type": "not_found_error", "message": "stub"}})

        do_HEAD = do_GET

        def do_POST(self) -> None:
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
            path = self.path.split("?")[0]
            with log.open("a") as stream:
                stream.write(json.dumps({"time": time.time(), "path": path, "body": body}) + "\n")
            if path.endswith("/count_tokens"):
                return self._json(200, {"input_tokens": 100})
            if not path.endswith(("/messages", "/responses")):
                return self._json(404, {"error": {"type": "not_found_error", "message": "stub"}})
            if status != 200:
                error = {"type": "authentication_error", "message": "stub refuses this call"}
                return self._json(status, {"type": "error", "error": error})
            index = _results_so_far(body)
            # A side request without tools, such as a title, gets plain text.
            command = commands[index] if has_tools(body) and index < len(commands) else None
            make_events = anthropic_events if path.endswith("/messages") else openai_events
            events = make_events(body, command, index)
            text = "".join(f"event: {e['type']}\ndata: {json.dumps(e)}\n\n" for e in events)
            self._send(200, "text/event-stream", text.encode())

    return Handler


def main() -> None:
    port, commands, log = int(sys.argv[1]), json.loads(Path(sys.argv[2]).read_text()), Path(sys.argv[3])
    status = int(sys.argv[4]) if len(sys.argv) > 4 else 200
    ThreadingHTTPServer(("127.0.0.1", port), make_handler(commands, log, status)).serve_forever()


if __name__ == "__main__":
    main()
