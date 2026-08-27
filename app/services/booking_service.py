from datetime import date
from decimal import Decimal
import secrets

from sqlalchemy import and_, select
from sqlalchemy.orm import Session

from app.models import Booking, BookingStatus, Room


def nights_between(check_in: date, check_out: date) -> int:
    return (check_out - check_in).days


def is_room_available(
    database: Session,
    room_id: int,
    check_in: date,
    check_out: date,
    ignore_booking_id: int | None = None,
) -> bool:
    query = select(Booking).where(
        Booking.room_id == room_id,
        Booking.status == BookingStatus.CONFIRMED,
        Booking.check_in < check_out,
        Booking.check_out > check_in,
    )
    if ignore_booking_id is not None:
        query = query.where(Booking.id != ignore_booking_id)
    return database.scalar(query) is None


def make_reference() -> str:
    return f"SAM-{secrets.token_hex(4).upper()}"


def calculate_total(room: Room, check_in: date, check_out: date, room_count: int) -> Decimal:
    return room.price_per_night * nights_between(check_in, check_out) * room_count
