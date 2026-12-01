# Smart City Portal

## Project Overview

**Smart City Portal** is a desktop-based civic issue and complaint management system that connects citizens with the agencies responsible for local public services.

Citizens can create accounts, submit complaints about issues in their area, and track the progress of their submissions. Agencies can register their service locations, view complaints relevant to those locations, and update complaint statuses. The portal is designed to make civic issue reporting and follow-up more organised, visible, and accessible.

The application is built with Python, Tkinter, and MySQL. Optional SMS notifications are supported through Twilio.

## Problem It Addresses

Citizens may find it difficult to report local civic issues and know whether action is being taken. At the same time, service agencies need a practical way to identify complaints within their service areas and monitor pending work.

The Smart City Portal provides a shared workflow for:

- Recording citizen complaints in a central database.
- Associating complaints with agencies based on registered service locations.
- Tracking complaint progress through clear status updates.
- Notifying relevant users when selected events occur, when SMS integration is configured.

## Key Features

### Citizen Features

- **Citizen registration:** Create an account with a username, password, area/location, and phone number.
- **Secure password storage:** Passwords are hashed using `bcrypt` rather than stored as plain text.
- **Citizen login:** Sign in using registered credentials.
- **Complaint submission:** Submit a description of a civic issue and the location where it occurred.
- **Complaint tracking:** View submitted complaints, their locations, current statuses, and last-updated timestamps.
- **Automatic refresh:** The complaint list refreshes periodically so status changes can appear without manually reopening the portal.

### Agency Features

- **Agency access control:** Access to the agency section is protected by a configurable master password.
- **Agency registration:** Register an agency account, agency name, phone number, and service locations.
- **Service-area management:** Add or remove the locations served by an agency.
- **Location-based complaint matching:** The application checks submitted complaint locations against registered agency service locations.
- **Complaint monitoring:** View complaints associated with the agency's registered locations.
- **Complaint status updates:** Mark complaints as `In Progress` or `Resolved`.
- **New complaint alerts:** The agency interface checks periodically for newly visible complaints and displays an in-app alert.

### Notifications

When Twilio credentials and a sender phone number are configured, the application can send SMS notifications for events such as:

- Citizen account registration.
- Agency account registration.
- A new complaint being assigned to an agency.
- A complaint moving to `In Progress`.
- A complaint being marked `Resolved`.

SMS is optional. The core complaint-management workflow does not require Twilio credentials.

## Application Workflow

1. A citizen registers and signs in to the portal.
2. The citizen submits a complaint with a description and location.
3. The system checks whether an agency has registered that location as part of its service area.
4. If a matching agency is found, the complaint is associated with that agency.
5. The agency views complaints for its registered service locations.
6. The agency updates the complaint status as work progresses.
7. The citizen can view the updated status in their complaint list.

**Location matching note:** The current implementation matches the complaint location against agency service locations using a case-insensitive exact text comparison. Consistent location names are therefore important. It does not currently use GPS coordinates, maps, or fuzzy address matching.

## Technology Stack

| Component | Technology | Purpose |
|---|---|---|
| Programming language | Python | Application logic |
| Desktop interface | Tkinter and ttk | Citizen and agency screens |
| Database | MySQL | User, agency, service-area, and complaint records |
| Database connector | mysql-connector-python | Python-to-MySQL communication |
| Password security | bcrypt | Password hashing and verification |
| Configuration | python-dotenv | Load settings and secrets from environment variables |
| SMS integration | Twilio (optional) | Send SMS notifications |

## Required Components

### Hardware

- A computer capable of running Python and MySQL.
- A network connection if the database or Twilio service is hosted remotely.

No dedicated IoT sensors or additional hardware are required by the current version of this project.

### Software and Services

- Python 3.
- MySQL Server.
- The Python packages listed in [`requirements.txt`](requirements.txt).
- Twilio account credentials and an SMS-enabled Twilio phone number, only if SMS notifications are required.

## Database Design

The application creates the configured MySQL database and its tables automatically when it starts. The database schema is defined once in `backend/database.py`; a separate SQL schema file is not required.

The default database name is `smartcity`.

### Tables

| Table | Purpose | Main information stored |
|---|---|---|
| `users` | Stores citizen and agency login accounts | Username, password hash, role, location, phone number, creation time |
| `agencies` | Stores agency profiles linked to user accounts | User ID, agency name, creation time |
| `agency_locations` | Stores the service areas handled by each agency | Agency ID and service location |
| `complaints` | Stores citizen-reported civic issues | Citizen ID, assigned agency ID, description, location, status, timestamps |

### Complaint Statuses

- `Pending` — complaint has been submitted and is awaiting action.
- `In Progress` — the agency has started working on the complaint.
- `Resolved` — the agency has marked the complaint as resolved.

## Project Structure

```text
SmartCity_Portal/
├── backend/
│   ├── __init__.py
│   ├── database.py       # MySQL connection and database initialization
│   ├── notifications.py  # Optional Twilio SMS notifications
│   └── security.py       # Password hashing and verification
├── frontend/
│   └── main.py           # Tkinter user interface and application workflows
├── .env.example          # Example environment configuration
├── .gitignore            # Excludes local secrets and generated files
├── config.py             # Loads application configuration
├── requirements.txt      # Python dependencies
├── run.py                # Application entry point
└── README.md             # Project documentation
```

## Configuration

The application reads database settings and optional service credentials from environment variables. Keep actual credentials in a local `.env` file and never publish that file.

The main configuration values are:

- `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, `DB_NAME` — MySQL connection settings.
- `AGENCY_MASTER_PASSWORD` — password required to enter the agency section.
- `REFRESH_INTERVAL_MS` — interval used by the interfaces for periodic refresh.
- `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_PHONE` — optional Twilio settings.

The `.env.example` file documents the expected variables and uses placeholders rather than real credentials.

## Security and Data Handling

- User passwords are stored as `bcrypt` hashes.
- Database queries use parameterized statements for user-provided values.
- Database credentials and the agency master password are read from environment variables.
- The `.gitignore` file excludes the local `.env` file and common generated files.

The current project is a prototype-level desktop application. Before using it in a public or production environment, it should receive a security and reliability review. In particular, agency access control, role permissions, input validation, database transaction handling, audit logging, and deployment security should be strengthened and tested.

## Current Scope and Future Improvements

The current version focuses on account registration, complaint submission, location-based agency matching, status tracking, and optional SMS notifications.

Possible future improvements include:

- A web or mobile interface for easier public access.
- GPS-based location selection and map visualisation.
- More flexible location matching and agency assignment.
- Complaint categories, priority levels, images, and supporting documents.
- Agency comments and a full complaint activity history.
- Administrator dashboard and analytics for civic issue trends.
- More detailed role-based access control and audit logs.
- Automated tests, stronger validation, and production deployment support.

## Project Goal

The goal of the Smart City Portal is to provide a simple digital channel between citizens and civic service agencies, helping complaints reach the appropriate service provider and making their progress easier to follow.
