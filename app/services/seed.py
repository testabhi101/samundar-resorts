from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Room


def seed_rooms(database: Session) -> None:
    if database.scalar(select(Room.id).limit(1)) is not None:
        return
    database.add_all(
        [
            Room(
                name="Standard Room",
                slug="standard-room",
                description="A comfortable stay with the essentials for a relaxed coastal holiday.",
                amenities="Queen bed, Wi-Fi, attached bathroom, daily housekeeping",
                price_per_night=Decimal("2500.00"),
                max_guests=2,
                image_path="/static/images/room-standard.svg",
            ),
            Room(
                name="Deluxe Room",
                slug="deluxe-room",
                description="A spacious room for guests who want a little more room to unwind.",
                amenities="King bed, Wi-Fi, attached bathroom, seating area, daily housekeeping",
                price_per_night=Decimal("3800.00"),
                max_guests=3,
                image_path="/static/images/room-deluxe.svg",
            ),
        ]
    )
    database.commit()
