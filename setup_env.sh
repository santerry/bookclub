#!/bin/bash
# Shared setup for run.sh and test.sh: creates the virtual environment
# (folder venv), activates it and installs Flask if needed.
# Works on Linux, macOS and Windows (Git Bash).

if [ ! -d venv ]; then
    echo "Creating the virtual environment..."
    python3 -m venv venv 2> /dev/null || python -m venv venv || {
        echo "Could not create the virtual environment. Is Python installed?"
        exit 1
    }
fi

if [ -f venv/Scripts/activate ]; then
    source venv/Scripts/activate
else
    source venv/bin/activate
fi

if ! python -c "import flask" 2> /dev/null; then
    echo "Installing Flask..."
    python -m pip install --quiet flask || exit 1
fi
