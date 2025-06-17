from fastapi import APIRouter, Depends, HTTPException
from bson import ObjectId
from datetime import datetime

from db.mongodb import db
from core.security import get_current_user
from models.event import serialize_event

router = APIRouter()
events_collection = db["events"]
participants_collection = db["event_participants"]


@router.post("/events/{event_id}/join")
def join_event(event_id: str, current_user=Depends(get_current_user)):
    try:
        event_obj_id = ObjectId(event_id)
    except:
        raise HTTPException(status_code=400, detail="Invalid event ID")

    event = events_collection.find_one({"_id": event_obj_id})
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")

    existing = participants_collection.find_one({
        "event_id": event_obj_id,
        "user_email": current_user["email"]
    })
    if existing:
        return {
            "status": "success",
            "message": "You already joined this event",
            "data": {"ticket_id": str(existing["_id"])}
        }

    record = {
        "event_id": event_obj_id,
        "user_email": current_user["email"],
        "joined_at": datetime.utcnow()
    }
    result = participants_collection.insert_one(record)

    return {
        "status": "success",
        "message": "Successfully joined event",
        "data": {"ticket_id": str(result.inserted_id)}
    }


@router.get("/users/me/joined-events")
def get_joined_events(current_user=Depends(get_current_user)):
    user_email = current_user["email"]
    joins = list(participants_collection.find({"user_email": user_email}))
    event_ids = [j["event_id"] for j in joins]

    events = list(events_collection.find({"_id": {"$in": event_ids}}))
    items = [serialize_event(e) for e in events]

    return {
        "status": "success",
        "message": "Your joined events",
        "data": items
    }
