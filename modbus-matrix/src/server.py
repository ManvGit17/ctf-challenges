import socket
import struct
import random
import time
import threading
import logging
import sys

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')

HOST = '0.0.0.0'
PORT = 502

# Shared state
state_lock = threading.Lock()
coils = [0] * 8
last_read_time = 0
last_read_value = 0
flag_revealed = False

flag = b"flag{m4tr1x_c0ntr0l_0v3rr1d3}"
# Pad flag to even length
if len(flag) % 2 != 0:
    flag += b'\x00'
flag_registers = [0] * (len(flag) // 2)

for i in range(len(flag_registers)):
    # Modbus registers are 16-bit. Pack 2 chars per register.
    flag_registers[i] = struct.unpack('>H', flag[i*2:i*2+2])[0]

def update_coils():
    global coils
    while True:
        with state_lock:
            for i in range(8):
                coils[i] = random.choice([0, 1])
        time.sleep(5)

def handle_client(conn, addr):
    global last_read_time, last_read_value, flag_revealed
    logging.info(f"Connected by {addr}")
    try:
        while True:
            data = conn.recv(1024)
            if not data:
                break
            if len(data) < 12:
                continue
            
            try:
                trans_id, proto_id, length, unit_id, fc = struct.unpack('>HHHBB', data[:8])
            except struct.error:
                continue
                
            if proto_id != 0:
                continue
                
            req_data = data[8:]
            
            if fc == 1: # Read Coils
                try:
                    start_addr, quant = struct.unpack('>HH', req_data[:4])
                except struct.error:
                    continue
                    
                if start_addr == 0 and quant == 8:
                    with state_lock:
                        byte_val = sum(coils[i] << i for i in range(8))
                        last_read_value = byte_val
                        last_read_time = time.time()
                    
                    resp_len = 4
                    resp = struct.pack('>HHHBBBB', trans_id, proto_id, resp_len, unit_id, fc, 1, byte_val)
                    conn.sendall(resp)
                    logging.info(f"Read Coils 0-7. Status byte: {byte_val}")
                else:
                    byte_count = (quant + 7) // 8
                    resp_len = 3 + byte_count
                    resp = struct.pack('>HHHBBB', trans_id, proto_id, resp_len, unit_id, fc, byte_count) + (b'\x00' * byte_count)
                    conn.sendall(resp)

            elif fc == 6: # Write Single Register
                try:
                    reg_addr, reg_val = struct.unpack('>HH', req_data[:4])
                except struct.error:
                    continue
                    
                if reg_addr == 50:
                    with state_lock:
                        current_time = time.time()
                        time_diff = current_time - last_read_time
                        expected_val = (last_read_value * 1337) % 65536
                        
                    if time_diff <= 3.0:
                        if reg_val == expected_val:
                            with state_lock:
                                flag_revealed = True
                            logging.info(f"SUCCESS! Valid authorization code {reg_val} written within {time_diff:.1f}s. Flag unlocked.")
                        else:
                            logging.info(f"FAILED: Invalid value. Expected {expected_val}, got {reg_val}")
                    else:
                        logging.info("FAILED: Time window expired (>3s) or coils not read.")
                
                resp_len = 6
                resp = struct.pack('>HHHBBHH', trans_id, proto_id, resp_len, unit_id, fc, reg_addr, reg_val)
                conn.sendall(resp)

            elif fc == 3: # Read Holding Registers
                try:
                    start_addr, quant = struct.unpack('>HH', req_data[:4])
                except struct.error:
                    continue
                    
                if start_addr >= 100 and start_addr + quant <= 100 + len(flag_registers):
                    with state_lock:
                        is_revealed = flag_revealed
                        
                    if is_revealed:
                        offset = start_addr - 100
                        vals = flag_registers[offset:offset+quant]
                        byte_count = quant * 2
                        resp_len = 3 + byte_count
                        resp = struct.pack('>HHHBBB', trans_id, proto_id, resp_len, unit_id, fc, byte_count)
                        for v in vals:
                            resp += struct.pack('>H', v)
                        conn.sendall(resp)
                        logging.info("Flag registers read.")
                    else:
                        # Return 0s if not unlocked
                        byte_count = quant * 2
                        resp_len = 3 + byte_count
                        resp = struct.pack('>HHHBBB', trans_id, proto_id, resp_len, unit_id, fc, byte_count) + (b'\x00' * byte_count)
                        conn.sendall(resp)
                else:
                    byte_count = quant * 2
                    resp_len = 3 + byte_count
                    resp = struct.pack('>HHHBBB', trans_id, proto_id, resp_len, unit_id, fc, byte_count) + (b'\x00' * byte_count)
                    conn.sendall(resp)
            else:
                resp = struct.pack('>HHHBBB', trans_id, proto_id, 3, unit_id, fc | 0x80, 0x01)
                conn.sendall(resp)

    except Exception as e:
        logging.error(f"Error handling client {addr}: {e}")
    finally:
        conn.close()

def start_server():
    threading.Thread(target=update_coils, daemon=True).start()
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind((HOST, PORT))
    s.listen(5)
    logging.info(f"Modbus Matrix Server listening on {HOST}:{PORT}")
    while True:
        try:
            conn, addr = s.accept()
            threading.Thread(target=handle_client, args=(conn, addr), daemon=True).start()
        except KeyboardInterrupt:
            logging.info("Shutting down.")
            sys.exit(0)

if __name__ == '__main__':
    start_server()
