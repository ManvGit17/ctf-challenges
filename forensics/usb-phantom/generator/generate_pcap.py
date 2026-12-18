#!/usr/bin/env python3
"""Builds usb_phantom.pcap. Spoiler: shows exactly how the flag is hidden."""
import random
import struct
import time

FLAG = "flag{u5b_h1d_p4rs3r}"

KEY_CODES = {
    'a': 0x04, 'b': 0x05, 'c': 0x06, 'd': 0x07, 'e': 0x08, 'f': 0x09, 'g': 0x0a, 'h': 0x0b, 'i': 0x0c, 'j': 0x0d,
    'k': 0x0e, 'l': 0x0f, 'm': 0x10, 'n': 0x11, 'o': 0x12, 'p': 0x13, 'q': 0x14, 'r': 0x15, 's': 0x16, 't': 0x17,
    'u': 0x18, 'v': 0x19, 'w': 0x1a, 'x': 0x1b, 'y': 0x1c, 'z': 0x1d,
    '1': 0x1e, '2': 0x1f, '3': 0x20, '4': 0x21, '5': 0x22, '6': 0x23, '7': 0x24, '8': 0x25, '9': 0x26, '0': 0x27,
    ' ': 0x2c, '-': 0x2d, '=': 0x2e, '[': 0x2f, ']': 0x30, '\\': 0x31, ';': 0x33, "'": 0x34, '`': 0x35, ',': 0x36,
    '.': 0x37, '/': 0x38, 'BACKSPACE': 0x2a,
}
SHIFT_KEYS = {
    'A': 0x04, 'B': 0x05, 'C': 0x06, 'D': 0x07, 'E': 0x08, 'F': 0x09, 'G': 0x0a, 'H': 0x0b, 'I': 0x0c, 'J': 0x0d,
    'K': 0x0e, 'L': 0x0f, 'M': 0x10, 'N': 0x11, 'O': 0x12, 'P': 0x13, 'Q': 0x14, 'R': 0x15, 'S': 0x16, 'T': 0x17,
    'U': 0x18, 'V': 0x19, 'W': 0x1a, 'X': 0x1b, 'Y': 0x1c, 'Z': 0x1d,
    '_': 0x2d, '{': 0x2f, '}': 0x30,
}


def key_for(char):
    if char in KEY_CODES:
        return 0x00, KEY_CODES[char]
    if char in SHIFT_KEYS:
        return 0x02, SHIFT_KEYS[char]
    if char == '\b':
        return 0x00, KEY_CODES['BACKSPACE']
    return 0x00, 0x00


class PcapGenerator:
    def __init__(self, filename):
        self.f = open(filename, 'wb')
        # magic, ver major, ver minor, thiszone, sigfigs, snaplen, network (220 = USB Linux)
        self.f.write(struct.pack('<IHHIIII', 0xa1b2c3d4, 2, 4, 0, 0, 65535, 220))
        self.ts = 1600000000.0

    def write_packet(self, data):
        ts_sec = int(self.ts)
        ts_usec = int((self.ts - ts_sec) * 1000000)
        self.f.write(struct.pack('<IIII', ts_sec, ts_usec, len(data), len(data)))
        self.f.write(data)
        self.ts += random.uniform(0.01, 0.1)

    def write_hid_packet(self, modifier, keycode):
        # minimal usbmon-style 64-byte header followed by an 8-byte HID report.
        hdr = bytearray(64)
        struct.pack_into('<Q', hdr, 0, random.randint(10000, 99999))
        hdr[8] = ord('C')
        hdr[9] = 1  # URB_INTERRUPT
        hdr[10] = 0x81
        hdr[11] = 2
        struct.pack_into('<H', hdr, 12, 1)
        ts_sec = int(self.ts)
        struct.pack_into('<q', hdr, 16, ts_sec)
        struct.pack_into('<i', hdr, 24, int((self.ts - ts_sec) * 1000000))
        struct.pack_into('<I', hdr, 32, 8)
        struct.pack_into('<I', hdr, 36, 8)
        struct.pack_into('<i', hdr, 48, 10)
        hid_data = struct.pack('<BBBBBBBB', modifier, 0, keycode, 0, 0, 0, 0, 0)
        self.write_packet(hdr + hid_data)

    def keypress(self, modifier, keycode):
        self.write_hid_packet(modifier, keycode)
        self.write_hid_packet(0, 0)  # key-up

    def close(self):
        self.f.close()


def simulate_typing(pcap, text, error_rate):
    for char in text:
        if random.random() < error_rate:
            wrong = random.choice("abcdefghijklmnopqrstuvwxyz0123456789 ")
            mod, key = key_for(wrong)
            pcap.keypress(mod, key)
            mod, key = key_for('\b')
            pcap.keypress(mod, key)
        mod, key = key_for(char)
        pcap.keypress(mod, key)


def main():
    random.seed(1337)
    pcap = PcapGenerator("usb_phantom.pcap")

    for _ in range(100):
        pcap.keypress(0, 0)

    text_before = (
        "Hello there. I am typing some random things on my keyboard to make sure this "
        "capture has enough packets. Did you know that USB keyboards send raw scan "
        "codes? Sometimes I make typos though, so ignore those! Anyway, here is a "
        "secret for you. "
    )
    simulate_typing(pcap, text_before, error_rate=0.10)
    simulate_typing(pcap, FLAG, error_rate=0.40)
    simulate_typing(pcap, " That is all I have to say. " * 3, error_rate=0.05)

    pcap.close()
    print("Generated usb_phantom.pcap")


if __name__ == "__main__":
    main()
