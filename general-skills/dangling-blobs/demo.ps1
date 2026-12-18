<#
.SYNOPSIS
    One-command local launcher for the Dangling Blobs CTF challenge.

.EXAMPLE
    .\demo.ps1             # build and copy the repository to handout\repo
    .\demo.ps1 -Stop       # delete handout\repo
    .\demo.ps1 -Rebuild    # force a fresh image build
#>
[CmdletBinding()]
param(
    [switch]$Stop,
    [switch]$Rebuild
)

$Name  = "ctf-dangling-blobs"
$Image = "ctf-dangling-blobs"
$Here  = $PSScriptRoot
$Repo  = Join-Path $Here "handout\repo"

function Info($msg) { Write-Host "[*] $msg" -ForegroundColor Cyan }
function Ok($msg)   { Write-Host "[+] $msg" -ForegroundColor Green }
function Fail($msg) { Write-Host "[-] $msg" -ForegroundColor Red; exit 1 }

# --- Docker checks --------------------------------------------------------
if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    Fail "Docker is not installed. Get Docker Desktop: https://www.docker.com/products/docker-desktop/"
}
docker info *> $null
if ($LASTEXITCODE -ne 0) { Fail "Docker is installed but not running. Start Docker Desktop and try again." }

docker rm -f $Name *> $null
if (Test-Path $Repo) { Remove-Item -Recurse -Force $Repo }
if ($Stop) { Ok "Handout removed."; exit 0 }

# --- Build ----------------------------------------------------------------
docker image inspect $Image *> $null
if ($Rebuild -or $LASTEXITCODE -ne 0) {
    Info "Building image '$Image' (first run takes a minute)..."
    docker build -t $Image $Here
    if ($LASTEXITCODE -ne 0) { Fail "docker build failed." }
}

# --- Copy the handout -----------------------------------------------------
New-Item -ItemType Directory -Force (Split-Path $Repo) | Out-Null
docker create --name $Name $Image *> $null
docker cp "${Name}:/challenge" $Repo *> $null
$copied = $LASTEXITCODE
docker rm $Name *> $null
if ($copied -ne 0) { Fail "Could not copy the repository out of the image." }

Write-Host ""
Ok  "Challenge is ready."
Write-Host "    Repository : $Repo"
Write-Host "    Brief      : challenge.md"
Write-Host "    Clean up   : .\demo.ps1 -Stop"
Write-Host ""
