from pydantic import BaseModel

#===========sms request schema===========
class SMSRequest(BaseModel):
    phone_number: str
    message: str

#===========sms response schema===========
class SMSResponse(BaseModel):
    sid: str
    status: str