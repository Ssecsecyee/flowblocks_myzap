"""Sequential Notion then Slack router with Firestore run tracking."""

from ..models import RunRecord, utc_now
from ..storage.firestore import save_event, save_run


def run_event(db, event, notion_step, slack_step) -> dict:
    event_data = event.to_dict() if hasattr(event, "to_dict") else event
    run_id = event_data["event_id"].replace(":", "_")
    run = RunRecord(run_id=run_id, event_id=event_data["event_id"], status="running", current_step="notion")
    save_event(db, event_data)
    save_run(db, run.to_dict())
    try:
        notion_result = notion_step(event_data)
        run.steps["notion"] = {"status": "succeeded", "page_id": notion_result.get("id")}
        run.current_step = "slack"
        run.updated_at = utc_now()
        save_run(db, run.to_dict())
        slack_result = slack_step(event_data, notion_result)
        run.steps["slack"] = {"status": "succeeded", "message_ts": slack_result.get("ts")}
        run.status, run.current_step = "succeeded", "complete"
    except Exception as exc:
        run.status, run.error = "failed", str(exc)
        run.steps.setdefault(run.current_step, {})["status"] = "failed"
    run.updated_at = utc_now()
    save_run(db, run.to_dict())
    return run.to_dict()
