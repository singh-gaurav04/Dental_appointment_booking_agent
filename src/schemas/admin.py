from typing import List

from pydantic import BaseModel

from .booking import Booking
from .conversation import ConversationHistory


#===========booking list response schema===========
class BookingListResponse(BaseModel):
    bookings: List[Booking]
    total: int


#===========conversation history list response schema===========
class ConversationHistoryListResponse(BaseModel):
    sessions: List[ConversationHistory]
    total: int
