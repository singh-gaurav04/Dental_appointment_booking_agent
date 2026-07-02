from fastapi import APIRouter

admin_router = APIRouter(
    prefix="/api/v1/admin",
    tags=["admin"],
)

#===========create admin endpoint===========
@admin_router.get("/appointments")
async def get_appointments():
    return {
        "message": "Appointments fetched successfully"
    }