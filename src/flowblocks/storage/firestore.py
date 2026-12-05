"""Firestore adapter restricted to the local emulator in this prototype."""

import os

import firebase_admin
from firebase_admin import firestore


def get_firestore_client(project_id: str | None = None):
    if not os.getenv("FIRESTORE_EMULATOR_HOST"):
        raise RuntimeError("Set FIRESTORE_EMULATOR_HOST; this prototype is emulator-only")
    project_id = project_id or os.getenv("FIREBASE_PROJECT_ID", "demo-flowblocks")
    try:
        firebase_admin.get_app()
    except ValueError:
        firebase_admin.initialize_app(options={"projectId": project_id})
    return firestore.client()


def save_event(db, event: dict) -> None:
    db.collection("flow_events").document(event["event_id"]).set(event, merge=True)


def save_run(db, run: dict) -> None:
    db.collection("flow_runs").document(run["run_id"]).set(run, merge=True)


def get_run(db, run_id: str):
    snapshot = db.collection("flow_runs").document(run_id).get()
    return snapshot.to_dict() if snapshot.exists else None
