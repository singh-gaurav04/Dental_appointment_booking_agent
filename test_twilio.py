"""Test Twilio SMS connectivity. Run: python test_twilio.py"""

import argparse
import os
import sys

from twilio.rest import Client

from src.core.settings import get_settings, settings

get_settings.cache_clear()

DEFAULT_TO = os.getenv("TEST_SMS_TO", "+917479582593")


def mask_credential(value: str, visible_chars: int = 4) -> str:
    if len(value) <= visible_chars:
        return "*" * len(value)
    return f"{value[:visible_chars]}...{value[-visible_chars:]}"


def validate_credentials() -> bool:
    client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
    account = client.api.accounts(settings.TWILIO_ACCOUNT_SID).fetch()
    print("Account status:", account.status)
    print("Account friendly name:", account.friendly_name)
    return True


def send_test_sms(to_number: str) -> bool:
    from src.services.sms_service import SMSService

    sms_service = SMSService()
    response = sms_service.send_confirmation(
        patient_name="Test Patient",
        phone_number=to_number,
        service="dental cleaning",
        appointment_date="next Monday",
        appointment_time="2:00 PM",
    )
    print("SUCCESS: Test SMS sent.")
    print("To:", to_number)
    print("Message SID:", response.sid)
    print("Status:", response.status)
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description="Test Twilio SMS integration")
    parser.add_argument(
        "--to",
        default=DEFAULT_TO,
        help=f"Recipient phone in E.164 format (default: {DEFAULT_TO})",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate credentials only; do not send SMS",
    )
    args = parser.parse_args()

    print("Twilio account SID:", mask_credential(settings.TWILIO_ACCOUNT_SID))
    print("Twilio auth token:", mask_credential(settings.TWILIO_AUTH_TOKEN))
    print("Twilio from number:", settings.TWILIO_PHONE_NUMBER)

    try:
        validate_credentials()
        print("SUCCESS: Twilio credentials are valid.")
    except Exception as error:
        error_text = str(error)
        print("ERROR: Twilio credential check failed.")
        print(error_text)
        if "20003" in error_text or "Authenticate" in error_text:
            print()
            print("Fix: set TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN in .env")
        return 1

    if args.dry_run:
        print()
        print("Dry run only (no SMS sent).")
        return 0

    try:
        send_test_sms(args.to)
        return 0
    except Exception as error:
        error_text = str(error)
        print("ERROR: Failed to send test SMS.")
        print(error_text)
        if "21211" in error_text or "Invalid" in error_text and "To" in error_text:
            print()
            print("Fix: use a valid E.164 phone number, e.g. +917479582590")
        if "21608" in error_text or "unverified" in error_text.lower():
            print()
            print("Fix: Twilio trial accounts can only SMS verified numbers.")
            print("Add the recipient in Twilio Console -> Phone Numbers -> Verified Caller IDs")
        return 1


if __name__ == "__main__":
    sys.exit(main())
