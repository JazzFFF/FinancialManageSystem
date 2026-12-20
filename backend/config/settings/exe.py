"""
Exe packaging settings - SQLite, local paths, file or Redis session.
"""
import os
from pathlib import Path
from .base import *  # noqa: F401, F403

DEBUG = False
ALLOWED_HOSTS = ["localhost", "127.0.0.1", "[::1]"]

# Exe 使用 SQLite
BASE_DIR = Path(__file__).resolve().parent.parent.parent
db_path = os.environ.get("EXE_DB_PATH", str(BASE_DIR / "db.sqlite3"))

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": db_path,
        "OPTIONS": {"timeout": 20},
    }
}

# Session: 文件或 Redis（若用户本机有 Redis）
SESSION_ENGINE = os.environ.get("SESSION_ENGINE", "django.contrib.sessions.backends.file")
if SESSION_ENGINE == "django.contrib.sessions.backends.file":
    SESSION_FILE_PATH = os.environ.get("SESSION_FILE_PATH", str(BASE_DIR / "session_data"))
    os.makedirs(SESSION_FILE_PATH, exist_ok=True)

# 静态与媒体使用本地路径
STATIC_ROOT = BASE_DIR / "staticfiles"
MEDIA_ROOT = BASE_DIR / "media"
os.makedirs(MEDIA_ROOT, exist_ok=True)
