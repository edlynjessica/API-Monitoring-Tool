# API Monitoring Tool

A backend-driven API monitoring application that tracks endpoint availability, HTTP status codes, and response times, with user authentication and a Streamlit dashboard.

<p align="center">
  <a href="https://api-monitoring-tool-edlynjessica.streamlit.app/">
    <strong>Live Dashboard</strong>
  </a>
  &nbsp; | &nbsp;
  <a href="https://api-monitoring-tool-hkcv.onrender.com/docs">
    <strong>API Documentation (Swagger)</strong>
  </a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.13-blue?logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi&logoColor=white" />
  <img src="https://img.shields.io/badge/PostgreSQL-Database-4169E1?logo=postgresql&logoColor=white" />
  <img src="https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?logo=streamlit&logoColor=white" />
  <img src="https://img.shields.io/badge/Authentication-JWT-orange" />
  <img src="https://img.shields.io/badge/Testing-Pytest-blue" />
</p>

---

## Overview

The **API Monitoring Tool** is an application designed to monitor registered API endpoints, execute health checks, and maintain a history of monitoring results.

Users can create accounts, securely log in, register their own API endpoints, and manually trigger health checks. The application records response times, HTTP status codes, and success or failure states.

The backend is built using FastAPI and PostgreSQL, while a Streamlit dashboard provides an interface for managing endpoints and viewing monitoring results.

The project follows a layered architecture, separating routes, schemas, services, repositories, and database models.

The application is deployed using Render, Neon PostgreSQL, and Streamlit Community Cloud.

## Live Deployment

| Component | Platform | Link |
|---|---|---|
| Dashboard | Streamlit Community Cloud | [Open Dashboard](https://api-monitoring-tool-edlynjessica.streamlit.app/) |
| Backend API | Render | [Open API](https://api-monitoring-tool-hkcv.onrender.com) |
| API Documentation | FastAPI Swagger UI | [Explore API](https://api-monitoring-tool-hkcv.onrender.com/docs) |
| Database | Neon PostgreSQL | Cloud-hosted |

## Features

### Authentication & Security
- User registration and login
- Password hashing using bcrypt
- JWT-based authentication
- Token expiration (30 minutes by default)
- Protected API endpoints
- User-specific endpoint ownership
- Isolation of endpoint and monitoring data between users

### API Monitoring
- Register and manage API endpoints
- Retrieve registered endpoints
- Trigger manual HTTP health checks
- Measure API response times
- Capture HTTP status codes
- Identify successful and failed requests
- Handle connection failures and request timeouts
- Store monitoring results in PostgreSQL
- Retrieve historical check records

### Dashboard
- User authentication through the Streamlit interface
- Overview of monitored endpoints
- Total checks and success-rate metrics
- Average response-time metrics
- Manual endpoint health checks
- Endpoint registration and deletion
- Monitoring history and response-time charts
- Dark and light themes

## Technology Stack

| Category | Technology |
|---|---|
| Language | Python |
| Backend Framework | FastAPI |
| Frontend | Streamlit |
| Database | PostgreSQL |
| Cloud Database | Neon |
| Backend Hosting | Render |
| Dashboard Hosting | Streamlit Community Cloud |
| ORM | SQLAlchemy |
| Database Driver | Psycopg 3 |
| HTTP Client | HTTPX |
| Authentication | JWT (PyJWT) |
| Password Hashing | bcrypt |
| Validation | Pydantic |
| Configuration | python-dotenv |
| Data Processing | Pandas |
| Visualization | Plotly |
| Testing | Pytest, Postman |
| Version Control | Git, GitHub |

## Architecture

The application follows a layered backend architecture.

```text
              Streamlit Dashboard / Postman
                         |
                         v
                    FastAPI Routes
                         |
               +---------+---------+
               |                   |
               v                   v
            Schemas            Dependencies
               |                   |
               v                   v
            Services          Authentication
               |              (JWT Validation)
               |
               v
           Repositories
               |
               v
           SQLAlchemy
               |
               v
           PostgreSQL
```

The monitoring service uses HTTPX to send requests to registered external APIs and records the results through the repository layer.

[![Architecture diagram of edlynjessica/api-monitoring-tool](https://gitdiagram.com/edlynjessica/api-monitoring-tool/diagram.png)](https://gitdiagram.com/edlynjessica/api-monitoring-tool?utm_source=readme&utm_medium=picture)

### Deployment Architecture

```text
        User
         |
         v
  Streamlit Community Cloud
       (Dashboard)
         |
         v
      Render
   (FastAPI Backend)
         |
         v
  Neon PostgreSQL
    (Cloud Database)
```

- **Streamlit Community Cloud** hosts the dashboard.
- **Render** hosts the FastAPI backend.
- **Neon** provides the cloud PostgreSQL database.

The dashboard communicates with the deployed backend through HTTP requests. The backend handles authentication, endpoint management, monitoring checks, and database operations.

## Project Structure

```text
API-Monitoring-Tool/
│
├── src/
│   ├── main.py
│   ├── database.py
│   ├── dependencies.py
│
│   ├── models/
│   │   ├── user.py
│   │   ├── endpoint.py
│   │   └── check.py
│
│   ├── schemas/
│   │   ├── user.py
│   │   ├── token.py
│   │   ├── endpoint.py
│   │   └── check.py
│
│   ├── routes/
│   │   ├── auth.py
│   │   ├── endpoints.py
│   │   └── checks.py
│
│   ├── repositories/
│   │   ├── user_repository.py
│   │   ├── endpoint_repository.py
│   │   └── check_repository.py
│
│   └── services/
│       ├── auth_service.py
│       ├── token_service.py
│       └── monitoring_service.py
│
├── frontend/
│   └── app.py
│
├── tests/
│   ├── conftest.py
│   ├── test_models.py
│   ├── test_endpoint_repository.py
│   ├── test_check_repository.py
│   └── test_monitoring_service.py
│
├── .gitignore
├── requirements.txt
└── README.md
```

## Authentication

The application uses JWT-based authentication.

### Registration

1. A user submits their name, email, and password.
2. The application checks whether the email is already registered.
3. The password is hashed using bcrypt.
4. The user details and password hash are stored in PostgreSQL.

Passwords are never stored as plain text.

### Login

1. The user submits their email and password.
2. The application retrieves the corresponding user.
3. bcrypt verifies the submitted password against the stored hash.
4. If valid, a JWT access token is generated.
5. The token is returned to the client.

### Protected Routes

Protected endpoints require a valid JWT access token in the Authorization header.

```http
Authorization: Bearer <access_token>
```

The application validates the token, extracts the user ID, and retrieves the authenticated user.

Access tokens expire after 30 minutes by default.

## API Endpoints

### Production Base URL

```text
https://api-monitoring-tool-hkcv.onrender.com
```

### Authentication

| Method | Endpoint | Description | Access |
|---|---|---|---|
| POST | `/auth/register` | Register a new user | Public |
| POST | `/auth/login` | Authenticate and obtain JWT | Public |
| GET | `/auth/me` | Retrieve authenticated user details | Protected |

### Endpoint Management

| Method | Endpoint | Description |
|---|---|---|
| POST | `/endpoints/` | Register an endpoint |
| GET | `/endpoints/` | Retrieve the user's endpoints |
| GET | `/endpoints/{endpoint_id}` | Retrieve a specific endpoint |
| DELETE | `/endpoints/{endpoint_id}` | Delete an endpoint |

### Monitoring Checks

| Method | Endpoint | Description |
|---|---|---|
| POST | `/endpoints/{endpoint_id}/checks` | Trigger a manual health check |
| GET | `/endpoints/{endpoint_id}/checks` | Retrieve check history |
| GET | `/endpoints/{endpoint_id}/checks/{check_id}` | Retrieve a specific check |

All endpoint management and monitoring routes require authentication.

Interactive API documentation is available through [Swagger UI](https://api-monitoring-tool-hkcv.onrender.com/docs).

For local development, the backend base URL is `http://127.0.0.1:8000`.

## Database Design

The application uses PostgreSQL with three main tables.

### Users

Stores registered user information.

| Column | Description |
|---|---|
| id | Primary key |
| name | User name |
| email | Unique email address |
| password_hash | Bcrypt password hash |

### Endpoints

Stores API endpoints registered by users.

| Column | Description |
|---|---|
| id | Primary key |
| user_id | Foreign key referencing users |
| name | Endpoint name |
| url | API endpoint URL |

### Checks

Stores individual monitoring results.

| Column | Description |
|---|---|
| id | Primary key |
| endpoint_id | Foreign key referencing endpoints |
| status_code | HTTP response status code |
| response_time_ms | Response time in milliseconds |
| success | Indicates whether the check succeeded |
| checked_at | Timestamp of the check |

### Relationships

```text
Users (1) ───────── (*) Endpoints
                            |
                            |
                            v
                        Checks (*)
```

A user can register multiple endpoints, and each endpoint can have multiple monitoring records.

## Getting Started

### Prerequisites

- Python 3.13+
- PostgreSQL
- Git

### 1. Clone the repository

```bash
git clone https://github.com/edlynjessica/API-Monitoring-Tool.git

cd API-Monitoring-Tool
```

### 2. Create a virtual environment

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root.

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=api_monitoring
DB_USER=postgres
DB_PASSWORD=your_postgres_password

JWT_SECRET_KEY=your_secure_secret_key
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

Create the PostgreSQL database and required tables before starting the application.

The local database setup uses the individual `DB_*` environment variables shown above.

**Security:** Never commit `.env` or expose database credentials and JWT secrets.

### 5. Start the FastAPI backend

```bash
python -m uvicorn src.main:app --reload
```

Backend:

```text
http://127.0.0.1:8000
```

Swagger documentation:

```text
http://127.0.0.1:8000/docs
```

### 6. Start the Streamlit dashboard

Open a second terminal, activate the virtual environment, and run:

```bash
streamlit run frontend/app.py
```

The dashboard will be available at:

```text
http://localhost:8501
```

## Testing

The project uses Pytest for automated testing of backend components.

Run the test suite:

```bash
python -m pytest -v
```

API functionality can also be tested manually using Postman or the FastAPI Swagger interface.

## Project Goals

- Apply backend engineering principles through a practical application.
- Build REST APIs using FastAPI.
- Understand relational database design and ORM integration.
- Implement secure authentication and authorization.
- Develop reliable HTTP monitoring and error handling.
- Build modular, testable, and maintainable systems.
- Explore cloud deployment and production backend practices.

---

<p align="center">
  Built with Python, FastAPI, Streamlit, and PostgreSQL.
</p>
