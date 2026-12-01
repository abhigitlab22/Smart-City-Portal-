# Smart City Portal

A Python desktop application built with Tkinter/ttkbootstrap and MySQL. It follows the workflows and database structure in the **Smart City Portal Project Report**, including citizen and agency registration, OTP verification, password recovery, request tracking, agency assignment, status updates, comments, location lookup, and periodic refresh.

## Important: this is a desktop app

This is the actual Python/Tkinter application, not a browser-only mock-up. GitHub stores the source code; GitHub Pages cannot run Tkinter desktop applications. Run it on Windows/macOS/Linux with Python and MySQL installed.

## Features

### Citizen
- Register with username, strong password, 10-digit phone number and location.
- Phone OTP verification (demo popup by default; optional Twilio SMS).
- Login and OTP-based forgotten-password reset.
- Submit service requests; location can be typed or best-effort detected.
- View request status, assigned agency, comments and timestamps.

### Agency
- Registration protected by an agency master password.
- OTP verification, login and forgotten-password reset.
- Define service-location keywords during registration.
- Filter incoming requests by status and location.
- Assign requests, mark In Progress / Resolved, and add citizen-visible comments.
- Periodic refresh and notification popups for new matching requests.

## Requirements
- Python 3.10+
- MySQL Server 8.x (running locally or reachable over the network)
- Windows users: Tkinter is included with standard python.org installations.

## Setup in VS Code (Windows)

1. Install and start MySQL Server.
2. Open this folder in VS Code.
3. Create a virtual environment:

   ```powershell
   py -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

4. Install packages:

   ```powershell
   python -m pip install -r requirements.txt
   ```

5. Copy `.env.example` to `.env` and enter your own MySQL settings. Set a private `AGENCY_MASTER_PASSWORD`.
6. Keep `DEMO_MODE=true` for local testing. The app displays OTPs in a popup so you can test without Twilio.
7. Run:

   ```powershell
   python run.py
   ```

The app creates the `smartcity` database and the three tables automatically if they do not already exist. It does not drop or overwrite existing tables.

## Optional real SMS with Twilio

Only after configuring and testing demo mode:
- Set `DEMO_MODE=false`.
- Fill in `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, and `TWILIO_PHONE` in your private `.env`.
- Ensure the destination phone number is valid for your Twilio account.

Never commit `.env` or publish credentials. Rotate any credentials that have ever been committed publicly.

## Database schema

The single schema definition is in `backend/database.py` and matches the report:
- `citizens`
- `agencies`
- `service_requests`

No separate SQL folder or duplicated schema file is required.

## GitHub

```bash
git init
git add .
git commit -m "Add Smart City Portal desktop application"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git
git push -u origin main
```

Before pushing, verify that `.env` is not staged:

```bash
git status
```

## Notes / limitations

- Location detection is best-effort and depends on the geocoder service/network; it falls back to a Bangalore label if lookup fails.
- OTP is simulated while `DEMO_MODE=true`. This makes the complete registration and password-reset flows testable without paid SMS.
- The app requires a working MySQL server. It is not a hosted multi-user web service.
