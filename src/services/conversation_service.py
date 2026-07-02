import json
from typing import Any, Dict, Optional

from src.core.conversation_parser import (
    available_services_text,
    build_datetime,
    dumps_json,
    extract_date,
    extract_name,
    extract_service,
    extract_time,
    format_confirmation_summary,
    is_business_day,
    is_confirmation,
    is_negation,
    is_within_business_hours,
    normalize_text,
)
from src.schemas.conversation import ConversationSession, ConversationState
from src.services.booking_service import BookingService
from src.services.firestore_service import FirestoreService


class ConversationService:

    def __init__(self):
        self.firestore_service = FirestoreService()
        self.booking_service = BookingService()

    async def initialize_session(
        self,
        session_id: str,
        caller_number: str,
    ) -> ConversationSession:
        return self.firestore_service.get_or_create_session(
            session_id=session_id,
            caller_number=caller_number,
        )

    async def process_user_input(
        self,
        session_id: str,
        user_message: str,
    ) -> Dict[str, Any]:
        session = self.firestore_service.get_session(session_id)
        if session is None:
            raise ValueError(f"Session {session_id} not found")
        if session.state == ConversationState.BOOKED:
            return self._build_result(
                response=(
                    "Your appointment is already booked. "
                    "You'll receive a confirmation SMS shortly. "
                    "Thank you for choosing SmileCare Dental!"
                ),
                state=session.state,
                booking_complete=True,
            )
        if session.state == ConversationState.ENDED:
            return self._build_result(
                response="Thank you for calling SmileCare Dental. Goodbye!",
                state=session.state,
            )
        return await self._advance_state(session, user_message)

    async def handle_tool_call(
        self,
        tool_name: str,
        parameters: Dict[str, Any],
        session_id: str,
        caller_number: str,
    ) -> str:
        if tool_name == "process_booking_step":
            user_message = parameters.get("user_message", "")
            self.firestore_service.get_or_create_session(session_id, caller_number)
            result = await self.process_user_input(session_id, user_message)
            return dumps_json(result)
        if tool_name == "book_appointment":
            return await self._handle_book_appointment_tool(
                session_id=session_id,
                caller_number=caller_number,
                parameters=parameters,
            )
        return dumps_json({"error": f"Unknown tool: {tool_name}"})

    async def _advance_state(
        self,
        session: ConversationSession,
        user_message: str,
    ) -> Dict[str, Any]:
        current_state = session.state
        if current_state in {ConversationState.START, ConversationState.ASK_NAME}:
            return await self._handle_name_step(session, user_message)
        if current_state == ConversationState.ASK_SERVICE:
            return await self._handle_service_step(session, user_message)
        if current_state == ConversationState.ASK_DATE:
            return await self._handle_date_step(session, user_message)
        if current_state == ConversationState.ASK_TIME:
            return await self._handle_time_step(session, user_message)
        if current_state == ConversationState.CONFIRM:
            return await self._handle_confirm_step(session, user_message)
        return self._build_result(
            response="How can I help you with your dental appointment today?",
            state=current_state,
        )

    async def _handle_name_step(
        self,
        session: ConversationSession,
        user_message: str,
    ) -> Dict[str, Any]:
        patient_name = extract_name(user_message)
        if patient_name is None:
            return self._build_result(
                response="I'm sorry, I didn't catch your name. Could you please tell me your full name?",
                state=ConversationState.ASK_NAME,
            )
        updated_session = self.firestore_service.update_session(
            session_id=session.session_id,
            updates={"patient_name": patient_name, "state": ConversationState.ASK_SERVICE.value},
            from_state=session.state,
            to_state=ConversationState.ASK_SERVICE,
            note=f"Captured patient name: {patient_name}",
        )
        return self._build_result(
            response=f"Thank you, {patient_name}. {available_services_text()}",
            state=updated_session.state,
            patient_name=patient_name,
        )

    async def _handle_service_step(
        self,
        session: ConversationSession,
        user_message: str,
    ) -> Dict[str, Any]:
        service = extract_service(user_message)
        if service is None:
            return self._build_result(
                response=(
                    "I didn't recognize that service. "
                    f"{available_services_text()}"
                ),
                state=ConversationState.ASK_SERVICE,
            )
        updated_session = self.firestore_service.update_session(
            session_id=session.session_id,
            updates={"service": service, "state": ConversationState.ASK_DATE.value},
            from_state=session.state,
            to_state=ConversationState.ASK_DATE,
            note=f"Selected service: {service}",
        )
        return self._build_result(
            response="Great choice. What date would you like to come in?",
            state=updated_session.state,
            service=service,
        )

    async def _handle_date_step(
        self,
        session: ConversationSession,
        user_message: str,
    ) -> Dict[str, Any]:
        appointment_date = extract_date(user_message)
        if appointment_date is None:
            return self._build_result(
                response="I couldn't understand that date. Could you say it again, for example tomorrow or next Monday?",
                state=ConversationState.ASK_DATE,
            )
        if not is_business_day(appointment_date):
            return self._build_result(
                response="We're open Monday to Friday. Could you choose a weekday instead?",
                state=ConversationState.ASK_DATE,
            )
        updated_session = self.firestore_service.update_session(
            session_id=session.session_id,
            updates={
                "appointment_date": appointment_date,
                "state": ConversationState.ASK_TIME.value,
            },
            from_state=session.state,
            to_state=ConversationState.ASK_TIME,
            note=f"Selected date: {appointment_date}",
        )
        return self._build_result(
            response="What time works best for you? We're open from 10 AM to 7 PM.",
            state=updated_session.state,
            appointment_date=appointment_date,
        )

    async def _handle_time_step(
        self,
        session: ConversationSession,
        user_message: str,
    ) -> Dict[str, Any]:
        normalized = normalize_text(user_message)
        if normalized in {"morning", "afternoon", "evening"}:
            return self._build_result(
                response="Could you give me a specific time, such as 2 PM or 11:30 AM?",
                state=ConversationState.ASK_TIME,
            )
        appointment_time = extract_time(user_message)
        if appointment_time is None:
            return self._build_result(
                response="I couldn't understand that time. Please share a time between 10 AM and 7 PM.",
                state=ConversationState.ASK_TIME,
            )
        if not is_within_business_hours(appointment_time):
            return self._build_result(
                response="That time is outside our hours. We're open Monday to Friday, 10 AM to 7 PM.",
                state=ConversationState.ASK_TIME,
            )
        summary = format_confirmation_summary(
            patient_name=session.patient_name or "",
            service=session.service or "",
            appointment_date=session.appointment_date or "",
            appointment_time=appointment_time,
        )
        updated_session = self.firestore_service.update_session(
            session_id=session.session_id,
            updates={
                "appointment_time": appointment_time,
                "state": ConversationState.CONFIRM.value,
            },
            from_state=session.state,
            to_state=ConversationState.CONFIRM,
            note=f"Selected time: {appointment_time}",
        )
        return self._build_result(
            response=summary,
            state=updated_session.state,
            appointment_time=appointment_time,
        )

    async def _handle_confirm_step(
        self,
        session: ConversationSession,
        user_message: str,
    ) -> Dict[str, Any]:
        if is_negation(user_message):
            updated_session = self.firestore_service.update_session(
                session_id=session.session_id,
                updates={"state": ConversationState.ASK_SERVICE.value},
                from_state=session.state,
                to_state=ConversationState.ASK_SERVICE,
                note="User requested correction during confirmation",
            )
            return self._build_result(
                response=f"No problem. Let's start over. {available_services_text()}",
                state=updated_session.state,
            )
        if not is_confirmation(user_message):
            summary = format_confirmation_summary(
                patient_name=session.patient_name or "",
                service=session.service or "",
                appointment_date=session.appointment_date or "",
                appointment_time=session.appointment_time or "",
            )
            return self._build_result(
                response=f"Please say yes to confirm or let me know what to change. {summary}",
                state=ConversationState.CONFIRM,
            )
        return await self._complete_booking(session)

    async def _complete_booking(
        self,
        session: ConversationSession,
    ) -> Dict[str, Any]:
        if not all(
            [
                session.patient_name,
                session.service,
                session.appointment_date,
                session.appointment_time,
            ]
        ):
            return self._build_result(
                response="I'm missing some booking details. Let's start with your name.",
                state=ConversationState.ASK_NAME,
            )
        build_datetime(
            session.appointment_date,
            session.appointment_time,
        )
        booking_response = self.booking_service.finalize_booking(
            session_id=session.session_id,
            patient_name=session.patient_name,
            service=session.service,
            appointment_date=session.appointment_date,
            appointment_time=session.appointment_time,
            caller_number=session.caller_number,
        )
        updated_session = self.firestore_service.update_session(
            session_id=session.session_id,
            updates={"state": ConversationState.BOOKED.value},
            from_state=session.state,
            to_state=ConversationState.BOOKED,
            note=f"Booking confirmed: {booking_response.booking_id}",
        )
        if booking_response.sms_sent:
            closing_message = (
                "Your appointment has been successfully booked. "
                "You'll receive a confirmation SMS shortly. "
                "Thank you for choosing SmileCare Dental. Have a wonderful day!"
            )
        else:
            closing_message = (
                "Your appointment has been booked, but I couldn't send the SMS confirmation. "
                "Please contact the clinic if you need the details."
            )
        return self._build_result(
            response=closing_message,
            state=updated_session.state,
            booking_complete=True,
            booking_id=booking_response.booking_id,
        )

    async def _handle_book_appointment_tool(
        self,
        session_id: str,
        caller_number: str,
        parameters: Dict[str, Any],
    ) -> str:
        session = self.firestore_service.get_or_create_session(session_id, caller_number)
        updates: Dict[str, Any] = {}
        if parameters.get("patient_name"):
            updates["patient_name"] = parameters["patient_name"]
        if parameters.get("service"):
            updates["service"] = parameters["service"]
        if parameters.get("appointment_date"):
            updates["appointment_date"] = parameters["appointment_date"]
        if parameters.get("appointment_time"):
            updates["appointment_time"] = parameters["appointment_time"]
        if updates:
            session = self.firestore_service.update_session(
                session_id=session_id,
                updates=updates,
                note="Updated from book_appointment tool call",
            )
        if session.state != ConversationState.CONFIRM:
            result = await self.process_user_input(
                session_id=session_id,
                user_message=parameters.get("confirmation", "yes"),
            )
            return dumps_json(result)
        result = await self._complete_booking(session)
        return dumps_json(result)

    def _build_result(
        self,
        response: str,
        state: ConversationState,
        booking_complete: bool = False,
        booking_id: Optional[str] = None,
        **extra: Any,
    ) -> Dict[str, Any]:
        payload: Dict[str, Any] = {
            "response": response,
            "state": state.value,
            "booking_complete": booking_complete,
        }
        if booking_id:
            payload["booking_id"] = booking_id
        payload.update(extra)
        return payload

    def get_welcome_message(self) -> str:
        return (
            "Hello! Welcome to SmileCare Dental. "
            "I'm your virtual receptionist and I'd be happy to help you schedule an appointment. "
            "May I have your full name please?"
        )
