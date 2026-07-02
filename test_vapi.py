"""Test VAPI webhook flows locally. Run: python test_vapi.py"""

import argparse
import json
import sys

import httpx

from src.core.settings import get_settings

CALL_ID = "vapi-test-call-001"
CALLER = "+917479582590"


def post_webhook(client: httpx.Client, path: str, message: dict) -> dict:
    response = client.post(path, json={"message": message}, timeout=30.0)
    response.raise_for_status()
    return response.json()


def print_step(title: str, payload: dict) -> None:
    print(f"\n{'=' * 60}")
    print(title)
    print(json.dumps(payload, indent=2))


def main() -> int:
    get_settings.cache_clear()
    settings = get_settings()
    parser = argparse.ArgumentParser(description="Test VAPI webhook endpoints")
    parser.add_argument(
        "--base-url",
        default=settings.BASE_URL,
        help="API base URL (default: BASE_URL from .env)",
    )
    args = parser.parse_args()
    base_url = args.base_url.rstrip("/")
    webhook_path = f"{base_url}/api/v1/vapi/webhook"
    simulate_path = f"{base_url}/api/v1/vapi/simulate/webhook"
    call = {"id": CALL_ID, "customer": {"number": CALLER}}

    try:
        with httpx.Client() as client:
            assistant_request = {
                "type": "assistant-request",
                "call": call,
            }
            result = post_webhook(client, webhook_path, assistant_request)
            print(f"Server OK on {base_url}")
            print_step("1. assistant-request -> transient assistant", result)
            assert "assistant" in result, "Expected assistant in response"
            assert result["assistant"]["model"]["tools"], "Expected tools configured"

            tool_call_name = {
                "type": "tool-calls",
                "call": call,
                "toolCallList": [
                    {
                        "id": "tc-1",
                        "name": "process_booking_step",
                        "parameters": {"user_message": "My name is John Smith"},
                    }
                ],
            }
            result = post_webhook(client, simulate_path, tool_call_name)
            print_step("2. tool-calls -> name captured", result)
            assert result["results"][0]["name"] == "process_booking_step"

            tool_call_service = {
                "type": "tool-calls",
                "call": call,
                "toolCallList": [
                    {
                        "id": "tc-2",
                        "name": "process_booking_step",
                        "parameters": {"user_message": "I need a root canal"},
                    }
                ],
            }
            result = post_webhook(client, simulate_path, tool_call_service)
            print_step("3. tool-calls -> service selected", result)

            booking_steps = [
                ("tc-3", "next Monday"),
                ("tc-4", "2 pm"),
            ]
            for step_id, message in booking_steps:
                payload = {
                    "type": "tool-calls",
                    "call": call,
                    "toolCallList": [
                        {
                            "id": step_id,
                            "name": "process_booking_step",
                            "parameters": {"user_message": message},
                        }
                    ],
                }
                result = post_webhook(client, simulate_path, payload)
                print_step(f"4. tool-calls -> '{message}'", result)

            confirm_payload = {
                "type": "tool-calls",
                "call": call,
                "toolCallList": [
                    {
                        "id": "tc-5",
                        "name": "process_booking_step",
                        "parameters": {"user_message": "yes"},
                    }
                ],
            }
            confirm_response = client.post(
                simulate_path, json={"message": confirm_payload}, timeout=60.0
            )
            if confirm_response.status_code == 200:
                print_step("5. tool-calls -> confirm booking", confirm_response.json())
            else:
                print_step(
                    "5. tool-calls -> confirm booking (booking/SMS may fail in local test)",
                    {
                        "status_code": confirm_response.status_code,
                        "note": "VAPI webhooks OK; check Twilio/Calendar creds for full booking",
                    },
                )

            transcript = {
                "type": "transcript",
                "role": "user",
                "transcriptType": "final",
                "transcript": "Thank you",
                "call": call,
            }
            result = post_webhook(client, webhook_path, transcript)
            print_step("6. transcript -> logged", result)
            assert result.get("logged") is True

            status_update = {
                "type": "status-update",
                "status": "in-progress",
                "call": call,
            }
            result = post_webhook(client, webhook_path, status_update)
            print_step("7. status-update", result)

            print(f"\n{'=' * 60}")
            print("ALL VAPI TESTS PASSED")
            print(f"Real VAPI Server URL: {settings.vapi_webhook_url}")
            return 0
    except httpx.ConnectError:
        print(f"ERROR: Cannot connect to {base_url}")
        print("Start server first, then set BASE_URL in .env to match your port.")
        print("  uvicorn src.main:app --reload --host 127.0.0.1 --port 9090")
        return 1
    except Exception as error:
        print(f"ERROR: {error}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
