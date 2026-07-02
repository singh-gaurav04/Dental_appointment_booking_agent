from fastapi import APIRouter

appointment_router = APIRouter(
    prefix="/api/v1/appointments",
    tags=["appointments"],
)

#===========create appointment endpoint===========
