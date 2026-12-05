# Healthcare Backend

A REST API for managing patients, doctors and the doctors assigned to each patient. Built with Django, Django REST Framework, PostgreSQL and JWT authentication (`djangorestframework-simplejwt`).

## Setup

Requires Python 3.12+ and PostgreSQL.

```bash
git clone <repo-url> && cd healthcare-backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt

createdb healthcare_backend
cp .env.example .env          # then set SECRET_KEY and DATABASE_URL
python manage.py migrate
python manage.py runserver
```

Run the tests:

```bash
python manage.py test
```

## Environment variables

All settings that change between machines are read from `.env` (via `django-environ`). Only `.env.example` is committed.

| Variable | Required | Example | Notes |
|---|---|---|---|
| `SECRET_KEY` | yes | `long-random-string` | Django secret key |
| `DATABASE_URL` | yes | `postgres://user:pass@localhost:5432/healthcare_backend` | Any PostgreSQL URL |
| `DEBUG` | no | `True` | Defaults to `False` |
| `ALLOWED_HOSTS` | no | `localhost,127.0.0.1` | Comma separated |
| `JWT_ACCESS_MINUTES` | no | `60` | Access token lifetime |
| `JWT_REFRESH_DAYS` | no | `7` | Refresh token lifetime |

## Project structure

```
config/      settings, root URLs, JSON exception handler, shared phone validator
accounts/    custom User model (email login), register endpoint, auth tests
patients/    Patient and PatientDoctor (mapping) models, views, isolation tests
doctors/     Doctor model and views
postman_collection.json
```

## API

Every endpoint except register, login and token refresh needs the header `Authorization: Bearer <access token>`.

### Auth

| Method | URL | Body |
|---|---|---|
| POST | `/api/auth/register/` | `{"name", "email", "password"}` |
| POST | `/api/auth/login/` | `{"email", "password"}` → `{"access", "refresh"}` |
| POST | `/api/auth/token/refresh/` | `{"refresh"}` → `{"access"}` |

```bash
curl -X POST localhost:8000/api/auth/register/ -H "Content-Type: application/json" \
  -d '{"name": "Asha Menon", "email": "asha@example.com", "password": "Str0ng!pass"}'
# 201 {"id": 1, "name": "Asha Menon", "email": "asha@example.com"}

curl -X POST localhost:8000/api/auth/login/ -H "Content-Type: application/json" \
  -d '{"email": "asha@example.com", "password": "Str0ng!pass"}'
# 200 {"refresh": "eyJ...", "access": "eyJ..."}
```

### Patients

Each user only sees and manages the patients they created.

| Method | URL | Description |
|---|---|---|
| POST | `/api/patients/` | Add a patient |
| GET | `/api/patients/` | List your patients |
| GET | `/api/patients/<id>/` | Patient details |
| PUT | `/api/patients/<id>/` | Update a patient |
| DELETE | `/api/patients/<id>/` | Delete a patient (also removes their mappings) |

```bash
curl -X POST localhost:8000/api/patients/ -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"name": "Ravi Kumar", "date_of_birth": "1990-05-01", "gender": "M", "phone": "+919876543210",
       "email": "ravi@example.com", "address": "MG Road, Kochi", "medical_history": "Hypertension"}'
# 201 {"id": 1, "name": "Ravi Kumar", "date_of_birth": "1990-05-01", "age": 36, "gender": "M", ...}
```

Fields: `name`, `date_of_birth` (YYYY-MM-DD), `gender` (`M`, `F` or `O`) and `phone` are required. `email`, `address` and `medical_history` are optional. `age` is computed from the date of birth.

### Doctors

Any logged-in user can list and view all doctors. Only the user who added a doctor can update or delete them.

| Method | URL | Description |
|---|---|---|
| POST | `/api/doctors/` | Add a doctor |
| GET | `/api/doctors/` | List all doctors |
| GET | `/api/doctors/<id>/` | Doctor details |
| PUT | `/api/doctors/<id>/` | Update a doctor (creator only) |
| DELETE | `/api/doctors/<id>/` | Delete a doctor (creator only) |

```bash
curl -X POST localhost:8000/api/doctors/ -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"name": "Meera Nair", "specialization": "Cardiology", "email": "meera@clinic.in", "phone": "9876543210", "experience_years": 12}'
```

Fields: `name`, `specialization`, `email` (unique) and `phone` are required. `experience_years` defaults to 0.

### Patient-doctor mappings

| Method | URL | Description |
|---|---|---|
| POST | `/api/mappings/` | Assign a doctor to a patient: `{"patient": 1, "doctor": 1}` |
| GET | `/api/mappings/` | List all mappings for your patients |
| GET | `/api/mappings/<patient_id>/` | List the doctors assigned to one patient |
| DELETE | `/api/mappings/<mapping_id>/` | Remove a mapping |

```bash
curl -X POST localhost:8000/api/mappings/ -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"patient": 1, "doctor": 1}'
# 201 {"id": 1, "patient": 1, "patient_name": "Ravi Kumar", "doctor": 1, "doctor_detail": {...}, "created_at": "..."}
```

## Design choices

- **Login with email.** A custom `User` model (created before the first migration) drops `username` and uses a unique `email` plus a `name` field. Emails are stored in lowercase, so `Asha@Example.com` and `asha@example.com` are the same account.
- **Patient privacy.** Patient queries are always filtered to `created_by = request.user`. Another user's patient returns `404`, not `403`, so its existence is not revealed.
- **Shared doctors.** Doctors are a shared directory, so every user can read them, but only the creator can edit or delete one (`403` otherwise).
- **Mappings.** You can only assign doctors to your own patients; another user's patient id gets the same `400` as an id that doesn't exist. A patient-doctor pair can be assigned only once: there is a database unique constraint, and the API returns a clear `400`.
- **The `/api/mappings/<id>/` URL has two meanings.** As specified, `GET` reads the id as a **patient id**, and `DELETE` reads it as a **mapping id**. Both methods are handled in one view that documents this. If the URL could change, `GET /api/patients/<id>/doctors/` would make the GET unambiguous.
- **Errors are always JSON.** Validation errors (bad email, a date of birth in the future, a phone number that isn't 10-15 digits, a weak password, malformed JSON) return `400` with the failing fields. Database integrity errors also become `400`. Unexpected errors are logged and return a JSON `500` instead of an HTML page.

## Postman

Import `postman_collection.json`. Run **Register**, then **Login**: Login saves the access token to the collection, and every other request uses it. Creating a patient, a doctor or a mapping saves its id, so the requests that follow work without editing them. To test against a deployed instance, change the `base_url` variable.

## Deploy (Render + Neon)

1. Create a Neon Postgres database and copy its connection string.
2. On Render, create a new Blueprint from this repo (`render.yaml`) and set `DATABASE_URL` to the Neon string.
3. Every deploy runs `build.sh`, which installs the dependencies and runs the migrations.
