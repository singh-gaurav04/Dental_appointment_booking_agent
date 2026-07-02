import json
from typing import Any, Dict, List, Optional

from src.core.prompts import SYSTEM_PROMPT
from src.schemas.conversation import ConversationState
from src.services.conversation_service import ConversationService
from src.services.firestore_service import FirestoreService


class WebhookService:

    def __init__(self):
        self.conversation_service = ConversationService()
        self.firestore_service = FirestoreService()

    async def process(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        message = payload.get("message", {})
        event_type = message.get("type", "")
        if event_type == "assistant-request":
            return await self.handle_assistant_request(message)
        if event_type in {"tool-calls", "function-call"}:
            return await self.handle_tool_calls(message)
        if event_type == "status-update":
            return await self.handle_status(message)
        if event_type == "transcript" or event_type.startswith("transcript"):
            return await self.handle_transcript(message)
        if event_type == "end-of-call-report":
            return await self.handle_end_of_call(message)
        if event_type == "conversation-update":
            return await self.handle_conversation_update(message)
        return {"success": True}

    async def handle_assistant_request(self, message: Dict[str, Any]) -> Dict[str, Any]:
        call = message.get("call", {})
        session_id = call.get("id", "")
        caller_number = self._extract_caller_number(call)
        await self.conversation_service.initialize_session(session_id, caller_number)
        return {
            "assistant": {
                "name": "SmileCare Receptionist",
                "firstMessage": self.conversation_service.get_welcome_message(),
                "model": {
                    "provider": "openai",
                    "model": "gpt-4o",
                    "temperature": 0.2,
                    "messages": [
                        {"role": "system", "content": SYSTEM_PROMPT},
                    ],
                    "tools": [
                        {
                            "type": "function",
                            "function": self._process_booking_step_tool(),
                        },
                        {
                            "type": "function",
                            "function": self._book_appointment_tool(),
                        },
                    ],
                },
                "serverMessages": [
                    "tool-calls",
                    "status-update",
                    "transcript",
                    "end-of-call-report",
                    "conversation-update",
                ],
            }
        }

    async def handle_tool_calls(self, message: Dict[str, Any]) -> Dict[str, Any]:
        call = message.get("call", {})
        session_id = call.get("id", "")
        caller_number = self._extract_caller_number(call)
        tool_calls = self._extract_tool_calls(message)
        results: List[Dict[str, str]] = []
        for tool_call in tool_calls:
            tool_name = tool_call.get("name", "")
            tool_call_id = tool_call.get("id", "")
            parameters = tool_call.get("parameters", {})
            if isinstance(parameters, str):
                parameters = json.loads(parameters)
            result = await self.conversation_service.handle_tool_call(
                tool_name=tool_name,
                parameters=parameters,
                session_id=session_id,
                caller_number=caller_number,
            )
            results.append(
                {
                    "name": tool_name,
                    "toolCallId": tool_call_id,
                    "result": result,
                }
            )
        return {"results": results}

    async def handle_status(self, message: Dict[str, Any]) -> Dict[str, Any]:
        call = message.get("call", {})
        session_id = call.get("id", "")
        caller_number = self._extract_caller_number(call)
        status = message.get("status", "")
        if status in {"queued", "ringing", "in-progress"}:
            await self.conversation_service.initialize_session(session_id, caller_number)
        if status == "ended" and session_id:
            session = self.firestore_service.get_session(session_id)
            if session and session.state != ConversationState.BOOKED:
                self.firestore_service.update_session(
                    session_id=session_id,
                    updates={"state": ConversationState.ENDED.value},
                    from_state=session.state,
                    to_state=ConversationState.ENDED,
                    note="Call ended before booking completed",
                )
        return {"status": "received"}

    async def handle_transcript(self, message: Dict[str, Any]) -> Dict[str, Any]:
        transcript_type = message.get("transcriptType", "final")
        if transcript_type != "final" and not str(message.get("type", "")).endswith('final"'):
            return {"logged": False}
        call = message.get("call", {})
        session_id = call.get("id", "")
        caller_number = self._extract_caller_number(call)
        transcript = message.get("transcript", "")
        role = message.get("role", "user")
        if not session_id or not transcript:
            return {"logged": False}
        self.firestore_service.get_or_create_session(session_id, caller_number)
        self.firestore_service.log_message(
            session_id=session_id,
            role=role,
            message=transcript,
        )
        return {"logged": True}

    async def handle_end_of_call(self, message: Dict[str, Any]) -> Dict[str, Any]:
        call = message.get("call", {})
        session_id = call.get("id", "")
        artifact = message.get("artifact", {})
        transcript = artifact.get("transcript", "")
        if session_id and transcript:
            self.firestore_service.log_message(
                session_id=session_id,
                role="system",
                message=f"End of call report: {transcript}",
            )
        return {"received": True}

    async def handle_conversation_update(self, message: Dict[str, Any]) -> Dict[str, Any]:
        messages = message.get("messages", [])
        call = message.get("call", {})
        session_id = call.get("id", "")
        if not session_id:
            return {"logged": False}
        for entry in messages:
            role = entry.get("role", "unknown")
            content = entry.get("message") or entry.get("content", "")
            if content:
                self.firestore_service.log_message(
                    session_id=session_id,
                    role=role,
                    message=content,
                )
        return {"logged": True}

    def _extract_caller_number(self, call: Dict[str, Any]) -> str:
        customer = call.get("customer", {})
        return customer.get("number", "unknown")

    def _extract_tool_calls(self, message: Dict[str, Any]) -> List[Dict[str, Any]]:
        if message.get("type") == "function-call":
            function_call = message.get("functionCall", {})
            return [
                {
                    "id": function_call.get("id", "legacy-function-call"),
                    "name": function_call.get("name", ""),
                    "parameters": function_call.get("parameters", {}),
                }
            ]
        tool_calls: List[Dict[str, Any]] = []
        for entry in message.get("toolCallList", []):
            tool_calls.append(
                {
                    "id": entry.get("id", ""),
                    "name": entry.get("name", ""),
                    "parameters": entry.get("parameters", {}),
                }
            )
        for entry in message.get("toolWithToolCallList", []):
            tool_call = entry.get("toolCall", {})
            tool_calls.append(
                {
                    "id": tool_call.get("id", ""),
                    "name": entry.get("name", tool_call.get("name", "")),
                    "parameters": tool_call.get("parameters", {}),
                }
            )
        return tool_calls

    def _process_booking_step_tool(self) -> Dict[str, Any]:
        return {
            "name": "process_booking_step",
            "description": (
                "Process each caller message through the booking flow. "
                "Always call this with the latest user message."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "user_message": {
                        "type": "string",
                        "description": "The latest message spoken by the caller.",
                    }
                },
                "required": ["user_message"],
            },
        }

    def _book_appointment_tool(self) -> Dict[str, Any]:
        return {
            "name": "book_appointment",
            "description": (
                "Finalize the appointment after the caller confirms all details."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "patient_name": {"type": "string"},
                    "service": {"type": "string"},
                    "appointment_date": {"type": "string"},
                    "appointment_time": {"type": "string"},
                    "confirmation": {"type": "string"},
                },
            },
        }
