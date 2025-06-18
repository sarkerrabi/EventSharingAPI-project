from fastapi import APIRouter, Depends, HTTPException
from datetime import datetime
from bson import ObjectId
from db.mongodb import db
from schemas.feedback import FeedbackCreate
from core.security import get_current_user
from models.event import serialize_event

router = APIRouter(tags=["feedbacks"])
events_collection = db["events"]
participants_collection = db["event_participants"]

@router.post("/events/{event_id}/feedback")
def submit_feedback(event_id: str, feedback: FeedbackCreate, current_user=Depends(get_current_user)):
    try:
        obj_id = ObjectId(event_id)
    except:
        raise HTTPException(status_code=400, detail="Invalid event ID")

    joined = participants_collection.find_one({
        "event_id": obj_id,
        "user_email": current_user["email"]
    })
    if not joined:
        raise HTTPException(status_code=403, detail="You must join the event to leave feedback")

    data = feedback.dict()
    data.update({
        "event_id": obj_id,
        "user_email": current_user["email"],
        "submitted_at": datetime.utcnow()
    })

    result = db["feedbacks"].insert_one(data)
    return {
        "status": "success",
        "message": "Feedback submitted",
        "data": {"feedback_id": str(result.inserted_id)}
    }


@router.get("/events/{event_id}/feedback")
def get_feedback(event_id: str, current_user=Depends(get_current_user)):
    try:
        obj_id = ObjectId(event_id)
    except:
        raise HTTPException(status_code=400, detail="Invalid event ID")

    event = events_collection.find_one({"_id": obj_id})
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")

    feedbacks = list(db["feedbacks"].find({"event_id": obj_id}))
    is_admin = current_user.get("role") == "admin"

    visible_emails = [fb["user_email"] for fb in feedbacks if not fb.get("anonymous", False)]
    users_map = {
        user["email"]: user
        for user in db["users"].find({"email": {"$in": visible_emails}})
    }

    results = []
    for fb in feedbacks:
        item = {
            "rating": fb["rating"],
            "comment": fb.get("comment"),
            "image_url": fb.get("image_url"),
            "submitted_at": fb["submitted_at"].isoformat() if isinstance(fb["submitted_at"], datetime) else fb["submitted_at"]
        }

        # Include identity if admin OR feedback is not anonymous
        if is_admin or not fb.get("anonymous", False):
            email = fb["user_email"]
            user = users_map.get(email, {})
            item["user_email"] = email
            item["user_name"] = user.get("name", "Unknown")

        results.append(item)

    return {
        "status": "success",
        "message": "Event feedback loaded",
        "data": {
            "event": serialize_event(event),
            "feedback": results
        }
    }
