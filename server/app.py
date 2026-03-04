"""
app.py: creates Flask web server and emits source data through websockets to client

Jacob Frankel & Sally Golding
ACM x WECE 2026 Arduino Dashboard Workshop
"""

import argparse
import sys

import time

from flask import Flask
from flask_socketio import SocketIO

from sources import SerialSource, FakeSource, DataSource

def create_source(args) -> tuple[DataSource, str]:
    # TODO: pick which DataSource to use based on CLI (--source)
    # TODO: if using serial, require a port and use requested baud rate
    # TODO: start the source
    # TODO: if serial fails, fall back to fake mode so the dashboard still works live

    raise NotImplementedError("create_source TODO")
    
def main():
    # argparse handles CLI for you 
    # https://docs.python.org/3/library/argparse.html
    parser = argparse.ArgumentParser()

    # TODO: add CLI flags:
    #  - --source (serial/fake)
    #  - --port (COM port/tty path)
    #  - --baud (default 115200)

    args = parser.parse_args()

    source, src_name = create_source(args)

    # Flask creates web server that clients (browser dashboard) connect to 
    # static_folder points to the location where the frontend files are
    # static_url_path="" makes frontend files accessible from root URL
    # https://flask.palletsprojects.com/en/stable/
    app = Flask(__name__, static_folder="static", static_url_path="")
    socketio = SocketIO(app)    # SocketIO uses websockets to have real time client/server messaging https://websocket.org/ https://socket.io/docs/v4/

    @app.route("/")
    def index():
        return app.send_static_file("index.html")

    def telemetry_loop():
        period_s = 1.0 / 20.0   # 20 Hz
        sleep_s = period_s if src_name == "fake" else 0.0
        dropped = 0
        sent = 0

        last_status_t = time.time()

        while True: # infinite loop
            # TODO: broadcast status every sec:
            #  - current source (serial/fake)
            #  - frames sent
            #  - frames dropped

            try:
                # TODO: read one telemetry frame from active DataSource
                frame = source.read()
            except Exception:
                # TODO: if a read fails, count it as dropped and skip emitting telemetry this tick
                socketio.sleep(sleep_s)
                continue

            # TODO: broadcast telemetry frame to all connected browsers
            # TODO: throttle loop to ~20 Hz

            socketio.sleep(sleep_s)

    print("")
    print("Hardware Telemetry Dashboard")
    print("----------------------------")
    print(f"Mode : {args.source}")
    print(f"Port : {args.port}")
    print(f"Baud : {args.baud}")
    print("")
    print("Open browser at: http://127.0.0.1:5000")
    print("")

    socketio.start_background_task(telemetry_loop)  # background task loop runs alongside web server
    socketio.run(app, host="127.0.0.1", port=5000)

if __name__ == "__main__":
    main()