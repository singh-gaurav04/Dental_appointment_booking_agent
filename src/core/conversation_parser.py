import json
import re
from datetime import datetime, time, timedelta
from typing import Optional

from dateutil import parser as date_parser

from src.schemas.common import ServiceType


CONFIRMATION_WORDS = {
    "yes",
    "yeah",
    "yep",
    "correct",
    "confirm",
    "confirmed",
    "that's right",
    "thats right",
    "sounds good",
    "sure",
    "ok",
    "okay",
}

NEGATION_WORDS = {
    "no",
    "nope",
    "not correct",
    "incorrect",
    "change",
    "wrong",
}

SERVICE_ALIASES = {
    ServiceType.CLEANING.value.lower(): ServiceType.CLEANING.value,
    "cleaning": ServiceType.CLEANING.value,
    "dental cleaning": ServiceType.CLEANING.value,
    ServiceType.ROOT_CANAL.value.lower(): ServiceType.ROOT_CANAL.value,
    "root canal": ServiceType.ROOT_CANAL.value,
    ServiceType.BRACES.value.lower(): ServiceType.BRACES.value,
    "braces": ServiceType.BRACES.value,
    ServiceType.WHITENING.value.lower(): ServiceType.WHITENING.value,
    "teeth whitening": ServiceType.WHITENING.value,
    "whitening": ServiceType.WHITENING.value,
}


def normalize_text(value: str) -> str:
    return re.sub(r"\s+", " ", value.strip().lower())


def is_confirmation(value: str) -> bool:
    normalized = normalize_text(value)
    return any(word in normalized for word in CONFIRMATION_WORDS)


def is_negation(value: str) -> bool:
    normalized = normalize_text(value)
    return any(word in normalized for word in NEGATION_WORDS)


def extract_name(value: str) -> Optional[str]:
    normalized = normalize_text(value)
    patterns = [
        r"(?:my name is|i am|i'm|this is)\s+([a-z][a-z\s'-]{1,50})",
        r"^([a-z][a-z\s'-]{1,50})$",
    ]
    for pattern in patterns:
        match = re.search(pattern, normalized)
        if match:
            name = match.group(1).strip().title()
            if len(name.split()) <= 4:
                return name
    words = value.strip().split()
    if 1 <= len(words) <= 4 and all(word.isalpha() for word in words):
        return " ".join(word.title() for word in words)
    return None


def extract_service(value: str) -> Optional[str]:
    normalized = normalize_text(value)
    for alias, service_name in SERVICE_ALIASES.items():
        if alias in normalized:
            return service_name
    return None


def extract_date(value: str, reference: Optional[datetime] = None) -> Optional[str]:
    reference = reference or datetime.now()
    normalized = normalize_text(value)
    if "today" in normalized:
        return reference.date().isoformat()
    if "tomorrow" in normalized:
        return (reference.date() + timedelta(days=1)).isoformat()
    weekday_match = re.search(
        r"(?:next\s+)?(monday|tuesday|wednesday|thursday|friday|saturday|sunday)",
        normalized,
    )
    if weekday_match:
        weekday_name = weekday_match.group(1)
        weekday_index = [
            "monday",
            "tuesday",
            "wednesday",
            "thursday",
            "friday",
            "saturday",
            "sunday",
        ].index(weekday_name)
        days_ahead = (weekday_index - reference.weekday() + 7) % 7
        if days_ahead == 0 or "next" in normalized:
            days_ahead = days_ahead or 7
        target_date = reference.date() + timedelta(days=days_ahead)
        return target_date.isoformat()
    try:
        parsed = date_parser.parse(value, fuzzy=True, default=reference)
        return parsed.date().isoformat()
    except (ValueError, TypeError, OverflowError):
        return None


def extract_time(value: str) -> Optional[str]:
    normalized = normalize_text(value)
    if normalized in {"morning", "afternoon", "evening"}:
        return None
    patterns = [
        r"\b(\d{1,2})(?::(\d{2}))?\s*(am|pm)\b",
        r"\b(\d{1,2}):(\d{2})\b",
    ]
    for pattern in patterns:
        match = re.search(pattern, normalized)
        if not match:
            continue
        hour = int(match.group(1))
        minute = int(match.group(2) or 0)
        meridiem = match.group(3) if len(match.groups()) >= 3 else None
        if meridiem == "pm" and hour < 12:
            hour += 12
        if meridiem == "am" and hour == 12:
            hour = 0
        if hour > 23 or minute > 59:
            return None
        return f"{hour:02d}:{minute:02d}"
    return None


def is_business_day(date_value: str) -> bool:
    parsed_date = datetime.fromisoformat(date_value).date()
    return parsed_date.weekday() < 5


def is_within_business_hours(time_value: str) -> bool:
    parsed_time = datetime.strptime(time_value, "%H:%M").time()
    opening_time = time(10, 0)
    closing_time = time(19, 0)
    return opening_time <= parsed_time <= closing_time


def build_datetime(date_value: str, time_value: str) -> datetime:
    return datetime.fromisoformat(f"{date_value}T{time_value}:00")


def format_confirmation_summary(
    patient_name: str,
    service: str,
    appointment_date: str,
    appointment_time: str,
) -> str:
    readable_date = datetime.fromisoformat(appointment_date).strftime("%A, %B %d")
    readable_time = datetime.strptime(appointment_time, "%H:%M").strftime("%I:%M %p")
    return (
        f"Just to confirm, your appointment is for {service} on "
        f"{readable_date} at {readable_time} under the name {patient_name}. "
        "Is that correct?"
    )


def available_services_text() -> str:
    services = ", ".join(service.value for service in ServiceType)
    return f"Our available services are: {services}. Which one would you like?"


def dumps_json(data: dict) -> str:
    return json.dumps(data)
