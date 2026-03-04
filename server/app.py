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
    # check that a COM port was given if using serial data source
    if args.source == "serial":
        if not args.port:   
            print("ERROR: did not properly specify port. Use --port")
            sys.exit(1)
        
        source = SerialSource(port=args.port, baud=args.baud)
    else:
        source = FakeSource()   # use fake source if not specified to use serial

    try:
        source.start()
        actual = "serial" if args.source == "serial" else "fake"    # string declaring if serial or fake is chosen based on CLI
        print(f"Source started: {actual}")
        print(f"Opening serial. port: {args.port}, baud rate: {args.baud}")
        return source, actual
    except Exception as e:
        # if serial fails, use fake source instead
        print(f"failed to start serial source: {e}")
        print("using fake source")
        fake = FakeSource()
        fake.start()
        return fake, "fake"
    
def main():
    # argparse handles CLI for you 
    # https://docs.python.org/3/library/argparse.html
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", choices=["serial", "fake"], default="fake") # add_argument allows user to choose settings in CLI
    parser.add_argument("--port", help="Windows: COM5, Mac: /dev/tty.usbmodemXXXX, Linux: /dev/ttyACM0 or /dev/ttyUSB0")
    parser.add_argument("--baud", type=int, default=115200, help="Specify a baud rate such as 9600 or 115200 (115200 is default if unspecified)")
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
            if time.time() - last_status_t >= 1.0:  # if @ least 1 sec passed
                socketio.emit("status", {"src": src_name, "sent": sent, "dropped": dropped})    # emit sends "status" event to connected browser clients
                last_status_t = time.time()
            try:
                frame = source.read()   # get 1 TelemetryFrame
                print(frame["t_ms"], frame["pot"])
            except Exception:
                dropped += 1
                socketio.sleep(sleep_s)
                continue

            sent += 1
            socketio.emit("telemetry", frame)
            # Serial read already blocks until the next line; extra sleep causes queue buildup.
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