from enum import Enum
from typing import List, Optional

from pydantic import BaseModel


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


class StateHistoryEntry(BaseModel):
    from_state: ConversationState
    to_state: ConversationState
    timestamp: str
    note: Optional[str] = None


class ConversationHistory(BaseModel):
    session_id: str
    caller_number: str
    current_state: ConversationState
    session: ConversationSession
    messages: List[ConversationMessage]
    state_history: List[StateHistoryEntry]
