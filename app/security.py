import secrets

from fastapi import HTTPException, Request
from passlib.context import CryptContext

password_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    return password_context.hash(password)


def verify_password(password: str, password_hash: str | None) -> bool:
    return bool(password_hash) and password_context.verify(password, password_hash)


def csrf_token(request: Request) -> str:
    token = request.session.get("csrf_token")
    if not token:
        token = secrets.token_urlsafe(32)
        request.session["csrf_token"] = token
    return token


def require_csrf(request: Request, token: str) -> None:
    expected = request.session.get("csrf_token")
    if not expected or not secrets.compare_digest(expected, token):
        raise HTTPException(status_code=403, detail="Invalid form security token.")


def can_access_booking(request: Request, booking_id: int, customer_id: int) -> bool:
    if request.session.get("customer_id") == customer_id:
        return True
    verified = request.session.get("verified_bookings", [])
    return booking_id in verified


def verify_booking_access(request: Request, booking_id: int, customer_id: int) -> None:
    if not can_access_booking(request, booking_id, customer_id):
        raise HTTPException(status_code=403, detail="Verify your contact details to view this booking.")