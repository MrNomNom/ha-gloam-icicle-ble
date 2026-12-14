"""Byte protocol of the IOTBT dual-colour Christmas lights (product 0x49).

Worked out on 2026-12-14 by writing to the lights and reading their EA 81 state
reply plus camera recordings. C1 and C2 are the two interleaved bulb sets.
"""
from __future__ import annotations

WRITE_UUID = "0000ff01-0000-1000-8000-00805f9b34fb"
MANUFACTURER_ID = 0x5A00

# E0 02 mode numbers. Names 1-8 follow the vendor app; 9-16 describe what they do.
# Numbers above 16 start nothing (the light freezes its output); 0 becomes 3.
EFFECTS: dict[str, int] = {
    "C1 Steady on": 1,
    "C2 Steady on": 2,
    "Mix (C1&C2 Steady on)": 3,
    "C1 Breath": 4,
    "C2 Breath": 5,
    "C1 Twinkle": 6,
    "C2 Twinkle": 7,
    "C1&C2 Breath": 8,
    "C1/C2 Crossfade": 9,
    "C1 Fast Twinkle": 10,
    "C1/C2 Alternate Flash": 11,
    "C1/C2 Slow Crossfade": 12,
    "C1 Flash": 13,
    "C2 Flash": 14,
    "C1 Flash 2": 15,
    "C1/C2 Crossfade 2": 16,
}
EFFECT_NAMES = {v: k for k, v in EFFECTS.items()}


def frame(payload: bytes, seq: int, cmd_id: int) -> bytes:
    """Transport header: 00 seq 80 00 len(2) len+1 cmd_id (0x0a = reply wanted, 0x0b = none)."""
    n = len(payload)
    return bytes([0, seq & 0xFF, 0x80, 0, n >> 8, n & 0xFF, (n + 1) & 0xFF, cmd_id]) + payload


def power(on: bool) -> bytes:
    """Sent with cmd_id 0x0a. The light drops the BLE link after switching off."""
    return bytes([0x71, 0x23 if on else 0x24])


def static(mix: int, brightness: int) -> bytes:
    """Steady light: mix 0 = all C1 .. 100 = all C2, brightness 0-100. Ends in a sum checksum."""
    p = bytes([0x3B, 0xB1, 0, 0, 0, mix, brightness, 0, 0, 0x1E, 0, 0])
    return p + bytes([sum(p) & 0xFF])


def effect(mode: int, speed: int, brightness: int) -> bytes:
    """Built-in mode 1-16, speed 0-100 (100 fastest), brightness 0-100."""
    return bytes([0xE0, 0x02, 0x00, mode, speed, brightness])


def parse_state(data: bytes) -> dict | None:
    """Manufacturer data 0x5A00 (and EA 81 reply bytes 6+): 80 <23 on> <70 effect | 61 steady> <mode> <speed>.

    Brightness and the C1/C2 mix are not reported.
    """
    if len(data) < 5 or data[0] != 0x80:
        return None
    state: dict = {"on": data[1] == 0x23}
    if data[2] == 0x70:
        state["effect"] = EFFECT_NAMES.get(data[3])
        state["speed"] = data[4]
    elif data[2] == 0x61:
        state["effect"] = None
    return state
