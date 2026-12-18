import socket
import threading
import hashlib
import base64
import json
import os

def _load_flag():
    try:
        with open("/flag.txt", "r") as f:
            return f.read().strip()
    except OSError:
        return os.environ.get("FLAG", "flag{fake_flag_for_local_testing}")

FLAG = _load_flag()

def recv_exact(conn, n):
    data = bytearray()
    while len(data) < n:
        packet = conn.recv(n - len(data))
        if not packet:
            return None
        data.extend(packet)
    return data

def create_handshake_response(key):
    magic = b"258EAFA5-E914-47DA-95CA-C5AB0DC85B11"
    accept = base64.b64encode(hashlib.sha1(key.encode() + magic).digest()).decode()
    return f"HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: {accept}\r\n\r\n".encode()

def handle_client(conn, addr):
    print(f"[+] Connection from {addr}")
    try:
        req = conn.recv(4096).decode(errors='ignore')
        if "Upgrade: websocket" in req:
            for line in req.split("\r\n"):
                if line.startswith("Sec-WebSocket-Key: "):
                    key = line.split(": ")[1].strip()
                    conn.send(create_handshake_response(key))
                    break
        
        while True:
            header = recv_exact(conn, 2)
            if not header: break
            
            b1, b2 = header[0], header[1]
            opcode = b1 & 0x0f
            if opcode == 0x8: # Connection Close Frame
                break
            
            is_masked = bool(b2 & 0x80)
            payload_len = b2 & 0x7f
            
            if payload_len == 126:
                ext_len = recv_exact(conn, 2)
                payload_len = int.from_bytes(ext_len, 'big')
            elif payload_len == 127:
                ext_len = recv_exact(conn, 8)
                payload_len = int.from_bytes(ext_len, 'big')
                
            if is_masked:
                mask_key = recv_exact(conn, 4)
            else:
                mask_key = b'\x00\x00\x00\x00'
                
            masked_payload = recv_exact(conn, payload_len)
            if not masked_payload: break
            
            # --- GATEWAY SIMULATION (Correct Unmasking & WAF) ---
            gateway_payload = bytearray(payload_len)
            for i in range(payload_len):
                gateway_payload[i] = masked_payload[i] ^ mask_key[i % 4]
                
            if b"admin" in gateway_payload or b"flag" in gateway_payload:
                print(f"[-] Gateway WAF blocked payload from {addr}")
                err_msg = b"Blocked by WAF"
                conn.send(bytes([0x88, len(err_msg)]) + err_msg) # Close frame
                break
                
            # --- BACKEND SIMULATION (Buggy Unmasking) ---
            # Vulnerability: If payload length > 125, the loop index calculation for the masking key is offset by 1.
            backend_payload = bytearray(payload_len)
            for i in range(payload_len):
                if payload_len > 125:
                    # BUG: Index shifted by 1 byte
                    backend_payload[i] = masked_payload[i] ^ mask_key[(i + 1) % 4]
                else:
                    backend_payload[i] = masked_payload[i] ^ mask_key[i % 4]
                    
            print(f"[*] Backend processed payload of length {payload_len}")
            
            try:
                req_data = json.loads(backend_payload.decode('utf-8'))
                if req_data.get("action") == "admin":
                    response = f"Access Granted! Flag: {FLAG}"
                else:
                    response = f"Echo: {req_data.get('data', 'None')}"
            except json.JSONDecodeError:
                response = "Error: Invalid JSON"
            except Exception as e:
                response = f"Error: {str(e)}"
                
            resp_bytes = response.encode()
            resp_len = len(resp_bytes)
            
            if resp_len < 126:
                frame = bytes([0x81, resp_len]) + resp_bytes
            elif resp_len < 65536:
                frame = bytes([0x81, 126]) + resp_len.to_bytes(2, 'big') + resp_bytes
            else:
                frame = bytes([0x81, 127]) + resp_len.to_bytes(8, 'big') + resp_bytes
                
            conn.send(frame)
            
    except Exception as e:
        print(f"[-] Error with {addr}: {e}")
    finally:
        print(f"[-] Connection closed for {addr}")
        conn.close()

def start_server(host='0.0.0.0', port=8000):
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((host, port))
    server.listen(5)
    print(f"[*] The WebSocket Masking Mismatch Challenge listening on {host}:{port}")
    while True:
        conn, addr = server.accept()
        threading.Thread(target=handle_client, args=(conn, addr), daemon=True).start()

if __name__ == "__main__":
    start_server()
