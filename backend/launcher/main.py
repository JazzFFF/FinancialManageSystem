"""
Exe 启动入口：使用 Waitress 启动 Django。
"""
import os
import webbrowser
import threading
import time

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.exe")

def open_browser():
    time.sleep(1.5)
    webbrowser.open("http://127.0.0.1:8000")

if __name__ == "__main__":
    from waitress import serve
    from django.core.wsgi import get_wsgi_application
    application = get_wsgi_application()
    threading.Thread(target=open_browser, daemon=True).start()
    serve(application, host="0.0.0.0", port=8000)
