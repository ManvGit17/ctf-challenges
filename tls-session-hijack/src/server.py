import socket
import threading
import hashlib
import hmac
import time
import base64
import secrets
import os

FLAG_FILE = "/flag.txt"
SEED = secrets.token_hex(16)
start_time = time.time()
active_sessions = set()

def load_flag():
    with open(FLAG_FILE, "r") as f:
        return f.read().strip()

class DER:
    @staticmethod
    def _len_bytes(length):
        if length < 0x80:
            return bytes([length])
        bs = bytearray()
        v = length
        while v > 0:
            bs.insert(0, v & 0xFF)
            v >>= 8
        return bytes([0x80 | len(bs)]) + bytes(bs)

    @staticmethod
    def encode_boolean(v):
        return b'\x01\x01' + (b'\xFF' if v else b'\x00')

    @staticmethod
    def encode_integer(v):
        if v == 0:
            return b'\x02\x01\x00'
        bs = bytearray()
        val = abs(v)
        while val > 0:
            bs.insert(0, val & 0xFF)
            val >>= 8
        if bs[0] & 0x80:
            bs.insert(0, 0x00)
        return b'\x02' + DER._len_bytes(len(bs)) + bytes(bs)

    @staticmethod
    def encode_utf8_string(s):
        data = s.encode('utf-8')
        return b'\x0c' + DER._len_bytes(len(data)) + data

    @staticmethod
    def encode_octet_string(data):
        return b'\x04' + DER._len_bytes(len(data)) + data

    @staticmethod
    def encode_sequence(contents):
        return b'\x30' + DER._len_bytes(len(contents)) + contents

    @staticmethod
    def decode(data, offset=0):
        if offset + 2 > len(data):
            return None
        tag = data[offset]
        lb = data[offset + 1]
        if lb & 0x80:
            nlen = lb & 0x7F
            if offset + 2 + nlen > len(data):
                return None
            length = int.from_bytes(data[offset+2:offset+2+nlen], 'big')
            value_start = offset + 2 + nlen
        else:
            length = lb
            value_start = offset + 2
        if value_start + length > len(data):
            return None
        return (tag, length, data[value_start:value_start+length], value_start + length)


def create_ticket(seed, username, session_id, is_admin, timestamp=None):
    if timestamp is None:
        timestamp = int(time.time())

    key = hashlib.sha256(seed.encode() + b":ticket_v1").digest()

    ver_der = DER.encode_integer(1)
    ts_der = DER.encode_integer(timestamp)
    un_der = DER.encode_utf8_string(username)
    sid_der = DER.encode_octet_string(session_id)
    ad_der = DER.encode_boolean(is_admin)

    mac_input = ver_der + ts_der + un_der + sid_der + ad_der
    mac = hmac.new(key, mac_input, hashlib.sha256).digest()
    mac_der = DER.encode_octet_string(mac)

    return DER.encode_sequence(ver_der + ts_der + un_der + sid_der + ad_der + mac_der)


def validate_ticket(seed, data):
    try:
        r = DER.decode(data, 0)
        if not r or r[0] != 0x30:
            return None
        _, _, inner, _ = r

        fields = []
        pos = 0
        while pos < len(inner):
            r2 = DER.decode(inner, pos)
            if not r2:
                break
            t, _, v, n = r2
            fields.append((t, v))
            pos = n

        if len(fields) != 6:
            return None

        if fields[0][0] != 0x02 or fields[1][0] != 0x02:
            return None
        if fields[2][0] != 0x0C or fields[3][0] != 0x04 or fields[4][0] != 0x01 or fields[5][0] != 0x04:
            return None

        ver = int.from_bytes(fields[0][1], 'big')
        ts = int.from_bytes(fields[1][1], 'big')
        un = fields[2][1].decode('utf-8')
        sid = fields[3][1]
        ad = fields[4][1] != b'\x00'
        mac = fields[5][1]

        now = int(time.time())
        if abs(now - ts) > 300:
            return None

        key = hashlib.sha256(seed.encode() + b":ticket_v1").digest()
        mac_input = (DER.encode_integer(ver) + DER.encode_integer(ts) +
                     DER.encode_utf8_string(un) + DER.encode_octet_string(sid) + DER.encode_boolean(ad))

        expected_mac = hmac.new(key, mac_input, hashlib.sha256).digest()

        if mac != expected_mac:
            return None

        return {'version': ver, 'timestamp': ts, 'username': un, 'session_id': sid, 'is_admin': ad}
    except Exception:
        return None


def handle_client(conn):
    try:
        raw = conn.recv(4096)
        if not raw:
            return
        line = raw.split(b'\n', 1)[0].decode('utf-8').strip()

        if line == "STATUS":
            resp = (
                f"=== Server Status ===\n"
                f"Start time: {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(start_time))}\n"
                f"Uptime: {int(time.time() - start_time)} seconds\n"
                f"Session Seed: {SEED}\n"
            )
            conn.sendall(resp.encode())

        elif line.startswith("LOGIN "):
            username = line[6:].strip()
            if not username:
                conn.sendall(b"ERROR: Username required\n")
                return
            session_id = secrets.token_bytes(8)
            active_sessions.add(session_id)
            ticket = create_ticket(SEED, username, session_id, False)
            b64 = base64.b64encode(ticket).decode()
            conn.sendall(f"TICKET:{b64}\n".encode())

        elif line.startswith("RESUME "):
            b64 = line[7:].strip()
            try:
                data = base64.b64decode(b64)
            except Exception:
                conn.sendall(b"ERROR: Invalid base64\n")
                return
            result = validate_ticket(SEED, data)
            if result is None:
                conn.sendall(b"DENIED: Invalid or expired ticket\n")
            elif result['session_id'] not in active_sessions:
                conn.sendall(b"DENIED: Unrecognized session (did you skip LOGIN?)\n")
            elif result['is_admin']:
                flag = load_flag()
                conn.sendall(f"FLAG:{flag}\n".encode())
            else:
                conn.sendall(b"DENIED: Admin access required\n")

        else:
            conn.sendall(b"ERROR: Unknown command\n")
    except Exception as e:
        try:
            conn.sendall(f"ERROR: {e}\n".encode())
        except Exception:
            pass
    finally:
        conn.close()


def main():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(('0.0.0.0', 8080))
    s.listen(5)
    print(f"[*] TLS Session Hijack server on port 8080 (seed: {SEED})")

    while True:
        conn, addr = s.accept()
        t = threading.Thread(target=handle_client, args=(conn,), daemon=True)
        t.start()


if __name__ == "__main__":
    main()
