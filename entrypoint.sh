#!/bin/bash
# Docker entrypoint script

set -e

# Add app to Python path
export PYTHONPATH="/app:$PYTHONPATH"

echo "Starting DomainSearchAI with PYTHONPATH=$PYTHONPATH"

# Run the application
exec python -c "import sys; sys.path.insert(0, '/app'); import uvicorn; uvicorn.run('app.main:app', host='0.0.0.0', port=8000)"
