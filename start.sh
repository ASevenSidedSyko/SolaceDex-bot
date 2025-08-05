#!/bin/bash
python3 web.py & # Start the web server in the background (still fine, gunicorn is not required if this works for you)
python3 main.py # Start the main bot script