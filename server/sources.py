"""
sources.py: Collects sensor data from an Arduino over serial or from a fake data generator

Jacob Frankel & Sally Golding
ACM x WECE 2026 Arduino Dashboard Workshop
"""

import serial
import json
from dataclasses import dataclass
from typing import Protocol, TypedDict, Any
import random
import time

# TypedDicts have fixed schema, making them better for reading json 
# https://mypy.readthedocs.io/en/stable/typed_dict.html
class TelemetryFrame(TypedDict):    # holds data from Arduino componets at a specific time, t_ms
    t_ms: int
    pot: float
    temp: float

# Protocol means that any class with start(self) and read(self) can be used as a DataSource 
# https://typing.python.org/en/latest/spec/protocol.html
class DataSource(Protocol):
    def start(self) -> None:    #left undefined b/c FakeSource or SerialSource will always be used
        ...

    def read(self) -> TelemetryFrame:
        ...
    
def clamp(x: float) -> float:   # ensures float values stay between 0 and 1 (normalized)
    if x < 0.0:
        return 0.0
    if x > 1.0:
        return 1.0
    return x
    
def validate_frame(frame: Any) -> TelemetryFrame:   # checks if serial data is a TelemetryFrame ( dict w/ t_ms, pot, and temp)
    if not isinstance(frame, dict):
        raise ValueError("frame is not a dict")

    try:
        t_ms = int(frame["t_ms"])
        pot = clamp(float(frame["pot"]))
        temp = clamp(float(frame["temp"]))

    except (KeyError, TypeError, ValueError) as e:  # if serial parsed wrong (t_ms can't be an int, pot can't be a float, and/or temp can't be a float)
        raise ValueError(f"bad frame: {e}")

    return {"t_ms": t_ms, "pot": pot, "temp": temp}

# @dataclass is a decorator that auto generates boiletplate methods like __init__ for classes that mainly store data 
# https://docs.python.org/3/library/dataclasses.html
@dataclass  
class SerialSource:
    port: str
    baud: int = 115200
    timeout_s: float = 0.2

    def start(self) -> None:
        self.ser = serial.Serial(self.port, self.baud, timeout=self.timeout_s)  # open serial port connection with script
        time.sleep(1.5)     # give arduino time to auto reset when serial port opens
        self.ser.reset_input_buffer()   # clear any garbage data from the serial port

    def read(self) -> TelemetryFrame:
        line = self.ser.readline().decode("utf-8", errors="replace").strip()    # ensures read line is a string w/ nothing but the json formatting (no \n)
        if not line:    # if empty string or \n
            raise ValueError("empty line or timeout")
        
        try:
            if not line.startswith("{"):    # check if sent data is json format
                raise ValueError("non-json line")
            serial_dict = json.loads(line)  # turn json string into dict
            return validate_frame(serial_dict)
        except:
            raise ValueError(f"bad json: {line}")
    
@dataclass
class FakeSource:
    def start(self) -> None:
        self.start_time = time.time()

    def read(self) -> TelemetryFrame:
        return {
            't_ms': int((time.time() - self.start_time) * 1000),    # check elapsed time in milliseconds
            'pot': clamp(random.random()), 
            'temp': clamp(random.random())
            }