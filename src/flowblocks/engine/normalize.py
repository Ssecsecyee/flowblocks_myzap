"""Convert Forms responses into a stable FlowEvent envelope."""

from datetime import datetime, timezone
from ..models import FlowEvent


def make_event(form_id: str, response: dict, question_map: dict[str, str]) -> FlowEvent:
    response_id = response.get("responseId")
    if not form_id or not response_id:
        raise ValueError("form_id and responseId are required")
    answers = {}
    for question_id, answer in response.get("answers", {}).items():
        values = [item.get("value", "") for item in answer.get("textAnswers", {}).get("answers", [])]
        files = answer.get("fileUploadAnswers", {}).get("answers", [])
        answers[question_map.get(question_id, question_id)] = values if values else files
    return FlowEvent(
        event_id=f"google_forms:{form_id}:{response_id}", source="google_forms",
        event_type="form.response.submitted",
        occurred_at=response.get("lastSubmittedTime") or datetime.now(timezone.utc).isoformat(),
        data={"form_id": form_id, "response_id": response_id, "answers": answers},
        metadata={"create_time": response.get("createTime"), "respondent_email": response.get("respondentEmail")},
    )
