@echo off
echo Launching Chrome with remote debugging enabled...

:: Try default Chrome path
if exist "C:\Program Files\Google\Chrome\Application\chrome.exe" (
    start "" "C:\Program Files\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222
    goto done
)

:: Try alternate path (some machines install here)
if exist "C:\Program Files (x86)\Google\Chrome\Application\chrome.exe" (
    start "" "C:\Program Files (x86)\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222
    goto done
)

:: Try user-level install
if exist "%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe" (
    start "" "%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222
    goto done
)

echo ERROR: Chrome not found! Please check your Chrome installation path.
pause
exit

:done
echo Chrome started on port 9222.
echo You can now open SelectorHub and click Connect.
pause