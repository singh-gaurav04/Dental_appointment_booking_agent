from fastapi import APIRouter, Depends, HTTPException, status

from src.core.dependencies import verify_admin_api_key
from src.schemas.admin import BookingListResponse, ConversationHistoryListResponse
from src.schemas.booking import Booking
from src.schemas.conversation import ConversationHistory
from src.services.firestore_service import FirestoreService

admin_router = APIRouter(
    prefix="/api/v1/admin",
    tags=["admin"],
    dependencies=[Depends(verify_admin_api_key)],
)


def get_firestore_service() -> FirestoreService:
    return FirestoreService()


#===========list all bookings===========
@admin_router.get("/bookings", response_model=BookingListResponse)
async def list_bookings(
    firestore_service: FirestoreService = Depends(get_firestore_service),
):
    """
    List all confirmed dental appointments.

    Returns every booking stored in Firestore, newest first. Requires the
    `X-Admin-API-Key` header.
    """
    bookings = firestore_service.list_bookings()
    return BookingListResponse(bookings=bookings, total=len(bookings))


#===========get booking by id===========
@admin_router.get("/bookings/{booking_id}", response_model=Booking)
async def get_booking(
    booking_id: str,
    firestore_service: FirestoreService = Depends(get_firestore_service),
):
    """
    Get a single booking by its ID.

    Returns patient details, appointment slot, calendar event ID, and SMS
    status. Returns 404 if the booking does not exist.
    """
    booking = firestore_service.get_booking(booking_id)
    if booking is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found",
        )
    return booking


#===========list all conversation histories===========
@admin_router.get("/conversations", response_model=ConversationHistoryListResponse)
async def list_conversations(
    firestore_service: FirestoreService = Depends(get_firestore_service),
):
    """
    List all voice call sessions and their conversation histories.

    Each session includes messages, state transitions, and collected booking
    fields. Sorted by most recently updated.
    """
    histories = firestore_service.list_conversation_histories()
    return ConversationHistoryListResponse(sessions=histories, total=len(histories))


#===========get conversation history by session===========
@admin_router.get("/conversations/{session_id}", response_model=ConversationHistory)
async def get_conversation(
    session_id: str,
    firestore_service: FirestoreService = Depends(get_firestore_service),
):
    """
    Get full conversation history for a single call session.

    The `session_id` matches the VAPI call ID. Includes all logged messages,
    state history, and the current booking progress. Returns 404 if not found.
    """
    history = firestore_service.get_conversation_history(session_id)
    if history is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation session not found",
        )
    return history

