# Student Management System

A beginner-friendly Flask and SQLite website for managing student records.

## Features

- Register students with personal, department, marks, and attendance details
- Automatically calculate total marks and average
- Show Pass/Fail and Eligible/Not Eligible status
- Search by name or roll number
- Edit and delete student records
- Persistent storage using SQLite
- Responsive dashboard for laptop and mobile

## Run in VS Code on Windows

1. Open this project folder in VS Code.
2. Open the VS Code terminal with **Terminal → New Terminal**.
3. Create a virtual environment:
   ```powershell
   py -m venv .venv
   ```
4. Activate it:
   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```
   If PowerShell blocks scripts, run:
   ```powershell
   Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
   .\.venv\Scripts\Activate.ps1
   ```
5. Install Flask:
   ```powershell
   python -m pip install -r requirements.txt
   ```
6. Start the website:
   ```powershell
   python app.py
   ```
7. Open `http://127.0.0.1:5000` in your browser.

The database is created automatically as `students.db` when the app starts.

## Deploy to Vercel

The project includes `vercel.json` and `requirements.txt` for Vercel deployment.
Deploy the project folder from the Vercel dashboard or with the Vercel CLI.

Vercel serverless functions use `/tmp/students.db`. This database is temporary and
is not persistent across deployments or serverless instances. For permanent student
storage on Vercel, use a hosted SQLite-compatible service or another managed database.

## Status rules

- Pass: average mark is 40% or higher
- Fail: average mark is below 40%
- Eligible: attendance is 65% or higher
- Not Eligible: attendance is below 65%
