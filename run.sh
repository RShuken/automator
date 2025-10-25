#!/bin/bash
# Automator Launcher Script

# Activate virtual environment
source venv/bin/activate

# Run the application
python -m src.main

# Deactivate when done
deactivate
