# Healthcare Backend REST API

A production-ready, modular RESTful backend for managing users, patients, doctors, and patient-doctor assignments built with **Django**, **Django REST Framework**, **SimpleJWT**, and **PostgreSQL**.

## Architecture & Folder Structure

```text
Hospital/
├── config/                     # Project configuration (settings, root URLs, ASGI/WSGI)
├── core/                       # Shared base models, custom exception handler, permissions, validators
├── accounts/                   # Custom User model (email login), registration & JWT auth APIs
├── patients/                   # Patient model & owner-scoped CRUD APIs
├── doctors/                    # Doctor model & authenticated CRUD APIs
├── mappings/                   # PatientDoctorMapping model & assignment APIs
├── postman/                    # Importable Postman v2.1 collection
├── .env.example                # Environment variable template
├── docker-compose.yml          # Optional PostgreSQL 16 Docker setup
├── manage.py
└── requirements.txt
```

## Setup & Installation

### 1. Create Virtual Environment & Install Dependencies
```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 2. Configure Environment Variables
Copy `.env.example` to `.env` and set your secrets and PostgreSQL credentials:
```powershell
Copy-Item .env.example .env
```

Required variables in `.env`:
- `DJANGO_SECRET_KEY`
- `DJANGO_DEBUG`
- `DJANGO_ALLOWED_HOSTS`
- `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`
- `JWT_ACCESS_TOKEN_LIFETIME_MINUTES`, `JWT_REFRESH_TOKEN_LIFETIME_DAYS`

### 3. Start PostgreSQL & Run Migrations
Using Docker (optional):
```powershell
docker compose up -d
```
Or ensure a local PostgreSQL server is running with the database/user matching `.env`, then apply migrations:
```powershell
.\.venv\Scripts\python.exe manage.py migrate
```

### 4. Start the Development Server
```powershell
.\.venv\Scripts\python.exe manage.py runserver
```

## API Endpoints

### Authentication
| Method | Endpoint | Auth | Description |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/auth/register/` | Public | Register a new user (`name`, `email`, `password`) |
| `POST` | `/api/auth/login/` | Public | Log in with `email` and `password`, returns JWT tokens |
| `POST` | `/api/auth/token/refresh/` | Public | Obtain a new access token using a refresh token |
| `GET` | `/api/auth/me/` | Bearer JWT | Retrieve authenticated user profile |

### Patients
| Method | Endpoint | Auth | Description |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/patients/` | Bearer JWT | Create a new patient record |
| `GET` | `/api/patients/` | Bearer JWT | Retrieve all patients created by the authenticated user |
| `GET` | `/api/patients/<id>/` | Bearer JWT (Owner) | Retrieve a specific patient |
| `PUT` / `PATCH` | `/api/patients/<id>/` | Bearer JWT (Owner) | Update a specific patient |
| `DELETE` | `/api/patients/<id>/` | Bearer JWT (Owner) | Delete a specific patient |

### Doctors
| Method | Endpoint | Auth | Description |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/doctors/` | Bearer JWT | Add a new doctor record |
| `GET` | `/api/doctors/` | Bearer JWT | Retrieve all doctors |
| `GET` | `/api/doctors/<id>/` | Bearer JWT | Retrieve a specific doctor |
| `PUT` / `PATCH` | `/api/doctors/<id>/` | Bearer JWT | Update a doctor record |
| `DELETE` | `/api/doctors/<id>/` | Bearer JWT | Delete a doctor record |

### Patient-Doctor Mappings
| Method | Endpoint | Auth | Description |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/mappings/` | Bearer JWT (Patient Owner) | Assign a doctor to a patient |
| `GET` | `/api/mappings/` | Bearer JWT | Retrieve all mappings for the user's patients |
| `GET` | `/api/mappings/<patient_id>/` | Bearer JWT (Patient Owner) | Get all doctors assigned to a specific patient |
| `DELETE` | `/api/mappings/<id>/` | Bearer JWT (Patient Owner) | Remove a doctor from a patient by mapping ID |

## Testing

### Automated Test Suite
```powershell
.\.venv\Scripts\python.exe manage.py test
```

### Postman Collection
Import `postman/Healthcare_API.postman_collection.json` into Postman. The **Register User** and **Login User** requests automatically save `access_token`, and create requests automatically save `patient_id`, `doctor_id`, and `mapping_id` into collection variables.
