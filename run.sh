#!/bin/bash
# launched by launchd (KeepAlive). Listens on 127.0.0.1:$PORT.
cd /opt/services/martinoticias/app
exec ./venv/bin/python app.py
