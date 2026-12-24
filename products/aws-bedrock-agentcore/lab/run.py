"""Experiments. Each one starts the agent on localhost:8100 and stops it afterwards.

usage: python run.py contract | state | retry | crash | background | sdk_retry
"""
import json
import os
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import ledger

URL = "http://127.0.0.1:8100"
A, B = "session-a-" + "0" * 30, "session-b-" + "0" * 30


@contextmanager
def server(**env):
    p = subprocess.Popen([sys.executable, "agent.py"], env={**os.environ, **env},
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(100):
            try:
                ping()
                break
            except OSError:
                time.sleep(0.1)
        else:
            raise RuntimeError("server did not start")
        yield p
    finally:
        p.kill()
        p.wait()


def ping(timeout=5):
    with urllib.request.urlopen(URL + "/ping", timeout=timeout) as r:
        return json.load(r)


def invoke(payload, session=A, timeout=10):
    headers = {"Content-Type": "application/json"}
    if session:
        headers["X-Amzn-Bedrock-AgentCore-Runtime-Session-Id"] = session
    req = urllib.request.Request(URL + "/invocations", json.dumps(payload).encode(), headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, json.load(r)
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()
    except OSError as e:  # timeout, or the process died mid-request
        return None, type(e).__name__


def contract():
    with server():
        print("ping", ping())
        print("short session id", invoke({"text": "hi"}, session="abc"))
        print("no session id   ", invoke({"text": "hi"}, session=None)[0])
    with server(LAB_ASYNC_BLOCKING="1"):
        t = threading.Thread(target=invoke, args=({},))
        t.start()
        time.sleep(0.5)
        start = time.time()
        ping()
        print(f"ping while an async handler blocks for 3 s: {time.time() - start:.2f} s")
        t.join()


def state():
    with server():
        print("A turn 1", invoke({"text": "my id is 7", "name": "alice"}, A)[1])
        print("B turn 1", invoke({"text": "hello", "name": "bob"}, B)[1])
    with server():  # new process: what a new microVM looks like to your code
        print("A turn 2", invoke({"text": "what is my id?"}, A)[1])
        threads = [threading.Thread(target=invoke, args=({"action": "append_slow", "text": t}, B))
                   for t in ("first", "second")]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        print("B after two concurrent turns", invoke({"action": "read"}, B)[1])


def retry():
    with server():
        for action, key in (("grant_naive", "req-1"), ("grant_once", "req-2")):
            first_sent = time.time()
            body = {"action": action, "user": "u1", "key": key, "after": 2, "first_sent": first_sent}
            print(action, "attempt 1:", invoke(body, timeout=1))
            print(action, "attempt 2:", invoke({**body, "after": 0}))
            time.sleep(2)
            print(action, "attempt 3:", invoke({**body, "after": 0}))
            print(action, "rows written:", ledger.count("SELECT count(*) FROM grants WHERE ref = ?", (key,)))


def crash():
    body = {"action": "grant_once", "user": "u1", "key": "req-3", "first_sent": time.time() - 60}
    with server() as p:
        print("attempt 1:", invoke({**body, "crash": True}))
        p.wait()
    print("rows", ledger.count(), "| request status:",
          ledger.connect().execute("SELECT status FROM requests WHERE key='req-3'").fetchone()[0])
    with server():
        print("attempt 2:", invoke(body))
    print("rows", ledger.count())


def background():
    with server() as p:
        print("start:", invoke({"action": "batch", "n": 10})[1])
        print("ping:", ping()["status"])
        time.sleep(1.7)
        p.kill()
        p.wait()
    print("process killed; rows written:", ledger.count())
    with server():
        time.sleep(3)
        print("new process ping:", ping()["status"], "| rows written:", ledger.count())


def sdk_retry():
    """Count how many HTTP requests one boto3 invoke_agent_runtime call really sends."""
    import boto3
    from botocore.config import Config

    seen, mode = [], {"name": ""}

    class Fake(BaseHTTPRequestHandler):
        def do_POST(self):
            self.rfile.read(int(self.headers["Content-Length"]))
            seen.append(self.headers["X-Amzn-Bedrock-AgentCore-Runtime-Session-Id"])
            if mode["name"] == "slow":
                time.sleep(2)
            code = 500 if mode["name"] == "500" else 200
            try:
                self.send_response(code)
                if code == 500:
                    self.send_header("x-amzn-ErrorType", "InternalServerException")
                self.send_header("Content-Length", "2")
                self.end_headers()
                self.wfile.write(b"{}")
            except OSError:
                pass

        def log_message(self, *args):
            pass

    fake = ThreadingHTTPServer(("127.0.0.1", 8101), Fake)
    threading.Thread(target=fake.serve_forever, daemon=True).start()
    for name, attempts in (("500", None), ("slow", None), ("500", 1), ("slow", 1)):
        mode["name"] = name
        seen.clear()
        cfg = {"read_timeout": 1}
        if attempts:
            cfg["retries"] = {"total_max_attempts": attempts}
        client = boto3.client("bedrock-agentcore", region_name="us-west-2", endpoint_url="http://127.0.0.1:8101",
                              aws_access_key_id="fake", aws_secret_access_key="fake", config=Config(**cfg))
        try:
            client.invoke_agent_runtime(agentRuntimeArn="arn:aws:bedrock-agentcore:us-west-2:000000000000:runtime/x",
                                        runtimeSessionId=A, payload=b"{}")
            result = "ok"
        except Exception as e:
            result = type(e).__name__
        time.sleep(0.2)
        label = "default retries" if not attempts else "total_max_attempts=1"
        print(f"server={name:4} {label:22} requests received: {len(seen)}  caller got: {result}")
    fake.shutdown()


if __name__ == "__main__":
    for suffix in ("", "-journal"):
        if os.path.exists(ledger.DB + suffix):
            os.remove(ledger.DB + suffix)
    {f.__name__: f for f in (contract, state, retry, crash, background, sdk_retry)}[sys.argv[1]]()
