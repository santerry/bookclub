#!/bin/bash
# Starts the application with one command. Creates the virtual environment,
# installs Flask and creates the database if they do not exist yet.
cd "$(dirname "$0")" || exit 1
source ./setup_env.sh

if [ ! -f database.db ]; then
    python init_db.py || exit 1
fi

flask run
