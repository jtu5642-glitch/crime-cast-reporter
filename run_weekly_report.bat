@echo off
REM --- Weekly Report Automation Script (7 Days) ---
REM --- Saves the output to a file named based on the run date ---

REM 1. Define the report duration (7 days) and create the output filename
SET DAYS=7
REM Use YYYYMMDD format for consistent file naming, calculated from today's date
REM This logic handles different Windows date format locales (d-m-y, m-d-y, etc.)
FOR /F "tokens=1,2,3 delims=/. " %%i IN ('date /t') DO (
SET YY=%%i
SET MM=%%j
SET DD=%%k
)
REM If DD is defined, we use YYMMDD, otherwise, use the calculated format from locale
IF DEFINED DD (SET today=%YY%%MM%%DD%) ELSE (SET today=%MM%%j%%i)

SET OUTPUT_FILE=filtered_report_Weekly_%today%.txt

echo.
echo ==========================================================
echo Starting Weekly WhatsApp Filter (%DAYS% days)...
echo Output will be saved to: %OUTPUT_FILE%
echo ==========================================================
echo.

REM 2. Set the environment encoding for Python (Fixes Unicode errors)
SET PYTHONIOENCODING=utf8

REM 3. Execute the Python script using 7 as the CLI argument and redirect output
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