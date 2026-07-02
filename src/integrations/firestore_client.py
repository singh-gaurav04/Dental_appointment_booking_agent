import firebase_admin
from firebase_admin import credentials, firestore

from src.core.settings import resolve_project_path, settings

_firestore_client = None


class FirestoreClient:

    def __init__(self):
        global _firestore_client
        if _firestore_client is not None:
            self.db = _firestore_client
            return
        service_account_path = resolve_project_path(
            settings.FIREBASE_SERVICE_ACCOUNT_FILE
        )
        if not service_account_path.exists():
            raise FileNotFoundError(
                f"Firebase service account file not found: {service_account_path}. "
                "Set FIREBASE_SERVICE_ACCOUNT_FILE in .env to your JSON key path."
            )
        credential = credentials.Certificate(str(service_account_path))
        if not firebase_admin._apps:
            firebase_admin.initialize_app(
                credential,
                {"projectId": settings.FIREBASE_PROJECT_ID},
            )
        try:
            _firestore_client = firestore.client()
        except Exception as error:
            message = str(error)
            if "SERVICE_DISABLED" in message or "Firestore API has not been used" in message:
                raise RuntimeError(
                    f"Firestore is not enabled for project '{settings.FIREBASE_PROJECT_ID}'. "
                    "Create a Firestore database in Firebase Console, or enable Cloud Firestore API: "
                    f"https://console.developers.google.com/apis/api/firestore.googleapis.com/overview?project={settings.FIREBASE_PROJECT_ID}"
                ) from error
            raise
        self.db = _firestore_client

    def collection(self, name: str):
        return self.db.collection(name)
