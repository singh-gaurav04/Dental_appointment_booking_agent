from enum import Enum
from pydantic import BaseModel
from typing import Optional

#===========conversation state enum===========
class ConversationState(str, Enum):
    START = "START"
    ASK_NAME = "ASK_NAME"
    ASK_SERVICE = "ASK_SERVICE"
    ASK_DATE = "ASK_DATE"
    ASK_TIME = "ASK_TIME"
    CONFIRM = "CONFIRM"
    BOOKED = "BOOKED"
    ENDED = "ENDED"

#===========conversation session schema===========
class ConversationSession(BaseModel):
    session_id: str
    caller_number: str

    state: ConversationState

    patient_name: Optional[str] = None
    service: Optional[str] = None
    appointment_date: Optional[str] = None
    appointment_time: Optional[str] = None

    created_at: str
    updated_at: str

class ConversationMessage(BaseModel):
    role: str
    message: str
    timestamp: str