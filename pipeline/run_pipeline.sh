#!/bin/bash
set -e

PROJECT_DIR="/Users/gujachalatashvili/Desktop/TestProject"
PY="/Library/Developer/CommandLineTools/usr/bin/python3"

"$PY" "$PROJECT_DIR/pipeline/run_pipeline.py" >> "$PROJECT_DIR/logs/pipeline.log" 2>&1

