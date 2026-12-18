# TLS Session Hijack: running it locally

Read [challenge.md](challenge.md) first for the description and hints. This file only covers
setup.

## One command (Windows, PowerShell)

Needs [Docker Desktop](https://www.docker.com/products/docker-desktop/) running.

```powershell
.\demo.ps1
```

This builds the image and starts the TCP service on `localhost:8080`.

| Command | What it does |
|---|---|
| `.\demo.ps1` | Build (if needed) and start the challenge |
| `.\demo.ps1 -Port 8085` | Use a different host port |
| `.\demo.ps1 -Stop` | Stop and remove the container |
| `.\demo.ps1 -Rebuild` | Force a fresh image build |

If PowerShell refuses to run the script, see the
[player guide](../../docs/README.md#powershell-says-running-scripts-is-disabled).

## Manual setup (Linux / macOS / anything with Docker)

```bash
docker build -t ctf-tls-session-hijack .
docker run -d --name ctf-tls-session-hijack -p 8080:8080 ctf-tls-session-hijack
```

Then connect to `localhost:8080` over TCP. Stop it with `docker rm -f ctf-tls-session-hijack`.

## Files

```
challenge.md        description + ROT13 hints
demo.ps1            one-command local launcher
Dockerfile          the service (single container, port 8080)
src/                ticket server source
solution/           SPOILER: WRITEUP.md and solve.py
```

## Checking your solve

```bash
python solution/solve.py 127.0.0.1 8080
```
