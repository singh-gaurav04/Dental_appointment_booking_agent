from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.routes.admin_route import admin_router
from src.routes.vapi_route import vapi_router

app = FastAPI(
    title="SmileCare Dental AI Receptionist",
    description=(
        "Backend for a dental appointment booking voice agent: VAPI webhooks, "
        "multi-turn conversation state, Google Calendar booking, Twilio SMS, "
        "Firestore logging, and admin API."
    ),
    version="1.0.0",
    contact={
        "name": "Gaurav Singh",
        "email": "gaurav26lnct@gmail.com",
        "url": "https://github.com/singh-gaurav04",
    },
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(vapi_router)
app.include_router(admin_router)
