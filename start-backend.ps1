# Quick Start Scripts for Development

Write-Host "Starting AstraInk Backend Server..." -ForegroundColor Cyan

Set-Location backend

# Activate virtual environment
& .\venv\Scripts\Activate.ps1

# Start Flask
python app.py
