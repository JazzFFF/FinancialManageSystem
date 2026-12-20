@echo off
chcp 65001 >nul
set DJANGO_SETTINGS_MODULE=config.settings.development
cd /d "%~dp0..\backend"
pip install -r requirements.txt -q
python manage.py migrate --noinput
echo Starting backend at http://127.0.0.1:8000
start http://127.0.0.1:8000
python manage.py runserver 0.0.0.0:8000
