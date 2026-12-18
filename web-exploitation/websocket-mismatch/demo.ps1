<#
.SYNOPSIS
    One-command local launcher for the WebSocket Masking Mismatch CTF challenge.

.EXAMPLE
    .\demo.ps1             # build + start on localhost:8000
    .\demo.ps1 -Port 8005  # use another host port
    .\demo.ps1 -Stop       # stop and remove the container
    .\demo.ps1 -Rebuild    # force a fresh image build
#>
[CmdletBinding()]
param(
    [int]$Port = 8000,
    [switch]$Stop,
    [switch]$Rebuild
)

$Name  = "ctf-websocket-mismatch"
$Image = "ctf-websocket-mismatch"
$Here  = $PSScriptRoot

function Info($msg) { Write-Host "[*] $msg" -ForegroundColor Cyan }
function Ok($msg)   { Write-Host "[+] $msg" -ForegroundColor Green }
function Fail($msg) { Write-Host "[-] $msg" -ForegroundColor Red; exit 1 }

# --- Docker checks --------------------------------------------------------
if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    Fail "Docker is not installed. Get Docker Desktop: https://www.docker.com/products/docker-desktop/"
}
docker info *> $null
if ($LASTEXITCODE -ne 0) { Fail "Docker is installed but not running. Start Docker Desktop and try again." }

# --- Stop -----------------------------------------------------------------
docker rm -f $Name *> $null
if ($Stop) { Ok "WebSocket Masking Mismatch stopped."; exit 0 }

# --- Build ----------------------------------------------------------------
docker image inspect $Image *> $null
if ($Rebuild -or $LASTEXITCODE -ne 0) {
    Info "Building image '$Image' (first run takes a minute)..."
    docker build -t $Image $Here
    if ($LASTEXITCODE -ne 0) { Fail "docker build failed." }
}

# --- Run ------------------------------------------------------------------
Info "Starting container on port $Port..."
docker run -d --name $Name -p "${Port}:8000" $Image *> $null
if ($LASTEXITCODE -ne 0) { Fail "Could not start the container. Is port $Port already in use? Try -Port 8005." }

Write-Host ""
Ok  "WebSocket Masking Mismatch is running."
Write-Host "    Service : ws://localhost:$Port"
Write-Host "    Brief   : challenge.md"
Write-Host "    Stop    : .\demo.ps1 -Stop"
Write-Host ""
