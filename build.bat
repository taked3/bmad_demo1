@echo off
setlocal enabledelayedexpansion
echo =========================================
echo  AsztalosApp - PyInstaller Build Szkript
echo =========================================
echo.

REM Virtualis kornyezet ellenorzese
if not exist ".venv\Scripts\python.exe" (
    echo HIBA: .venv\Scripts\python.exe nem talalhato.
    echo Kerlek futtasd: python -m venv .venv
    echo Majd: .venv\Scripts\pip install -r asztalos_app\requirements.txt
    exit /b 1
)

REM PyInstaller ellenorzese
if not exist ".venv\Scripts\pyinstaller.exe" (
    echo HIBA: PyInstaller nem talalhato a .venv-ben.
    echo Kerlek futtasd: .venv\Scripts\pip install pyinstaller
    exit /b 1
)

REM NiceGUI csomag eleres utjanak dinamikus felderitese (idezojel-biztos megoldas)
.venv\Scripts\python.exe -c "import nicegui, os; print(os.path.dirname(nicegui.__file__))" > "%TEMP%\nicegui_path.tmp" 2>nul
if %errorlevel% neq 0 (
    echo HIBA: NiceGUI csomag nem talalhato a .venv-ben.
    echo Kerlek futtasd: .venv\Scripts\pip install nicegui
    exit /b 1
)
set /p NICEGUI_PATH=< "%TEMP%\nicegui_path.tmp"
del "%TEMP%\nicegui_path.tmp" 2>nul
if "!NICEGUI_PATH!"=="" (
    echo HIBA: NiceGUI eleres utja ures.
    exit /b 1
)
echo NiceGUI: !NICEGUI_PATH!

REM Regi build kimenetek torlese
if exist "dist\AsztalosApp" (
    echo Regi dist\AsztalosApp torlese...
    rmdir /s /q "dist\AsztalosApp"
)
if exist "AsztalosApp.spec" del /q "AsztalosApp.spec"

echo.
echo Build indul (--onedir mod)...
echo.

".venv\Scripts\pyinstaller.exe" ^
    --onedir ^
    --name AsztalosApp ^
    --add-data "!NICEGUI_PATH!;nicegui" ^
    --hidden-import nicegui ^
    --hidden-import nicegui.elements ^
    --hidden-import nicegui.page ^
    --hidden-import sqlalchemy.dialects.sqlite ^
    --collect-all nicegui ^
    --noconfirm ^
    asztalos_app\main.py

if %errorlevel% neq 0 (
    echo.
    echo BUILD SIKERTELEN. Ellenorizd a hibauzeneteket fentebb.
    exit /b %errorlevel%
)

echo.
echo =========================================
echo  BUILD SIKERES!
echo  Kimenet: dist\AsztalosApp\AsztalosApp.exe
echo =========================================
echo.
echo Inditas: dist\AsztalosApp\AsztalosApp.exe
echo Az asztalos.db a .exe melletti mappaban jon letre.
echo.
endlocal
