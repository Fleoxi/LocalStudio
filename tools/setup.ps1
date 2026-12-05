# LocalStudio setup for Windows. Safe to re-run: it skips what is already there.
#   powershell -ExecutionPolicy Bypass -File tools\setup.ps1          install
#   powershell -ExecutionPolicy Bypass -File tools\setup.ps1 -Check   report only
param([switch]$Check)
$ErrorActionPreference = 'Stop'
$Tools = $PSScriptRoot
$Ace = Join-Path $Tools '.acestep'
# Every download (Python packages, models) stays on the LocalStudio drive, never fills C:.
$env:UV_CACHE_DIR = Join-Path $Tools '.uv-cache'
$env:HF_HOME = Join-Path $Tools '.models'

function Update-Path { $env:Path = [Environment]::GetEnvironmentVariable('Path', 'Machine') + ';' + [Environment]::GetEnvironmentVariable('Path', 'User') + ';' + "$env:USERPROFILE\.local\bin" }
function Test-Cmd($c) { [bool](Get-Command $c -ErrorAction SilentlyContinue) }
function Report($ok, $what) { Write-Host ("[{0}] {1}" -f ($(if ($ok) { 'OK' } else { '--' })), $what) }

$gpu = Test-Cmd 'nvidia-smi'
$nodeOk = (Test-Cmd 'node') -and ([int]((node -v) -replace '^v(\d+).*', '$1') -ge 22)

if ($Check) {
    Report (Test-Cmd 'git') 'git'
    Report $nodeOk 'Node.js 22+'
    Report (Test-Cmd 'ffmpeg') 'ffmpeg'
    Report (Test-Cmd 'uv') 'uv'
    Report $gpu ("GPU NVIDIA" + $(if ($gpu) { ': ' + (nvidia-smi '--query-gpu=name,memory.total' '--format=csv,noheader') } else { ' (absent: voix sur CPU, lente ; pas de musique generee)' }))
    Report (Test-Path (Join-Path $Tools '.venv')) 'outils voix et transcription (tools/.venv)'
    Report (Test-Path (Join-Path $Ace '.venv')) 'musique ACE-Step (tools/.acestep)'
    Report (Test-Path "$env:USERPROFILE\.claude\skills\hyperframes") 'skills HyperFrames'
    exit 0
}

# 1. System tools
$pkgs = @{ git = 'Git.Git'; ffmpeg = 'Gyan.FFmpeg'; uv = 'astral-sh.uv' }
foreach ($c in $pkgs.Keys) {
    if (-not (Test-Cmd $c)) { Write-Host "Installing $c..."; winget install --id $pkgs[$c] -e --silent --accept-package-agreements --accept-source-agreements }
}
if (-not $nodeOk) { Write-Host 'Installing Node.js LTS...'; winget install --id OpenJS.NodeJS.LTS -e --silent --accept-package-agreements --accept-source-agreements }
Update-Path

# 2. Voice + transcription (Qwen3-TTS, Whisper). uv fetches its own Python.
Write-Host 'Installing voice and transcription tools (several GB, first time only)...'
uv sync --project $Tools
if ($LASTEXITCODE) { throw 'uv sync failed' }

# 3. Music (ACE-Step): NVIDIA only, too slow on CPU to be useful.
if ($gpu) {
    if (-not (Test-Path $Ace)) { git clone --depth 1 https://github.com/ACE-Step/ACE-Step-1.5.git $Ace }
    Write-Host 'Installing music generator...'
    uv sync --project $Ace
    if ($LASTEXITCODE) { throw 'ACE-Step install failed' }
} else {
    Write-Host 'No NVIDIA GPU: music will come from free libraries instead of being generated.'
}

# 4. HyperFrames skills (video engine) for this user
npx -y hyperframes skills update
if ($LASTEXITCODE) { throw 'HyperFrames skills install failed' }

Write-Host "`nDone. Status:"
& $PSCommandPath -Check
