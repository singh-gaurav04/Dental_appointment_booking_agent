from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from uuid import uuid4

from src.core.settings import settings
from src.integrations.firestore_client import FirestoreClient
from src.schemas.booking import Booking
from src.schemas.conversation import (
    ConversationHistory,
    ConversationMessage,
    ConversationSession,
    ConversationState,
    StateHistoryEntry,
)


class InMemoryStore:
    _instance: "InMemoryStore | None" = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.sessions = {}
            cls._instance.messages = {}
            cls._instance.state_history = {}
            cls._instance.bookings = {}
        return cls._instance


class FirestoreService:

    SESSIONS_COLLECTION = "sessions"
    BOOKINGS_COLLECTION = "bookings"
    MESSAGES_SUBCOLLECTION = "messages"
    STATE_HISTORY_SUBCOLLECTION = "state_history"

    def __init__(self):
        self._client: FirestoreClient | None = None
        self._memory_store = InMemoryStore() if settings.USE_IN_MEMORY_STORE else None

    @property
    def client(self) -> FirestoreClient:
        if self._client is None:
            self._client = FirestoreClient()
        return self._client

    def _utc_now(self) -> str:
        return datetime.now(timezone.utc).isoformat()

    def create_session(
        self,
        session_id: str,
        caller_number: str,
    ) -> ConversationSession:
        now = self._utc_now()
        session = ConversationSession(
            session_id=session_id,
            caller_number=caller_number or "unknown",
            state=ConversationState.ASK_NAME,
            created_at=now,
            updated_at=now,
        )
        if self._memory_store is not None:
            self._memory_store.sessions[session_id] = session.model_dump()
            self._memory_store.messages.setdefault(session_id, [])
            self._memory_store.state_history.setdefault(session_id, [])
        else:
            self.client.collection(self.SESSIONS_COLLECTION).document(session_id).set(
                session.model_dump()
            )
        self.log_state_transition(
            session_id=session_id,
            from_state=ConversationState.START,
            to_state=ConversationState.ASK_NAME,
            note="Session created",
        )
        return session

    def get_session(self, session_id: str) -> Optional[ConversationSession]:
        if self._memory_store is not None:
            session_data = self._memory_store.sessions.get(session_id)
            if session_data is None:
                return None
            return ConversationSession(**session_data)
        document = (
            self.client.collection(self.SESSIONS_COLLECTION)
            .document(session_id)
            .get()
        )
        if not document.exists:
            return None
        return ConversationSession(**document.to_dict())

    def get_or_create_session(
        self,
        session_id: str,
        caller_number: str,
    ) -> ConversationSession:
        session = self.get_session(session_id)
        if session is not None:
            return session
        return self.create_session(session_id, caller_number)

    def update_session(
        self,
        session_id: str,
        updates: Dict[str, Any],
        from_state: Optional[ConversationState] = None,
        to_state: Optional[ConversationState] = None,
        note: Optional[str] = None,
    ) -> ConversationSession:
        updates["updated_at"] = self._utc_now()
        if self._memory_store is not None:
            current = self._memory_store.sessions.get(session_id, {})
            current.update(updates)
            self._memory_store.sessions[session_id] = current
        else:
            document_ref = self.client.collection(self.SESSIONS_COLLECTION).document(
                session_id
            )
            document_ref.set(updates, merge=True)
        if from_state is not None and to_state is not None:
            self.log_state_transition(
                session_id=session_id,
                from_state=from_state,
                to_state=to_state,
                note=note,
            )
        session = self.get_session(session_id)
        if session is None:
            raise ValueError(f"Session {session_id} not found after update")
        return session

    def log_message(
        self,
        session_id: str,
        role: str,
        message: str,
    ) -> ConversationMessage:
        entry = ConversationMessage(
            role=role,
            message=message,
            timestamp=self._utc_now(),
        )
        if self._memory_store is not None:
            self._memory_store.messages.setdefault(session_id, []).append(
                entry.model_dump()
            )
        else:
            self.client.collection(self.SESSIONS_COLLECTION).document(session_id).collection(
                self.MESSAGES_SUBCOLLECTION
            ).add(entry.model_dump())
        return entry

    def log_state_transition(
        self,
        session_id: str,
        from_state: ConversationState,
        to_state: ConversationState,
        note: Optional[str] = None,
    ) -> StateHistoryEntry:
        entry = StateHistoryEntry(
            from_state=from_state,
            to_state=to_state,
            timestamp=self._utc_now(),
            note=note,
        )
        if self._memory_store is not None:
            self._memory_store.state_history.setdefault(session_id, []).append(
                entry.model_dump()
            )
        else:
            self.client.collection(self.SESSIONS_COLLECTION).document(session_id).collection(
                self.STATE_HISTORY_SUBCOLLECTION
            ).add(entry.model_dump())
        return entry

    def save_booking(self, booking: Booking) -> Booking:
        if self._memory_store is not None:
            self._memory_store.bookings[booking.booking_id] = booking.model_dump()
        else:
            self.client.collection(self.BOOKINGS_COLLECTION).document(
                booking.booking_id
            ).set(booking.model_dump())
        return booking

    def list_bookings(self) -> List[Booking]:
        if self._memory_store is not None:
            bookings = list(self._memory_store.bookings.values())
            bookings.sort(key=lambda item: item["created_at"], reverse=True)
            return [Booking(**booking) for booking in bookings]
        documents = (
            self.client.collection(self.BOOKINGS_COLLECTION)
            .order_by("created_at", direction="DESCENDING")
            .stream()
        )
        return [Booking(**document.to_dict()) for document in documents]

    def get_booking(self, booking_id: str) -> Optional[Booking]:
        if self._memory_store is not None:
            booking_data = self._memory_store.bookings.get(booking_id)
            if booking_data is None:
                return None
            return Booking(**booking_data)
        document = (
            self.client.collection(self.BOOKINGS_COLLECTION)
            .document(booking_id)
            .get()
        )
        if not document.exists:
            return None
        return Booking(**document.to_dict())

    def get_conversation_history(self, session_id: str) -> Optional[ConversationHistory]:
        session = self.get_session(session_id)
        if session is None:
            return None
        messages = self._list_messages(session_id)
        state_history = self._list_state_history(session_id)
        return ConversationHistory(
            session_id=session_id,
            caller_number=session.caller_number,
            current_state=session.state,
            session=session,
            messages=messages,
            state_history=state_history,
        )

    def list_conversation_histories(self) -> List[ConversationHistory]:
        if self._memory_store is not None:
            session_ids = sorted(
                self._memory_store.sessions.keys(),
                key=lambda item: self._memory_store.sessions[item]["updated_at"],
                reverse=True,
            )
        else:
            documents = (
                self.client.collection(self.SESSIONS_COLLECTION)
                .order_by("updated_at", direction="DESCENDING")
                .stream()
            )
            session_ids = [document.id for document in documents]
        histories: List[ConversationHistory] = []
        for session_id in session_ids:
            history = self.get_conversation_history(session_id)
            if history is not None:
                histories.append(history)
        return histories

    def _list_messages(self, session_id: str) -> List[ConversationMessage]:
        if self._memory_store is not None:
            return [
                ConversationMessage(**message)
                for message in self._memory_store.messages.get(session_id, [])
            ]
        documents = (
            self.client.collection(self.SESSIONS_COLLECTION)
            .document(session_id)
            .collection(self.MESSAGES_SUBCOLLECTION)
            .order_by("timestamp")
            .stream()
        )
        return [ConversationMessage(**document.to_dict()) for document in documents]

    def _list_state_history(self, session_id: str) -> List[StateHistoryEntry]:
        if self._memory_store is not None:
            return [
                StateHistoryEntry(**entry)
                for entry in self._memory_store.state_history.get(session_id, [])
            ]
        documents = (
            self.client.collection(self.SESSIONS_COLLECTION)
            .document(session_id)
            .collection(self.STATE_HISTORY_SUBCOLLECTION)
            .order_by("timestamp")
            .stream()
        )
        return [StateHistoryEntry(**document.to_dict()) for document in documents]

    def create_booking_id(self) -> str:
        return str(uuid4())
