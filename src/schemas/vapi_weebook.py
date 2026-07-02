from pydantic import BaseModel
from typing import Optional, Dict, Any

#===========vapi webhook schema===========
class VapiWebhook(BaseModel):
    message_id: str
    call_id: str
    session_id: str
    caller_number: str
    transcript: str
    timestamp: str
    metadata: Optional[Dict[str, Any]] = None