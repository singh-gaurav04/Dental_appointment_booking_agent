from pydantic import BaseModel

#===========booking request schema===========
class BookingRequest(BaseModel):
    patient_name: str
    service: str
    appointment_date: str
    appointment_time: str
    caller_number: str

#===========booking response schema===========
class BookingResponse(BaseModel):
    booking_id: str
    status: str
    calendar_event_id: str
    sms_sent: bool

#===========booking schema===========
class Booking(BaseModel):
    booking_id: str
    session_id: str
    patient_name: str
    caller_number: str
    service: str
    appointment_date: str
    appointment_time: str
    calendar_event_id: str
    sms_status: bool
    created_at: str