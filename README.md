# Smart Bank Queue Management System

A beginner-friendly Streamlit project for generating bank queue tokens, viewing the live queue, managing service status, and estimating waiting time with a Random Forest model trained on synthetic data.

## Requirements
- Python 3.11.9
- VS Code
- Internet connection for installing packages

## Run in VS Code (Windows PowerShell)

1. Extract this folder and open it in VS Code: **File → Open Folder**.
2. Open Terminal → New Terminal.
3. Create a virtual environment:

   ```powershell
   py -3.11 -m venv .venv
   ```

4. Activate it:

   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

   If PowerShell blocks activation, run:

   ```powershell
   Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
   .\.venv\Scripts\Activate.ps1
   ```

5. Install dependencies:

   ```powershell
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

6. Start the app:

   ```powershell
   streamlit run app.py
   ```

7. Streamlit opens the app in your browser, usually at `http://localhost:8501`.

## Files
- `app.py` — Streamlit user interface and navigation
- `database.py` — SQLite database and ticket table
- `queue_service.py` — token generation and queue operations
- `predictor.py` — synthetic-data ML wait-time model
- `analytics.py` — dashboard metrics
- `requirements.txt` — Python dependencies
- `.env.example` — example environment configuration
- `.gitignore` — files excluded from Git
- `README.md` — setup instructions

## Important project notes
- This is an educational prototype, not a production banking system.
- It uses synthetic/de-identified data. Do not enter real account numbers, balances, passwords, or sensitive customer information.
- There is no staff authentication in this starter version. Add secure authentication and role-based permissions before any real deployment.
- Queue priority is recorded for demonstration; the starter queue is FIFO and does not yet reorder senior-citizen/accessibility tickets.
- The wait-time estimate is illustrative and trained on generated sample data, not real bank service timings.
