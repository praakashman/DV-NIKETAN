#!/usr/bin/env bash
# Render.com build script
set -euo pipefail
pip install -r requirements.txt
python manage.py collectstatic --noinput
python manage.py migrate --noinput
