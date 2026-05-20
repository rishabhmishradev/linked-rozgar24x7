#!/bin/bash
# Start Streamlit web interface for Resume Builder
# This script ensures proper Python path setup

cd "$(dirname "$0")"
python -m streamlit run app/web_app.py --logger.level=error
