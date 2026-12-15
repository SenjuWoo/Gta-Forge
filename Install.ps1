[CmdletBinding()]
param(
  [switch]$SkipTests,
  [switch]$DryRun,
  [switch]$NoAgentIntegration
)
$ErrorActionPreference = 'Stop'
$root = $PSScriptRoot
if (-not $root) { $root = (Get-Location).Path }
$home_ = Join-Path $env:LOCALAPPDATA 'GTAForge'
$binDir = Join-Path $home_ 'bin'
$launcher = Join-Path $binDir 'gtaforge.cmd'
$skillSrc = Join-Path $root 'skills\gta-forge'
$skillTargets = @(
  (Join-Path $env:USERPROFILE '.claude\skills'),
  (Join-Path $env:USERPROFILE '.agents\skills')
) | Where-Object { Test-Path $_ }

Write-Host '== GTA Forge install =='
Write-Host "root: $root"

$py = Get-Command python -ErrorAction SilentlyContinue
if (-not $py) { throw 'python not found on PATH (3.10+)' }
# Build the venv from the base interpreter, never from whichever venv's python is first on PATH.
# Outer double, inner single quotes: Windows PowerShell 5.1 strips inner double quotes from native
# arguments, which turned "_base_executable" into a bare name (NameError) in 1.3.0.
$probe = & $py.Source -c "import sys; print(getattr(sys, '_base_executable', sys.executable))"
if ($LASTEXITCODE -ne 0 -or -not $probe) { throw "base interpreter probe failed with $($py.Source) (exit $LASTEXITCODE)" }
$basePy = ([string]$probe).Trim()
if (-not (Test-Path -LiteralPath $basePy)) { $basePy = $py.Source }
Write-Host "base python: $basePy"

if ($DryRun) {
  Write-Host 'Dry run: nothing will be changed.'
  Write-Host "  venv:     $root\.venv (from the base python, pip install -e this folder)"
  Write-Host "  launcher: $launcher (added to the user PATH)"
  if (-not $NoAgentIntegration) { foreach ($t in $skillTargets) { Write-Host "  agent skill: $t\gta-forge" } }
  return
}

& $basePy -m venv (Join-Path $root '.venv')
$venvPy = Join-Path $root '.venv\Scripts\python.exe'
& $venvPy -m pip install --quiet --upgrade pip
& $venvPy -m pip install --quiet -e $root
if (-not $SkipTests) {
  & $venvPy (Join-Path $root 'tests\run_tests.py')
  if ($LASTEXITCODE -ne 0) { throw 'tests failed' }
}
New-Item -ItemType Directory -Force -Path $binDir | Out-Null
# Delegate to the checkout's launcher. No parenthesized block: %ERRORLEVEL% inside one is expanded
# before the command runs, which made every exit code 0 before 1.0.0.
$launcherText = @"
@echo off
call "$root\gtaforge.cmd" %*
exit /b %ERRORLEVEL%
"@
[IO.File]::WriteAllText($launcher, $launcherText.Replace("`n", "`r`n"), [Text.Encoding]::ASCII)
$userPath = [Environment]::GetEnvironmentVariable('Path', 'User')
if ($userPath -notlike "*$binDir*") {
  [Environment]::SetEnvironmentVariable('Path', ($userPath.TrimEnd(';') + ';' + $binDir), 'User')
  Write-Host "added $binDir to the user PATH (restart the shell)"
}
if (-not $NoAgentIntegration) {
  foreach ($t in $skillTargets) {
    $dst = Join-Path $t 'gta-forge'
    if (Test-Path $dst) {
      # back up the installed copy, then replace it (copying a folder onto an existing one nests it)
      $bak = Join-Path $env:TEMP ('gtaforge-skill-backup-' + (Get-Date -Format 'yyyyMMdd-HHmmss'))
      Copy-Item -Recurse -Force $dst $bak
      Remove-Item -Recurse -Force $dst
    }
    New-Item -ItemType Directory -Force -Path $dst | Out-Null
    Copy-Item -Recurse -Force (Join-Path $skillSrc '*') $dst
    Write-Host "skill installed: $dst"
  }
}
Write-Host 'done. Open a new shell, then: gtaforge doctor'