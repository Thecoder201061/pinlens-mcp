@echo off
cd /d "%~dp0"
uv run --no-config --no-project --python 3.12 --with . python setup_pinlens.py --ui-local
pause
