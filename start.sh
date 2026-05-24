#!/bin/bash
# Development startup script

# Set PYTHONPATH
export PYTHONPATH="/app:$PYTHONPATH"

# Run the application
exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
