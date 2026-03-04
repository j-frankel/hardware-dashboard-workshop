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

    # TODO: extract t_ms, pot, temp from frame
    # TODO: return {"t_ms": t_ms, "pot": pot, "temp": temp}

    raise NotImplementedError("validate_frame TODO")

# @dataclass is a decorator that auto generates boiletplate methods like __init__ for classes that mainly store data 
# https://docs.python.org/3/library/dataclasses.html
@dataclass  
class SerialSource:
    port: str
    baud: int = 115200
    timeout_s: float = 0.2

    def start(self) -> None:
        # TODO: open serial port
        # TODO: sleep 1.5s, then clear input buffer
        raise NotImplementedError("SerialSource.start TODO")

    def read(self) -> TelemetryFrame:
        # TODO: read one line
        # TODO: if empty, raise ValueError("empty line or timeout")
        # TODO: if doesn't start w/ "{", raise ValueError("non-json line")
        # TODO: turn line to json and send TelemetryFrame
        raise NotImplementedError("SerialSource.read TODO")
    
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