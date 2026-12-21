@echo off
cd /d "%~dp0"
uv run --no-config --no-project --python 3.12 --with . python -I -m pinroom
pause
