#!/usr/bin/env python3
"""Usage: python solve.py [pcap]   (default ../usb_phantom.pcap)

Pulls the USB HID Interrupt IN reports out of a raw usbmon-style capture and
replays the keyboard state machine: Shift changes case, Backspace removes the
last character. A naive "one keycode = one character" reading leaves the typos
in and misses the real text.
"""
import re
import struct
import sys
from pathlib import Path

KEY_CODES = {
    0x04: 'a', 0x05: 'b', 0x06: 'c', 0x07: 'd', 0x08: 'e', 0x09: 'f', 0x0a: 'g', 0x0b: 'h', 0x0c: 'i', 0x0d: 'j',
    0x0e: 'k', 0x0f: 'l', 0x10: 'm', 0x11: 'n', 0x12: 'o', 0x13: 'p', 0x14: 'q', 0x15: 'r', 0x16: 's', 0x17: 't',
    0x18: 'u', 0x19: 'v', 0x1a: 'w', 0x1b: 'x', 0x1c: 'y', 0x1d: 'z',
    0x1e: '1', 0x1f: '2', 0x20: '3', 0x21: '4', 0x22: '5', 0x23: '6', 0x24: '7', 0x25: '8', 0x26: '9', 0x27: '0',
    0x2c: ' ', 0x2d: '-', 0x2e: '=', 0x2f: '[', 0x30: ']', 0x31: '\\', 0x33: ';', 0x34: "'", 0x35: '`', 0x36: ',',
    0x37: '.', 0x38: '/', 0x2a: 'BACKSPACE',
}
SHIFT_KEYS = {
    0x04: 'A', 0x05: 'B', 0x06: 'C', 0x07: 'D', 0x08: 'E', 0x09: 'F', 0x0a: 'G', 0x0b: 'H', 0x0c: 'I', 0x0d: 'J',
    0x0e: 'K', 0x0f: 'L', 0x10: 'M', 0x11: 'N', 0x12: 'O', 0x13: 'P', 0x14: 'Q', 0x15: 'R', 0x16: 'S', 0x17: 'T',
    0x18: 'U', 0x19: 'V', 0x1a: 'W', 0x1b: 'X', 0x1c: 'Y', 0x1d: 'Z',
    0x2d: '_', 0x2f: '{', 0x30: '}',
}


def decode(pcap_path):
    with open(pcap_path, "rb") as f:
        f.read(24)  # global header
        output = []
        while True:
            packet_header = f.read(16)
            if not packet_header:
                break
            _, _, incl_len, _ = struct.unpack('<IIII', packet_header)
            packet_data = f.read(incl_len)
            if len(packet_data) < 72:
                continue
            hid_data = packet_data[64:72]
            modifier, keycode = hid_data[0], hid_data[2]
            if keycode == 0:
                continue
            if keycode == 0x2a:  # backspace
                if output:
                    output.pop()
                continue
            if modifier & 0x02:
                char = SHIFT_KEYS.get(keycode, '')
            else:
                char = KEY_CODES.get(keycode, '')
            if char:
                output.append(char)
    return "".join(output)


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else str(Path(__file__).parent.parent / "usb_phantom.pcap")
    text = decode(path)
    match = re.search(r"flag\{[^}]*\}", text)
    print(match.group() if match else text)
