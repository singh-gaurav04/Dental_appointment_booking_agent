from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from src.routes.general_route import general_router
from src.routes.appointment_route import appointment_router

app = FastAPI(
    title="SmileCare Dental AI Receptionist",
    description="A friendly, professional, and efficient virtual assistant responsible for helping patients schedule dental appointments over the phone.",
    version="1.0.0",
    contact={
        "name": "Gaurav Singh",
        "email": "gaurav26lnct@gmail.com",
        "url": "https://github.com/singh-gaurav04",
    }
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(general_router)
app.include_router(appointment_router)