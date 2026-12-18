# Dangling Blobs: running it locally

Read [challenge.md](challenge.md) first for the description and hints. This file only covers
setup.

## One command (Windows, PowerShell)

Needs [Docker Desktop](https://www.docker.com/products/docker-desktop/) running, and Git.

```powershell
.\demo.ps1
```

| Command | What it does |
|---|---|
| `.\demo.ps1` | Build (if needed) and put the repository in `handout/repo` |
| `.\demo.ps1 -Stop` | Delete `handout/repo` |
| `.\demo.ps1 -Rebuild` | Force a fresh image build |

If PowerShell refuses to run the script, see the
[player guide](../../docs/README.md#powershell-says-running-scripts-is-disabled).

## Manual setup (Linux / macOS / anything with Docker)

```bash
docker build -t ctf-dangling-blobs .
docker create --name ctf-dangling-blobs ctf-dangling-blobs
mkdir -p handout
docker cp ctf-dangling-blobs:/challenge handout/repo
docker rm ctf-dangling-blobs
```

## Checking your solve (spoiler)

```bash
python solution/solve.py handout/repo
```
