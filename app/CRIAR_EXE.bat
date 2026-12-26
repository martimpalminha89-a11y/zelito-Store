@echo off
cd /d "%~dp0"
py -m pip install -r requirements.txt
py -m PyInstaller --noconfirm --onefile --windowed --name ZulitoStore zulito.py
if exist dist\ZulitoStore.exe copy /y dist\ZulitoStore.exe ..\site\
pause
