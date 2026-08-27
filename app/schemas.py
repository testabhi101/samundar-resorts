from datetime import date

from pydantic import BaseModel, Field, field_validator


class BookingInput(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    email: str = Field(min_length=5, max_length=255)
    address: str = Field(min_length=5, max_length=1000)
    mobile_number: str = Field(min_length=8, max_length=30)
    check_in: date
    check_out: date
    guest_count: int = Field(ge=1, le=20)
    room_count: int = Field(ge=1, le=5)
    room_id: int
    payment_mode: str
    payment_outcome: str

    @field_validator("check_in")
    @classmethod
    def checkin_not_in_past(cls, value: date):
        if value < date.today():
            raise ValueError("Check-in date cannot be in the past.")
        return value

    @field_validator("check_out")
    @classmethod
    def checkout_after_checkin(cls, value: date, info):
        if value < date.today():
            raise ValueError("Check-out date cannot be in the past.")
        check_in = info.data.get("check_in")
        if check_in and value <= check_in:
            raise ValueError("Check-out must be after check-in.")
        return value
