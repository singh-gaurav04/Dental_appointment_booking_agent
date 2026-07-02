from pydantic import BaseModel

#===========calendar event schema===========
class CalendarEvent(BaseModel):
    summary: str
    start_datetime: str
    end_datetime: str
    attendee_name: str