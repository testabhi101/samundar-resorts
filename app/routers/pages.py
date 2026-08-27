from datetime import date

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import Booking, BookingStatus, Customer, Payment, PaymentStatus, Room
from app.schemas import BookingInput
from app.services.booking_service import calculate_total, is_room_available, make_reference
from app.services.payment_service import amount_for_mode, process_mock_payment
from app.services.receipt_service import build_receipt
from app.security import (
    can_access_booking,
    csrf_token,
    hash_password,
    require_csrf,
    verify_booking_access,
    verify_password,
)

router = APIRouter()


def render(request: Request, template: str, **context):
    return request.app.state.templates.TemplateResponse(
        request=request,
        name=template,
        context={"settings": settings, "csrf_token": csrf_token(request), **context},
    )


@router.get("/rooms", response_class=HTMLResponse)
def rooms(request: Request, database: Session = Depends(get_db)):
    return render(request, "rooms.html", rooms=database.scalars(select(Room)).all())


@router.get("/accommodation", response_class=HTMLResponse)
@router.get("/accommodation/", response_class=HTMLResponse)
def accommodation(request: Request, database: Session = Depends(get_db)):
    return render(request, "accommodation.html", rooms=database.scalars(select(Room)).all())


@router.get("/gallery", response_class=HTMLResponse)
@router.get("/gallery/", response_class=HTMLResponse)
def gallery(request: Request):
    categories = [
        ("Landscape", "/static/images/gallery-landscape.svg", "Coastal surroundings"),
        ("Rooms", "/static/images/room-standard.svg", "Comfortable stays"),
        ("Restaurant", "/static/images/gallery-restaurant.svg", "Local flavors"),
    ]
    return render(request, "gallery.html", categories=categories)


@router.get("/location", response_class=HTMLResponse)
@router.get("/location/", response_class=HTMLResponse)
def location(request: Request):
    return render(request, "location.html")


@router.get("/contact", response_class=HTMLResponse)
@router.get("/contact/", response_class=HTMLResponse)
def contact(request: Request):
    return render(request, "contact.html")


@router.post("/contact", response_class=HTMLResponse)
def contact_submit(
    request: Request,
    name: str = Form(...),
    email: str = Form(...),
    phone: str = Form(...),
    message: str = Form(...),
    csrf: str = Form(""),
):
    require_csrf(request, csrf)
    return render(request, "contact.html", submitted=True, submitted_name=name)


@router.get("/register", response_class=HTMLResponse)
def register_form(request: Request):
    return render(request, "register.html")


@router.post("/register")
def register_customer(
    request: Request,
    full_name: str = Form(...),
    email: str = Form(...),
    address: str = Form(...),
    mobile_number: str = Form(...),
    password: str = Form(...),
    confirm_password: str = Form(...),
    csrf: str = Form(""),
    database: Session = Depends(get_db),
):
    require_csrf(request, csrf)
    if len(full_name.strip()) < 2 or len(address.strip()) < 5 or len(mobile_number.strip()) < 8:
        return render(request, "register.html", error="Please complete all required details.")
    if len(password) < 8 or password != confirm_password:
        return render(request, "register.html", error="Passwords must match and contain at least 8 characters.")
    normalized_email = email.strip().lower()
    if database.scalar(select(Customer).where(Customer.email == normalized_email)):
        return render(request, "register.html", error="An account with that email already exists.")
    customer = Customer(full_name=full_name.strip(), email=normalized_email, address=address.strip(), mobile_number=mobile_number.strip(), password_hash=hash_password(password))
    database.add(customer)
    database.commit()
    request.session["customer_id"] = customer.id
    return RedirectResponse("/book", status_code=303)


@router.get("/login", response_class=HTMLResponse)
def login_form(request: Request):
    return render(request, "login.html")


@router.post("/login")
def login_customer(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
    csrf: str = Form(""),
    database: Session = Depends(get_db),
):
    require_csrf(request, csrf)
    customer = database.scalar(select(Customer).where(Customer.email == email.strip().lower()))
    if customer is None or not verify_password(password, customer.password_hash):
        return render(request, "login.html", error="Email or password is incorrect.")
    request.session["customer_id"] = customer.id
    return RedirectResponse("/book", status_code=303)


@router.post("/logout")
def logout_customer(request: Request, csrf: str = Form("")):
    require_csrf(request, csrf)
    request.session.pop("customer_id", None)
    return RedirectResponse("/", status_code=303)


@router.get("/book", response_class=HTMLResponse)
def booking_form(request: Request, database: Session = Depends(get_db)):
    selected_room_id = request.query_params.get("room_id", "")
    return render(request, "book.html", rooms=database.scalars(select(Room)).all(), today=date.today(), selected_room_id=selected_room_id)


@router.post("/book")
def create_booking(
    request: Request,
    full_name: str = Form(...),
    email: str = Form(...),
    address: str = Form(...),
    mobile_number: str = Form(...),
    check_in: date = Form(...),
    check_out: date = Form(...),
    guest_count: int = Form(...),
    room_count: int = Form(...),
    room_id: int = Form(...),
    payment_mode: str = Form(...),
    payment_outcome: str = Form(...),
    csrf: str = Form(""),
    database: Session = Depends(get_db),
):
    require_csrf(request, csrf)
    try:
        values = BookingInput(
            full_name=full_name, email=email, address=address,
            mobile_number=mobile_number, check_in=check_in,
            check_out=check_out, guest_count=guest_count,
            room_count=room_count, room_id=room_id,
            payment_mode=payment_mode, payment_outcome=payment_outcome,
        )
    except ValidationError as error:
        message = error.errors()[0].get("msg", "Please check the booking details.")
        return render(request, "book.html", rooms=database.scalars(select(Room)).all(), today=date.today(), error=message)
    room = database.get(Room, values.room_id)
    if room is None or values.guest_count > room.max_guests * values.room_count:
        return render(request, "book.html", rooms=database.scalars(select(Room)).all(), today=date.today(), error="Please choose a room that fits your guest count.")
    if not is_room_available(database, room.id, values.check_in, values.check_out):
        return render(request, "book.html", rooms=database.scalars(select(Room)).all(), today=date.today(), error="That room is not available for the selected dates.")
    customer = database.scalar(select(Customer).where(Customer.email == values.email))
    if customer is None:
        customer = Customer(full_name=values.full_name, email=values.email, address=values.address, mobile_number=values.mobile_number)
        database.add(customer)
        database.flush()
    else:
        customer.full_name = values.full_name
        customer.address = values.address
        customer.mobile_number = values.mobile_number
    booking = Booking(reference=make_reference(), customer_id=customer.id, room_id=room.id, check_in=values.check_in, check_out=values.check_out, guest_count=values.guest_count, room_count=values.room_count, total_amount=calculate_total(room, values.check_in, values.check_out, values.room_count), status=BookingStatus.PENDING_PAYMENT)
    database.add(booking)
    database.flush()
    result = process_mock_payment(values.payment_outcome)
    payment = Payment(booking_id=booking.id, transaction_reference=result.transaction_reference, amount=amount_for_mode(booking.total_amount, values.payment_mode, settings.partial_payment_percent), payment_mode=values.payment_mode, status=result.status)
    database.add(payment)
    if result.status == PaymentStatus.SUCCESS:
        booking.status = BookingStatus.CONFIRMED
    database.commit()
    if result.status != PaymentStatus.SUCCESS:
        return render(request, "payment-result.html", booking=booking, payment=payment, success=False)
    request.session["verified_bookings"] = list(set(request.session.get("verified_bookings", [])) | {booking.id})
    return RedirectResponse(f"/booking/{booking.reference}", status_code=303)


@router.get("/booking/{reference}", response_class=HTMLResponse)
def booking_detail(reference: str, request: Request, database: Session = Depends(get_db)):
    booking = database.scalar(select(Booking).where(Booking.reference == reference))
    if booking is None:
        return render(request, "lookup.html", error="Booking reference not found.")
    verify_booking_access(request, booking.id, booking.customer_id)
    rooms = database.scalars(select(Room)).all()
    room_choices = [booking.room] + [room for room in rooms if room.id != booking.room.id]
    return render(request, "confirmation.html", booking=booking, rooms=room_choices)


@router.get("/lookup", response_class=HTMLResponse)
def lookup_form(request: Request):
    error = "Booking reference or contact details did not match."
    return render(request, "lookup.html", error=error if request.query_params.get("error") else None)


@router.post("/lookup")
def lookup_booking(request: Request, reference: str = Form(...), contact: str = Form(...), csrf: str = Form(""), database: Session = Depends(get_db)):
    require_csrf(request, csrf)
    booking = database.scalar(select(Booking).where(Booking.reference == reference.upper()))
    if booking and (booking.customer.email.lower() == contact.lower() or booking.customer.mobile_number == contact):
        request.session["verified_bookings"] = list(set(request.session.get("verified_bookings", [])) | {booking.id})
        return RedirectResponse(f"/booking/{booking.reference}", status_code=303)
    return RedirectResponse("/lookup?error=1", status_code=303)


@router.post("/booking/{reference}/cancel")
def cancel_booking(request: Request, reference: str, contact: str = Form(""), csrf: str = Form(""), database: Session = Depends(get_db)):
    require_csrf(request, csrf)
    booking = database.scalar(select(Booking).where(Booking.reference == reference))
    if booking is None or (not can_access_booking(request, booking.id, booking.customer_id) and booking.customer.email.lower() != contact.lower() and booking.customer.mobile_number != contact):
        return RedirectResponse("/lookup?error=1", status_code=303)
    booking.status = BookingStatus.CANCELLED
    database.commit()
    return RedirectResponse(f"/booking/{booking.reference}", status_code=303)


@router.post("/booking/{reference}/modify")
def modify_booking(
    request: Request,
    reference: str,
    contact: str = Form(""),
    check_in: date = Form(...),
    check_out: date = Form(...),
    guest_count: int = Form(...),
    room_id: int = Form(...),
    csrf: str = Form(""),
    database: Session = Depends(get_db),
):
    require_csrf(request, csrf)
    booking = database.scalar(select(Booking).where(Booking.reference == reference))
    room = database.get(Room, room_id)
    if booking is None or room is None or booking.status == BookingStatus.CANCELLED:
        return RedirectResponse("/lookup?error=1", status_code=303)
    if not can_access_booking(request, booking.id, booking.customer_id) and booking.customer.email.lower() != contact.lower() and booking.customer.mobile_number != contact:
        return RedirectResponse("/lookup?error=1", status_code=303)
    if check_in < date.today():
        return render(request, "confirmation.html", booking=booking, rooms=[booking.room] + [candidate for candidate in database.scalars(select(Room)).all() if candidate.id != booking.room.id], error="Check-in date cannot be in the past.")
    if check_out < date.today():
        return render(request, "confirmation.html", booking=booking, rooms=[booking.room] + [candidate for candidate in database.scalars(select(Room)).all() if candidate.id != booking.room.id], error="Check-out date cannot be in the past.")
    if check_out <= check_in:
        return render(request, "confirmation.html", booking=booking, rooms=[booking.room] + [candidate for candidate in database.scalars(select(Room)).all() if candidate.id != booking.room.id], error="Check-out must be after check-in.")
    if guest_count < 1 or guest_count > room.max_guests * booking.room_count:
        return render(request, "confirmation.html", booking=booking, rooms=[booking.room] + [candidate for candidate in database.scalars(select(Room)).all() if candidate.id != booking.room.id], error="Please choose a room that fits your guest count.")
    if not is_room_available(database, room.id, check_in, check_out, ignore_booking_id=booking.id):
        return RedirectResponse(f"/booking/{reference}", status_code=303)
    booking.room_id = room.id
    booking.check_in = check_in
    booking.check_out = check_out
    booking.guest_count = guest_count
    booking.total_amount = calculate_total(room, check_in, check_out, booking.room_count)
    database.commit()
    return RedirectResponse(f"/booking/{reference}", status_code=303)


@router.get("/receipt/{reference}")
def receipt(reference: str, request: Request, database: Session = Depends(get_db)):
    booking = database.scalar(select(Booking).where(Booking.reference == reference))
    if booking is None:
        return HTMLResponse("Booking not found", status_code=404)
    verify_booking_access(request, booking.id, booking.customer_id)
    pdf = build_receipt(booking)
    from fastapi.responses import StreamingResponse
    return StreamingResponse(pdf, media_type="application/pdf", headers={"Content-Disposition": f"attachment; filename={booking.reference}.pdf"})
