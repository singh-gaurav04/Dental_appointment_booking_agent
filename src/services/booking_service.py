from datetime import datetime

from src.schemas.booking import Booking, BookingResponse
from src.services.calender_service import CalendarService
from src.services.firestore_service import FirestoreService
from src.services.sms_service import SMSService


class BookingService:

    def __init__(self):
        self.calendar_service = CalendarService()
        self.sms_service = SMSService()
        self.firestore_service = FirestoreService()

    def finalize_booking(
        self,
        session_id: str,
        patient_name: str,
        service: str,
        appointment_date: str,
        appointment_time: str,
        caller_number: str,
    ) -> BookingResponse:
        start_time = datetime.fromisoformat(
            f"{appointment_date}T{appointment_time}:00"
        )
        calendar_event = self.calendar_service.create_booking(
            patient_name=patient_name,
            service=service,
            start_time=start_time,
        )
        sms_response = self.sms_service.send_confirmation(
            patient_name=patient_name,
            phone_number=caller_number,
            service=service,
            appointment_date=appointment_date,
            appointment_time=appointment_time,
        )
        booking_id = self.firestore_service.create_booking_id()
        booking = Booking(
            booking_id=booking_id,
            session_id=session_id,
            patient_name=patient_name,
            caller_number=caller_number,
            service=service,
            appointment_date=appointment_date,
            appointment_time=appointment_time,
            calendar_event_id=calendar_event.get("id", ""),
            sms_status=sms_response.status in {"queued", "sent", "accepted"},
            created_at=self.firestore_service._utc_now(),
        )
        self.firestore_service.save_booking(booking)
        return BookingResponse(
            booking_id=booking_id,
            status="CONFIRMED",
            calendar_event_id=booking.calendar_event_id,
            sms_sent=booking.sms_status,
        )
