"""Файл запуска приложения"""

import runpy
import urllib.request

#скрипт убирае из настроек процессора неподдерживаемый SOCKS-прокси виндовс
#основной запуск происходит через этот файл run.py
#который запускает файл gradio_app.py
urllib.request.getproxies = lambda: {}

runpy.run_module("app.ui.gradio_app", run_name="__main__")
