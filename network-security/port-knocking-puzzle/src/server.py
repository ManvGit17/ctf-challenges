from flask import Flask, request, jsonify, render_template_string
import time
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')

app = Flask(__name__)

# The correct sequence derived from parsing the log correctly
KNOCK_SEQUENCE = [8033, 8021, 8045, 8011]
FLAG = "flag{kn0ck_kn0ck_wh0s_th3r3_f1r3w4ll}"
LOCKOUT_TIME = 300 # 5 minutes lockout for probing wrong port
KNOCK_WINDOW = 1.0 # 1 second window for entire sequence

# State tracking
# ip -> {'sequence_index': int, 'first_knock_time': float}
client_states = {}
# ip -> lockout_expiry_time (float)
blacklisted_ips = {}
# ip -> unlock_expiry_time (float)
unlocked_ips = {}

HTML_UI = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Nexus Firewall Gateway</title>
    <link href="https://fonts.googleapis.com/css2?family=Fira+Code:wght@400;600&family=Inter:wght@400;700&display=swap" rel="stylesheet">
    <style>
        :root {
            --bg-dark: #0a0e17;
            --glass-bg: rgba(16, 24, 43, 0.6);
            --neon-blue: #00f3ff;
            --neon-red: #ff003c;
            --neon-green: #00ff66;
            --text-main: #e2e8f0;
        }
        
        * { box-sizing: border-box; margin: 0; padding: 0; }
        
        body {
            background: linear-gradient(135deg, #05070a 0%, #0a0e17 100%);
            color: var(--text-main);
            font-family: 'Inter', sans-serif;
            min-height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
            overflow: hidden;
        }

        /* Animated grid background */
        .bg-grid {
            position: absolute;
            top: 0; left: 0; right: 0; bottom: 0;
            background-image: 
                linear-gradient(rgba(0, 243, 255, 0.05) 1px, transparent 1px),
                linear-gradient(90deg, rgba(0, 243, 255, 0.05) 1px, transparent 1px);
            background-size: 30px 30px;
            z-index: 0;
            pointer-events: none;
        }

        .container {
            position: relative;
            z-index: 1;
            background: var(--glass-bg);
            backdrop-filter: blur(12px);
            -webkit-backdrop-filter: blur(12px);
            border: 1px solid rgba(0, 243, 255, 0.2);
            border-radius: 16px;
            padding: 40px;
            width: 100%;
            max-width: 600px;
            box-shadow: 0 0 40px rgba(0, 0, 0, 0.5), inset 0 0 20px rgba(0, 243, 255, 0.05);
            animation: fadeIn 1s ease-out;
        }

        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(20px); }
            to { opacity: 1; transform: translateY(0); }
        }

        h1 {
            font-family: 'Fira Code', monospace;
            color: var(--neon-blue);
            text-align: center;
            margin-bottom: 30px;
            font-size: 1.8rem;
            text-transform: uppercase;
            letter-spacing: 2px;
            text-shadow: 0 0 10px rgba(0, 243, 255, 0.3);
        }

        .status-panel {
            background: rgba(0,0,0,0.4);
            border-radius: 8px;
            padding: 15px;
            margin-bottom: 25px;
            border-left: 4px solid var(--neon-blue);
        }

        .status-panel p {
            font-family: 'Fira Code', monospace;
            font-size: 0.9rem;
            margin: 5px 0;
        }

        .control-group {
            display: flex;
            gap: 15px;
            margin-bottom: 25px;
        }

        input {
            flex: 1;
            background: rgba(0,0,0,0.5);
            border: 1px solid rgba(0, 243, 255, 0.3);
            color: var(--neon-blue);
            padding: 12px 15px;
            border-radius: 8px;
            font-family: 'Fira Code', monospace;
            font-size: 1rem;
            outline: none;
            transition: all 0.3s ease;
        }

        input:focus {
            border-color: var(--neon-blue);
            box-shadow: 0 0 15px rgba(0, 243, 255, 0.2);
        }

        button {
            background: rgba(0, 243, 255, 0.1);
            color: var(--neon-blue);
            border: 1px solid var(--neon-blue);
            padding: 12px 25px;
            border-radius: 8px;
            font-family: 'Fira Code', monospace;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s ease;
            text-transform: uppercase;
            letter-spacing: 1px;
        }

        button:hover {
            background: var(--neon-blue);
            color: #000;
            box-shadow: 0 0 20px rgba(0, 243, 255, 0.4);
        }

        .btn-admin {
            width: 100%;
            background: rgba(0, 255, 102, 0.1);
            color: var(--neon-green);
            border-color: var(--neon-green);
            margin-top: 10px;
        }

        .btn-admin:hover {
            background: var(--neon-green);
            color: #000;
            box-shadow: 0 0 20px rgba(0, 255, 102, 0.4);
        }

        #terminal {
            background: #000;
            border-radius: 8px;
            padding: 15px;
            font-family: 'Fira Code', monospace;
            font-size: 0.85rem;
            height: 150px;
            overflow-y: auto;
            border: 1px solid rgba(255,255,255,0.1);
        }

        .log-error { color: var(--neon-red); }
        .log-success { color: var(--neon-green); }
        .log-info { color: #8892b0; }
        
        /* Micro-animations */
        .pulse {
            display: inline-block;
            width: 8px;
            height: 8px;
            background: var(--neon-green);
            border-radius: 50%;
            margin-right: 8px;
            box-shadow: 0 0 10px var(--neon-green);
            animation: pulse-anim 2s infinite;
        }

        @keyframes pulse-anim {
            0% { opacity: 1; transform: scale(1); }
            50% { opacity: 0.5; transform: scale(0.8); }
            100% { opacity: 1; transform: scale(1); }
        }
    </style>
</head>
<body>
    <div class="bg-grid"></div>
    <div class="container">
        <h1>Nexus Gateway</h1>
        
        <div class="status-panel">
            <p><span class="pulse"></span> System: <span style="color:var(--neon-green)">ONLINE</span></p>
            <p class="log-info">Routing interface locked. Submit internal port knocks via API or terminal.</p>
        </div>

        <div class="control-group">
            <input type="number" id="portInput" placeholder="Enter target port (e.g. 8000)">
            <button onclick="sendKnock()">Transmit</button>
        </div>

        <button class="btn-admin" onclick="accessAdmin()">Access Admin Panel</button>

        <div style="margin-top: 25px;">
            <p style="font-family:'Fira Code', monospace; font-size: 0.8rem; color:#8892b0; margin-bottom:5px;">Terminal Output:</p>
            <div id="terminal">
                <div class="log-info">> Awaiting input...</div>
            </div>
        </div>
    </div>

    <script>
        function logMsg(msg, type='log-info') {
            const term = document.getElementById('terminal');
            term.innerHTML += `<div class="${type}">> ${msg}</div>`;
            term.scrollTop = term.scrollHeight;
        }

        async function sendKnock() {
            const port = document.getElementById('portInput').value;
            if (!port) return;
            
            logMsg(`Transmitting knock to port ${port}...`, 'log-info');
            try {
                const res = await fetch('/api/knock', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({port: parseInt(port)})
                });
                const data = await res.json();
                
                if (res.ok) {
                    logMsg(data.status, 'log-success');
                } else {
                    logMsg(data.error || 'Request failed', 'log-error');
                }
            } catch (e) {
                logMsg('Network error', 'log-error');
            }
            document.getElementById('portInput').value = '';
        }

        async function accessAdmin() {
            logMsg('Attempting to bind admin interface...', 'log-info');
            try {
                const res = await fetch('/api/admin');
                const data = await res.json();
                
                if (res.ok) {
                    logMsg(`FLAG OBTAINED: ${data.flag}`, 'log-success');
                } else {
                    logMsg(data.error || 'Access Denied', 'log-error');
                }
            } catch (e) {
                logMsg('Network error', 'log-error');
            }
        }
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML_UI)

@app.route('/api/knock', methods=['POST'])
def knock():
    ip = request.remote_addr
    now = time.time()
    
    # Check if IP is blacklisted
    if ip in blacklisted_ips:
        if now < blacklisted_ips[ip]:
            return jsonify({"error": f"Firewall triggered. IP {ip} blacklisted."}), 403
        else:
            del blacklisted_ips[ip]
            logging.info(f"Lockout expired for {ip}")
            
    data = request.get_json()
    if not data or 'port' not in data:
        return jsonify({"error": "Missing 'port' in JSON payload"}), 400
        
    try:
        port = int(data['port'])
    except ValueError:
        return jsonify({"error": "Invalid port format"}), 400
        
    # Initialize state for new knock sequence
    if ip not in client_states:
        client_states[ip] = {'sequence_index': 0, 'first_knock_time': now}
        
    state = client_states[ip]
    
    # If the time window has expired, reset the sequence back to index 0
    if now - state['first_knock_time'] > KNOCK_WINDOW:
        state['sequence_index'] = 0
        state['first_knock_time'] = now
        
    expected_port = KNOCK_SEQUENCE[state['sequence_index']]
    
    if port == expected_port:
        state['sequence_index'] += 1
        if state['sequence_index'] == len(KNOCK_SEQUENCE):
            logging.info(f"[+] IP {ip} successfully completed the knock sequence!")
            unlocked_ips[ip] = now + 10 # Unlock for 10 seconds
            del client_states[ip]
            return jsonify({"status": "Sequence accepted. Admin panel unsealed for 10 seconds."})
        return jsonify({"status": f"Knock registered for {port}."})
    else:
        # Wrong port probed!
        logging.warning(f"[-] IP {ip} hit wrong port {port} (expected {expected_port}). Blacklisting for {LOCKOUT_TIME}s.")
        blacklisted_ips[ip] = now + LOCKOUT_TIME
        if ip in client_states:
            del client_states[ip]
        return jsonify({"error": f"WRONG PORT. Intrusion detected. IP {ip} blacklisted for 300s."}), 403

@app.route('/api/admin', methods=['GET'])
def admin():
    ip = request.remote_addr
    now = time.time()
    
    if ip in blacklisted_ips and now < blacklisted_ips[ip]:
        return jsonify({"error": "IP Blacklisted."}), 403

    if ip in unlocked_ips and now < unlocked_ips[ip]:
        return jsonify({"flag": FLAG})
    else:
        return jsonify({"error": "Access Denied. Internal port sequence lock active."}), 403

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000)
