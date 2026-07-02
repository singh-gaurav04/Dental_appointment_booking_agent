from typing import Any, Dict, Optional

from pydantic import BaseModel, Field


#===========vapi webhook envelope schema===========
class VapiWebhook(BaseModel):
    message: Dict[str, Any] = Field(
        ...,
        description="VAPI server message payload",
    )


#===========vapi tool call result schema===========
class VapiToolCallResult(BaseModel):
    name: str
    toolCallId: str
    result: str


class VapiToolCallResponse(BaseModel):
    results: list[VapiToolCallResult]


#===========vapi assistant request response schema===========
class VapiAssistantResponse(BaseModel):
    assistant: Optional[Dict[str, Any]] = None
    assistantId: Optional[str] = None
    error: Optional[str] = None
