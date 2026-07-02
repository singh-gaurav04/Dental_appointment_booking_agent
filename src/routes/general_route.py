from fastapi import APIRouter

general_router = APIRouter(
    tags=["general"],
)

#===========root endpoint===========
@general_router.get("/")
async def root():
    """
    Root endpoint to check if the API is running.
    """
    return {"message": "Welcome to the SmileCare Dental AI Receptionist API"}

#===========health check endpoint===========
@general_router.get("/health-check")
async def health_check():
    """
    Health check endpoint to check if the API is running.
    """
    return {"status": "ok"}