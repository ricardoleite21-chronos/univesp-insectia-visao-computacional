@echo off
setlocal
cd /d "%~dp0"
echo InsectIA V2 - laboratorio local privado
if not exist ".venv\Scripts\python.exe" (
    py -3.12 -m venv .venv
    if errorlevel 1 goto erro
)
.venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 goto erro
echo Abra http://127.0.0.1:8000 apos a inicializacao.
echo Pressione Ctrl+C para encerrar.
.venv\Scripts\python.exe app.py
exit /b %errorlevel%
:erro
echo Falha na preparacao. Verifique se o Python 3.12 esta instalado.
pause
exit /b 1
