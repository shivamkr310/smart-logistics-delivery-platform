# Smart Logistics & Delivery Management Platform

A Django REST Framework backend demonstrating role-based order and delivery workflows. The project focuses on API design, business-rule validation, relational data modelling, transactional updates, and automated unit testing.

## Technology stack

- Python 3.11+
- Django 5.2 and Django REST Framework
- Simple JWT authentication and django-filter
- SQLite for local development
- pytest and pytest-django

PostgreSQL is listed as an available database driver, but the checked-in default configuration uses SQLite. Redis, Celery, Docker, and cloud deployment are not currently configured.

## Features

- Customer, delivery-partner, and admin roles.
- JWT-based authentication.
- Order creation and role-aware order listing.
- Delivery-partner assignment and availability tracking.
- Delivery status transitions enforced by business rules.
- ETA calculation using package weight and priority.
- Tracking-event history for order traceability.
- Filtering, searching, ordering, and paginated API responses.
- Unit tests for ETA calculation, status transitions, and iterable chunking.

## Project structure

```text
accounts/       User model, roles, registration and profile endpoints
api/            API route registration
config/         Django configuration
orders/         Models, serializers, business rules, services and views
tests/          Domain unit tests
```

## Local setup

```bash
git clone https://github.com/shivamkr310/smart-logistics-delivery-platform.git
cd smart-logistics-delivery-platform
python -m venv .venv
```

Activate the environment:

**Windows PowerShell**
```powershell
.venv\Scripts\Activate.ps1
```

**macOS / Linux**
```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Set a local secret key before running:

**Windows PowerShell**
```powershell
$env:DJANGO_SECRET_KEY="replace-with-a-long-random-secret"
$env:DEBUG="True"
```

**macOS / Linux**
```bash
export DJANGO_SECRET_KEY="replace-with-a-long-random-secret"
export DEBUG="True"
```

Run checks, migrations and server:

```bash
python manage.py check
python manage.py migrate
python manage.py runserver
```

Development server: http://127.0.0.1:8000/

## API overview

| Capability | Method | Endpoint |
|---|---|---|
| Register | POST | /api/auth/register/ |
| Obtain JWT token | POST | /api/auth/token/ |
| Current user | GET | /api/auth/me/ |
| List/create orders | GET / POST | /api/orders/ |
| Assign delivery partner | POST | /api/orders/{id}/assign/ |
| Update delivery status | POST | /api/orders/{id}/status/ |
| View tracking history | GET | /api/orders/{id}/tracking/ |

Authenticated endpoints require:

```http
Authorization: Bearer <access_token>
```

Check `api/urls.py` for the exact route registration.

## Run tests

```bash
python -m pytest -q
python manage.py check
```

## Business rules

- Package weight must be greater than zero and no more than 1,000 kg at the API boundary.
- Priority values are 1, 2, or 3.
- Status changes must follow the transition map in `orders/domain.py`.
- ETA is a deterministic demonstration heuristic, not a live routing estimate.
- Public registration cannot create admin accounts.

## Security and production notes

- Set a unique `DJANGO_SECRET_KEY`, `DEBUG=False`, and a restricted `ALLOWED_HOSTS` for deployment.
- The fallback secret key is for local development only and must be replaced before deployment.
- Configure HTTPS, secure cookies, production database credentials, logging, rate limiting, and deployment secrets before exposing the service publicly.
- This is a portfolio demonstration, not a production logistics service.
