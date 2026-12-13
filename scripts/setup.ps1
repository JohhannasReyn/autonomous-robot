# Creates the virtual environment, installs the libraries and connects Webots to them.
# Run from anywhere:  powershell -ExecutionPolicy Bypass -File scripts\setup.ps1
$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)

function Invoke-Step {
    & $args[0] $args[1..($args.Length - 1)]
    if ($LASTEXITCODE -ne 0) { throw "Failed: $args" }
}

if (-not (Test-Path .venv)) { Invoke-Step py -3.12 -m venv .venv }
$python = '.\.venv\Scripts\python.exe'
Invoke-Step $python -m pip install --upgrade pip
Invoke-Step $python -m pip install -r requirements.txt
Invoke-Step $python scripts\configure_webots.py
Invoke-Step $python scripts\check_environment.py
