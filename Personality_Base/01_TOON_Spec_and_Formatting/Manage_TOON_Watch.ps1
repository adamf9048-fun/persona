<#
.SYNOPSIS
    Background service manager for `toon_tool.py watch` on Windows.
.DESCRIPTION
    Starts, stops, checks status, or installs a logon Windows Scheduled Task for
    `uv run .\01_TOON_Spec_and_Formatting\toon_tool.py watch` without leaving a terminal window open.
.EXAMPLE
    .\01_TOON_Spec_and_Formatting\Manage_TOON_Watch.ps1 -Action start
    .\01_TOON_Spec_and_Formatting\Manage_TOON_Watch.ps1 -Action status
    .\01_TOON_Spec_and_Formatting\Manage_TOON_Watch.ps1 -Action stop
    .\01_TOON_Spec_and_Formatting\Manage_TOON_Watch.ps1 -Action install-task
    .\01_TOON_Spec_and_Formatting\Manage_TOON_Watch.ps1 -Action uninstall-task
#>
param(
    [Parameter(Mandatory = $false)]
    [ValidateSet("start", "stop", "restart", "status", "logs", "install-task", "uninstall-task")]
    [string]$Action = "status",
    [switch]$Silent
)

$ErrorActionPreference = "Stop"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$VaultRoot = Split-Path -Parent $ScriptDir
$BackupDir = Join-Path $VaultRoot ".toon_backups"
$PidFile   = Join-Path $BackupDir "toon_watch.pid"
$LogFile   = Join-Path $BackupDir "toon_watch.log"
$OutLog    = Join-Path $BackupDir "toon_watch_stdout.log"
$ErrLog    = Join-Path $BackupDir "toon_watch_stderr.log"
$TaskName  = "PersonalityBase_TOON_Watch"

if (-not (Test-Path $BackupDir)) {
    New-Item -ItemType Directory -Path $BackupDir -Force | Out-Null
}

function Get-WatchProcess {
    if (Test-Path $PidFile) {
        $rawPid = (Get-Content $PidFile -ErrorAction SilentlyContinue | Select-Object -First 1).Trim()
        if ($rawPid -match '^\d+$') {
            $proc = Get-Process -Id ([int]$rawPid) -ErrorAction SilentlyContinue
            if ($proc) { return $proc }
        }
    }
    # Fallback: match any python/uv process running toon_tool.py watch
    $wmi = Get-CimInstance Win32_Process -ErrorAction SilentlyContinue | Where-Object {
        $_.CommandLine -and $_.CommandLine -like "*toon_tool.py*watch*"
    }
    if ($wmi) {
        $first = $wmi | Select-Object -First 1
        return Get-Process -Id $first.ProcessId -ErrorAction SilentlyContinue
    }
    return $null
}

function Stop-WatchService {
    $stopped = $false
    $wmiProcs = Get-CimInstance Win32_Process -ErrorAction SilentlyContinue | Where-Object {
        $_.CommandLine -and $_.CommandLine -like "*toon_tool.py*watch*"
    }
    foreach ($p in $wmiProcs) {
        Stop-Process -Id $p.ProcessId -Force -ErrorAction SilentlyContinue
        $stopped = $true
    }
    if (Test-Path $PidFile) {
        $rawPid = (Get-Content $PidFile -ErrorAction SilentlyContinue | Select-Object -First 1).Trim()
        if ($rawPid -match '^\d+$') {
            Stop-Process -Id ([int]$rawPid) -Force -ErrorAction SilentlyContinue
            $stopped = $true
        }
        Remove-Item $PidFile -Force -ErrorAction SilentlyContinue
    }
    if (-not $Silent) {
        if ($stopped) { Write-Host "[OK] Stopped background toon_tool.py watch." -ForegroundColor Green }
        else { Write-Host "[INFO] No active toon_tool.py watch process was running." -ForegroundColor Yellow }
    }
}

function Start-WatchService {
    $existing = Get-WatchProcess
    if ($existing) {
        if (-not $Silent) {
            Write-Host "[INFO] toon_tool.py watch is already running (PID=$($existing.Id))." -ForegroundColor Cyan
        }
        return
    }

    $uvCmd = Get-Command uv -ErrorAction SilentlyContinue
    if ($uvCmd) {
        $exe = $uvCmd.Source
        $argList = @("run", "._TOON_Spec_and_Formatting	oon_tool.py", "watch")
    } else {
        $pyCmd = Get-Command python -ErrorAction SilentlyContinue
        if (-not $pyCmd) { throw "Neither 'uv' nor 'python' was found on PATH." }
        $exe = $pyCmd.Source
        $argList = @("._TOON_Spec_and_Formatting	oon_tool.py", "watch")
    }

    $stamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    Add-Content -Path $LogFile -Value "[$stamp] Starting background watch via $exe $($argList -join ' ')"

    $proc = Start-Process -FilePath $exe `
                          -ArgumentList $argList `
                          -WorkingDirectory $VaultRoot `
                          -WindowStyle Hidden `
                          -RedirectStandardOutput $OutLog `
                          -RedirectStandardError $ErrLog `
                          -PassThru

    Set-Content -Path $PidFile -Value $proc.Id -Encoding ASCII
    if (-not $Silent) {
        Write-Host "[OK] Started background toon_tool.py watch (PID=$($proc.Id))." -ForegroundColor Green
        Write-Host "     Logs: $OutLog" -ForegroundColor DarkGray
    }
}

switch ($Action) {
    "start" {
        Start-WatchService
    }
    "stop" {
        Stop-WatchService
    }
    "restart" {
        Stop-WatchService
        Start-Sleep -Milliseconds 500
        Start-WatchService
    }
    "status" {
        $p = Get-WatchProcess
        $task = Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
        if ($p) {
            Write-Host "[RUNNING] toon_tool.py watch is active (PID=$($p.Id), Started=$($p.StartTime))." -ForegroundColor Green
        } else {
            Write-Host "[STOPPED] toon_tool.py watch is not currently running." -ForegroundColor Yellow
        }
        if ($task) {
            Write-Host "[TASK]    Scheduled Task '$TaskName' is installed (State=$($task.State))." -ForegroundColor Cyan
        } else {
            Write-Host "[TASK]    Scheduled Task '$TaskName' is not installed." -ForegroundColor DarkGray
        }
    }
    "logs" {
        if (Test-Path $OutLog) {
            Write-Host "=== Recent toon_watch_stdout.log ===" -ForegroundColor Cyan
            Get-Content $OutLog -Tail 25
        } else {
            Write-Host "[INFO] No stdout log found yet at $OutLog" -ForegroundColor Yellow
        }
        if ((Test-Path $ErrLog) -and ((Get-Item $ErrLog).Length -gt 0)) {
            Write-Host "=== Recent toon_watch_stderr.log ===" -ForegroundColor Red
            Get-Content $ErrLog -Tail 25
        }
    }
    "install-task" {
        $vbsPath = Join-Path $ScriptDir "Launch_TOON_Watch.vbs"
        $taskAction = New-ScheduledTaskAction -Execute "wscript.exe" -Argument "`"$vbsPath`"" -WorkingDirectory $VaultRoot
        $trigger = New-ScheduledTaskTrigger -AtLogOn -User $env:USERNAME
        $settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit (New-TimeSpan -Days 0) -RestartCount 3 -RestartInterval (New-TimeSpan -Minutes 1)
        Register-ScheduledTask -TaskName $TaskName -Action $taskAction -Trigger $trigger -Settings $settings -Description "Silently watches Personality_Base Obsidian vault and auto-compiles/syncs TOON v4.4 personas, directories, and dashboards." -Force | Out-Null
        Write-Host "[OK] Installed logon Scheduled Task '$TaskName'." -ForegroundColor Green
        Start-WatchService
    }
    "uninstall-task" {
        Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false -ErrorAction SilentlyContinue
        Stop-WatchService
        Write-Host "[OK] Removed Scheduled Task '$TaskName' and stopped background watch." -ForegroundColor Green
    }
}
