"""Firestore adapter restricted to the local emulator in this prototype."""

import os

import firebase_admin
from firebase_admin import credentials
from firebase_admin import firestore
from google.auth.credentials import AnonymousCredentials


class _EmulatorCredential(credentials.Base):
    """Anonymous credentials for the local Firestore Emulator only."""

    def get_credential(self):
        return AnonymousCredentials()


def get_firestore_client(project_id: str | None = None):
    emulator_host = os.getenv("FIRESTORE_EMULATOR_HOST")
    if not emulator_host:
        raise RuntimeError("Set FIRESTORE_EMULATOR_HOST; this prototype is emulator-only")
    project_id = project_id or os.getenv("FIREBASE_PROJECT_ID", "demo-flowblocks")
    app_name = f"flowblocks-emulator-{project_id}"
    try:
        app = firebase_admin.get_app(app_name)
    except ValueError:
        app = firebase_admin.initialize_app(
            credential=_EmulatorCredential(),
            options={"projectId": project_id},
            name=app_name,
        )
    return firestore.client(app=app)


def save_event(db, event: dict) -> None:
    db.collection("flow_events").document(event["event_id"]).set(event, merge=True)


def save_run(db, run: dict) -> None:
    db.collection("flow_runs").document(run["run_id"]).set(run, merge=True)


def get_run(db, run_id: str):
    snapshot = db.collection("flow_runs").document(run_id).get()
    return snapshot.to_dict() if snapshot.exists else None
