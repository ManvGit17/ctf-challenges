# Quorum Reconstructor: running it locally

Read [challenge.md](challenge.md) first for the description and hints. This file only covers
setup.

## One command (Windows, PowerShell)

Needs [Docker Desktop](https://www.docker.com/products/docker-desktop/) running.

```powershell
.\demo.ps1
```

| Command | What it does |
|---|---|
| `.\demo.ps1` | Build (if needed) and start the challenge |
| `.\demo.ps1 -Port 5050` | Use a different host port |
| `.\demo.ps1 -Stop` | Stop and remove the container |
| `.\demo.ps1 -Rebuild` | Force a fresh image build |

If PowerShell refuses to run the script, see the
[player guide](../../docs/README.md#powershell-says-running-scripts-is-disabled).

## Manual setup (Linux / macOS / anything with Docker)

```bash
docker build --build-arg FLAG='flag{...}' -t ctf-quorum-reconstructor .
docker run -d --name ctf-quorum-reconstructor -p 5000:5000 ctf-quorum-reconstructor
```

Then open `http://localhost:5000`. Stop it with `docker rm -f ctf-quorum-reconstructor`.

## Checking your solve (spoiler)

```bash
pip install websockets
python solution/solve.py 127.0.0.1 5000
```
