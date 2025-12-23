@echo off
REM Monthly telemetry export automation script for Windows
REM This script can be scheduled via Task Scheduler
REM
REM Usage:
REM   run_monthly_export.bat                    - Use default/config month
REM   run_monthly_export.bat --month=2025-11    - Override to November 2025
REM   run_monthly_export.bat --month 2025-11    - Alternative syntax

setlocal enabledelayedexpansion

REM Change to script directory
cd /d "%~dp0"

REM Load environment variables from .env if it exists
if exist .env (
    for /f "usebackq tokens=*" %%a in (".env") do (
        set "line=%%a"
        if not "!line:~0,1!"=="#" (
            set "%%a"
        )
    )
)

REM Parse command-line arguments
set "MONTH_ARG="
:parse_args
if "%~1"=="" goto args_done
set "arg=%~1"
if "!arg:~0,8!"=="--month=" (
    set "MONTH_ARG=!arg:~8!"
) else if "!arg!"=="--month" (
    shift
    set "MONTH_ARG=%~1"
)
shift
goto parse_args
:args_done

REM Build Python command with arguments
set "PYTHON_CMD=python export_telemetry.py"
if not "!MONTH_ARG!"=="" (
    set "PYTHON_CMD=!PYTHON_CMD! --month !MONTH_ARG!"
    echo Using reporting month from command-line: !MONTH_ARG!
) else if not "%REPORTING_MONTH%"=="" (
    echo Using reporting month from environment: %REPORTING_MONTH%
) else (
    echo Using reporting month from config.json
)

REM Run export
echo Starting telemetry export...
!PYTHON_CMD!

if %ERRORLEVEL% EQU 0 (
    echo Export completed successfully!
) else (
    echo Export failed with error code %ERRORLEVEL%
    exit /b %ERRORLEVEL%
)

endlocal

