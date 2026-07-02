from pydantic import BaseModel
from typing import List
from .conversation import ConversationMessage
from .booking import Booking

#===========booking list response schema===========
class BookingListResponse(BaseModel):
    bookings: List[Booking]

#===========conversation history schema===========
class ConversationHistory(BaseModel):
    session_id: str
    caller_number: str
    messages: List[ConversationMessage]