#!/usr/bin/env python
"""Application entry point for Docker."""

import sys
import os

# Add /app to Python path
sys.path.insert(0, '/app')
os.environ['PYTHONPATH'] = '/app'

# Import and run uvicorn
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=False
    )
