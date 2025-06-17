from datetime import datetime

def serialize_event(event: dict) -> dict:
    event["id"] = str(event.pop("_id", ""))
    if "created_at" in event and isinstance(event["created_at"], datetime):
        event["created_at"] = event["created_at"].isoformat()
    return event

