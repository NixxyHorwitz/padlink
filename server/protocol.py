"""Wire protocol between the phone (web UI) and the PC server.

Client -> server (binary):
  STATE (14 bytes, little-endian)
    0     u8   type = 0x01
    1     u8   seq  (wraps 0..255, used to drop stale packets)
    2-3   u16  buttons  (XUSB bit layout, see BUTTONS)
    4     u8   left trigger  0..255
    5     u8   right trigger 0..255
    6-7   i16  LX
    8-9   i16  LY
    10-11 i16  RX
    12-13 i16  RY
  PING (2 bytes)
    0     u8   type = 0x02
    1     u8   id

Server -> client:
  PONG (binary, 2 bytes): 0x03, id
  Everything else is small JSON text (rare events: hello, rumble, full, ...)
"""

import struct

TYPE_STATE = 0x01
TYPE_PING = 0x02
TYPE_PONG = 0x03

STATE_FMT = struct.Struct("<BBHBBhhhh")
STATE_SIZE = STATE_FMT.size  # 14

# XUSB button bits — the web UI sends exactly these, so no remapping is needed.
BUTTONS = {
    "DPAD_UP": 0x0001,
    "DPAD_DOWN": 0x0002,
    "DPAD_LEFT": 0x0004,
    "DPAD_RIGHT": 0x0008,
    "START": 0x0010,
    "BACK": 0x0020,
    "LEFT_THUMB": 0x0040,
    "RIGHT_THUMB": 0x0080,
    "LEFT_SHOULDER": 0x0100,
    "RIGHT_SHOULDER": 0x0200,
    "GUIDE": 0x0400,
    "A": 0x1000,
    "B": 0x2000,
    "X": 0x4000,
    "Y": 0x8000,
}


def parse_state(data: bytes):
    """Return (seq, buttons, lt, rt, lx, ly, rx, ry) or None if malformed."""
    if len(data) != STATE_SIZE:
        return None
    _type, seq, buttons, lt, rt, lx, ly, rx, ry = STATE_FMT.unpack(data)
    return seq, buttons, lt, rt, lx, ly, rx, ry


def seq_is_newer(new: int, last: int) -> bool:
    """Serial-number arithmetic on a u8 counter."""
    diff = (new - last) & 0xFF
    return 0 < diff < 128
