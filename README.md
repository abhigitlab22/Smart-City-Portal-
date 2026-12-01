# Smart City Portal

A Python/Tkinter desktop application for citizens to submit civic complaints and for agencies to manage, assign, and update those complaints. MySQL stores application data. Optional Twilio integration sends SMS notifications.

## Features

- Citizen registration and login
- Agency registration protected by a master access password
- Agency service-location management
- Citizen complaint submission and status tracking
- Agency complaint monitoring and status updates
- Password hashing with bcrypt
- Optional SMS notifications through Twilio

## Tech stack

- Python 3.10+
- Tkinter / ttk
- MySQL Server
- `mysql-connector-python`
- `bcrypt`
- `python-dotenv`
- `twilio` (optional at runtime)

## Project structure

```text
smartcity-vscode-project/
├── backend/
│   ├── __init__.py
│   ├── database.py       # MySQL connection + single source of schema
│   ├── notifications.py
│   └── security.py
├── frontend/
│   └── main.py
├── .vscode/
│   └── launch.json
├── .env.example          # Safe configuration template; no real secrets
├── .gitignore
├── config.py             # Loads environment variables
├── requirements.txt
├── run.py
└── README.md
```

The database schema is maintained only in `backend/database.py`. At startup,
`run.py` creates the configured MySQL database and its four required tables
(`users`, `agencies`, `agency_locations`, and `complaints`) if they do not
already exist. This is safe to re-run: it does not drop tables or erase records.
There is no separate database directory, SQL schema file, or duplicate initializer.

## Setup (Windows / VS Code)

### 1. Install prerequisites

Install Python 3.10+, MySQL Server, and the Python extension for VS Code.

### 2. Open the project

Extract the ZIP and open the project folder in VS Code.

### 3. Create and activate a virtual environment

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### 5. Configure environment variables

Copy `.env.example` to `.env`:

```powershell
Copy-Item .env.example .env
```

Edit `.env` and enter your own MySQL username/password and agency master
password. Add Twilio credentials only if SMS notifications are required.
Keep `.env` private; it is excluded by `.gitignore`.

### 6. Start MySQL and run the application

Make sure MySQL Server is running, then execute:

```powershell
python run.py
```

On first launch, the app creates the database (default name `smartcity`) and
required tables. Later launches safely check/create missing tables without
deleting existing records.

## Database tables

| Table | Purpose |
|---|---|
| `users` | Citizen and agency login accounts |
| `agencies` | Agency profile linked to its user account |
| `agency_locations` | Locations served by each agency |
| `complaints` | Citizen complaints, agency assignment, and status |

## GitHub publishing checklist

1. Confirm `.env` is not staged or committed.
2. Publish `.env.example` as the configuration template only.
3. Never publish MySQL passwords, agency master passwords, or Twilio tokens.
4. Rotate any credentials that were previously shared or committed.
5. Test with a fresh database before publishing.

## Notes

This is a desktop Tkinter application, not a web application. A running MySQL
server is required. Twilio settings are optional; SMS depends on valid account
credentials and an active Twilio account.
