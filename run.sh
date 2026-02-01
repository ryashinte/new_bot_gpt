#!/usr/bin/env bash
# Запуск бота (читает .env из текущей папки)
cd "$(dirname "$0")"
exec python3 main.py
