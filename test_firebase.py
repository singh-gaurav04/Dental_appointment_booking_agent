"""Test Firestore connectivity. Run: python test_firebase.py"""

from src.core.settings import get_settings, settings

get_settings.cache_clear()


def main() -> None:
    print("Firebase project:", settings.FIREBASE_PROJECT_ID)
    print("Service account file:", settings.FIREBASE_SERVICE_ACCOUNT_FILE)
    print("In-memory store:", settings.USE_IN_MEMORY_STORE)
    if settings.USE_IN_MEMORY_STORE:
        print("SKIP: USE_IN_MEMORY_STORE=true (not using real Firestore)")
        return
    try:
        from src.services.firestore_service import FirestoreService

        firestore_service = FirestoreService()
        session = firestore_service.create_session("connectivity-test", "+15555550100")
        firestore_service.log_message(
            session_id=session.session_id,
            role="system",
            message="Firestore connectivity test",
        )
        print("SUCCESS: Firestore is working.")
        print("Session ID:", session.session_id)
    except FileNotFoundError as error:
        print("ERROR: Service account file missing.")
        print(error)
        print("Fix: set FIREBASE_SERVICE_ACCOUNT_FILE in .env to your JSON key path.")
    except Exception as error:
        error_text = str(error)
        print("ERROR:", error_text)
        if "SERVICE_DISABLED" in error_text or "Firestore API has not been used" in error_text:
            print()
            print("Fix:")
            print("1. Open https://console.firebase.google.com")
            print(f"2. Select project: {settings.FIREBASE_PROJECT_ID}")
            print("3. Build -> Firestore Database -> Create database")
            print("4. Or enable API:")
            print(
                f"   https://console.developers.google.com/apis/api/firestore.googleapis.com/overview?project={settings.FIREBASE_PROJECT_ID}"
            )
            print("5. Wait 2-3 minutes, then run this script again.")


if __name__ == "__main__":
    main()
