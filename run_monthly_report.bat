@echo off
REM --- Monthly Report Automation Script (30 Days) ---
REM --- Saves the output to a file named based on the run date ---

REM 1. Define the report duration (30 days) and create the output filename
SET DAYS=30
FOR /F "tokens=1-4 delims=/ " %%a IN ('date /t') DO (SET today=%%d%%c%%b)
SET OUTPUT_FILE=filtered_report_M%today%.txt

echo.
echo ==========================================================
echo Starting Monthly WhatsApp Filter (%DAYS% days)...
echo Output will be saved to: %OUTPUT_FILE%
echo ==========================================================
echo.

REM 2. Set the environment encoding for Python (Fixes Unicode errors)
SET PYTHONIOENCODING=utf8

REM 3. Execute the Python script using 30 as the CLI argument and redirect output
python whatsapp_filter.py %DAYS% > %OUTPUT_FILE%

echo.
echo ==========================================================
echo Automation Complete!
echo You can now copy the contents of %OUTPUT_FILE% for synthesis.
echo ==========================================================
pause