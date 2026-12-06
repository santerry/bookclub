#!/bin/bash
# Runs the automated tests in test_app.py. The tests use a temporary
# database, so the application's own database.db is not changed.
cd "$(dirname "$0")" || exit 1
source ./setup_env.sh

python -m unittest -v
