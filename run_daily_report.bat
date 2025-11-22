@echo off
REM --- Daily Report Automation Script (1 Day) ---
REM --- Saves the output to a file named based on the run date ---

REM 1. Define the report duration (1 day) and create the output filename
SET DAYS=1
REM Use YYYYMMDD format for consistent file naming, calculated from today's date
REM This logic handles different Windows date format locales
FOR /F "tokens=1,2,3 delims=/. " %%i IN ('date /t') DO (
SET YY=%%i
SET MM=%%j
SET DD=%%k
)
IF DEFINED DD (SET today=%YY%%MM%%DD%) ELSE (SET today=%MM%%j%%i)

SET OUTPUT_FILE=filtered_report_Daily_%today%.txt

echo.
echo ==========================================================
echo Starting Daily WhatsApp Filter (%DAYS% day)...
echo Output will be saved to: %OUTPUT_FILE%
echo ==========================================================
echo.

REM 2. Set the environment encoding for Python (Fixes Unicode errors)
SET PYTHONIOENCODING=utf8

REM 3. Execute the Python script using 1 as the CLI argument and redirect output
python whatsapp_filter.py %DAYS% > %OUTPUT_FILE%

REM 4. Check for success (Errorlevel 0 means success)
IF ERRORLEVEL 1 (
echo.
echo ==========================================================
echo !!! ERROR: PYTHON SCRIPT FAILED !!!
echo This means the script encountered an error.
echo Check the terminal output for clues on why the Python script stopped.
echo ==========================================================
) ELSE (
echo.
echo ==========================================================
echo Automation Complete!
echo Success: File "%OUTPUT_FILE%" created.
echo You can now copy the contents of this file for synthesis.
echo ==========================================================
)
pause