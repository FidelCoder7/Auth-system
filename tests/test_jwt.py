from app.auth.jwt_handler import create_access_token, create_refresh_token, decode_token
from datetime import timedelta

def test_access_token_creates_and_decodes():
    data = {"sub": "1", "email": "user@example.com"}
    token = create_access_token(data)
    payload = decode_token(token)
    assert payload["sub"] == "1"
    assert payload["type"] == "access"

def test_refresh_token_type():
    data = {"sub": "1", "email": "user@example.com"}
    token = create_refresh_token(data)
    payload = decode_token(token)
    assert payload["type"] == "refresh"

def test_expired_token_returns_none():
    data = {"sub": "1", "email": "user@example.com"}
    # Create a token that expires immediately
    token = create_access_token(data, expires_delta=timedelta(seconds=-1))
    assert decode_token(token) is None

def test_invalid_token_returns_none():
    assert decode_token("not.a.valid.token") is None
    assert decode_token("") is None
