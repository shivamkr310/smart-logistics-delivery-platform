# Smart Logistics & Delivery Management Platform

Python/Django REST backend designed for a Python Developer portfolio.

## Python concepts demonstrated
- OOP service classes
- dataclasses
- enums
- custom exceptions
- decorators
- context managers
- generators
- type hints
- repository/service separation
- dependency-friendly business logic
- structured logging
- pytest unit tests

## Stack
Python 3.11, Django, DRF, PostgreSQL, JWT, Redis/Celery-ready, Docker.

## Run
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver

API:
POST /api/auth/register/
POST /api/auth/token/
GET  /api/auth/me/
GET  /api/orders/
POST /api/orders/
POST /api/orders/{id}/assign/
POST /api/orders/{id}/status/
GET  /api/orders/{id}/tracking/
