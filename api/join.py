from fastapi import APIRouter, Depends, HTTPException
from bson import ObjectId
from datetime import datetime

from db.mongodb import db
from core.security import get_current_user
from models.event import serialize_event

router = APIRouter(tags=["joining"])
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

    try:
        result = participants_collection.insert_one(record)
    except Exception:
        raise HTTPException(status_code=500, detail="Failed to join event")

    return {
        "status": "success",
        "message": "Successfully joined event",
        "data": {"ticket_id": str(result.inserted_id)}
    }


@router.get("/users/me/joined-events")
def get_joined_events(
    page: int = 1,
    limit: int = 10,
    current_user=Depends(get_current_user)
):
    if page < 1 or limit < 1:
        raise HTTPException(status_code=400, detail="page and limit must be >= 1")

    user_email = current_user["email"]
    joins = list(participants_collection.find({"user_email": user_email}))
    event_ids = [j["event_id"] for j in joins]

    skip = (page - 1) * limit
    total = events_collection.count_documents({"_id": {"$in": event_ids}})
    events = list(events_collection.find({"_id": {"$in": event_ids}}).skip(skip).limit(limit))
    items = [serialize_event(e) for e in events]

    return {
        "status": "success",
        "message": "Your joined events",
        "data": {
            "events": items,
            "pagination": {
                "total": total,
                "page": page,
                "limit": limit,
                "pages": (total + limit - 1) // limit
            }
        }
    }

@router.get("/events/{event_id}/attendees")
def list_attendees(event_id: str, current_user=Depends(get_current_user)):
    try:
        obj_id = ObjectId(event_id)
    except:
        raise HTTPException(status_code=400, detail="Invalid event ID")

    event = events_collection.find_one({"_id": obj_id})
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")

    is_admin = current_user.get("role") == "admin"
    is_creator = event["creator"] == current_user["email"]

    if not (is_admin or is_creator):
        raise HTTPException(status_code=403, detail="You do not have permission to view attendees")

    joins = list(participants_collection.find({"event_id": obj_id}))
    user_emails = [j["user_email"] for j in joins]

    users_data = {
        user["email"]: user
        for user in db["users"].find({"email": {"$in": user_emails}})
    }

    attendees = []
    for j in joins:
        email = j["user_email"]
        user = users_data.get(email, {})

        if is_admin:
            attendees.append({
                "ticket_id": str(j["_id"]),
                "email": email,
                "name": user.get("name", "Unknown"),
                "address": user.get("address", "Unknown"),
                "joined_at": j["joined_at"].isoformat() if isinstance(j["joined_at"], datetime) else j["joined_at"]
            })
        elif is_creator:
            attendees.append({
                "ticket_id": str(j["_id"]),
                "email": email,
                "name": user.get("name", "Unknown")
            })

    return {
        "status": "success",
        "message": f"List of attendees for event",
        "data": {
            "event": serialize_event(event),
            "attendees": attendees
        }
    }