from io import BytesIO

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

from app.models import Booking


def build_receipt(booking: Booking) -> BytesIO:
    output = BytesIO()
    document = canvas.Canvas(output, pagesize=A4)
    document.setTitle(f"Samundar booking {booking.reference}")
    document.setFont("Helvetica-Bold", 20)
    document.drawString(72, 770, "Samundar Resorts & Restaurant")
    document.setFont("Helvetica", 11)
    lines = [
        f"Booking reference: {booking.reference}",
        f"Guest: {booking.customer.full_name}",
        f"Room: {booking.room.name}",
        f"Check-in: {booking.check_in}",
        f"Check-out: {booking.check_out}",
        f"Guests: {booking.guest_count}",
        f"Rooms: {booking.room_count}",
        f"Total amount: INR {booking.total_amount}",
        f"Status: {booking.status.value}",
    ]
    y_position = 720
    for line in lines:
        document.drawString(72, y_position, line)
        y_position -= 24
    document.drawString(72, y_position - 12, "Thank you for choosing Samundar Resorts & Restaurant.")
    document.save()
    output.seek(0)
    return output
