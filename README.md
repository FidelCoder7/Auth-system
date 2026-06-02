# 🔐 Auth System — JWT + bcrypt + Google OAuth

A production-ready authentication backend built with JWT, bcrypt, and Google OAuth 2.0

![CI](https://github.com/FidelCoder7/Auth-system/actions/workflows/ci.yml/badge.svg)

## Features
- User registration & login with JWT tokens
- Password hashing with bcrypt
- Access token + refresh token flow
- Token blacklist (logout)
- Google OAuth 2.0 ("Login with Google")
- Protected route examples
- SQLite database with SQLAlchemy ORM
- Full pytest test suite + GitHub Actions CI

## Tech Stack
Python · FastAPI · JWT (python-jose) · bcrypt (passlib) · SQLAlchemy · SQLite · Google OAuth (Authlib)

## Quick Start
```bash
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt
pip install pydantic-settings pydantic[email]
cp .env.example .env         # Fill in your values
uvicorn app.main:app --reload
```

## API Endpoints
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/auth/register` | Create account |
| POST | `/auth/login` | Login, get tokens |
| POST | `/auth/refresh` | New access token |
| POST | `/auth/logout` | Blacklist refresh token |
| GET | `/auth/google` | Start Google OAuth |
| GET | `/auth/google/callback` | OAuth callback |
| GET | `/users/me` | My profile (protected) |
| GET | `/users/dashboard` | Dashboard (protected) |

## Interactive Docs
Visit `http://localhost:8000/docs` after running the server.

## Running Tests
```bash
pytest tests/ -v
```
