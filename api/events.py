from fastapi import APIRouter, HTTPException, Depends, status
from fastapi.security import OAuth2PasswordBearer
from bson import ObjectId
from core.security import get_current_user
from db.mongodb import db
from schemas.event import EventCreate, EventUpdate
from datetime import datetime

router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/login")
events_collection = db["events"]


@router.post("/events/create_event", status_code=201)
def create_event(event: EventCreate, current_user=Depends(get_current_user)):
    event_dict = event.dict()
    event_dict["creator"] = current_user["email"]  # or current_user["id"]
    event_dict["created_at"] = datetime.utcnow()

    result = events_collection.insert_one(event_dict)
    new_event = events_collection.find_one({"_id": result.inserted_id})

    # Convert MongoDB ObjectId to string
    new_event["id"] = str(new_event.pop("_id"))

    return {
        "status": "success",
        "message": "Event created successfully",
        "data": new_event
    }

@router.get("/events/{event_id}")
def get_event(event_id: str):
    if not ObjectId.is_valid(event_id):
        raise HTTPException(status_code=400, detail="Invalid event ID")

    event = events_collection.find_one({"_id": ObjectId(event_id)})
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")

    event["id"] = str(event.pop("_id"))

    return {
        "status": "success",
        "message": "Event retrieved successfully",
        "data": event
    }

@router.put("/events/{event_id}")
def update_event(event_id: str, update: EventUpdate, current_user=Depends(get_current_user)):
    event = events_collection.find_one({"_id": ObjectId(event_id)})
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    if event["creator"] != current_user:
        raise HTTPException(status_code=403, detail="Not authorized")

    events_collection.update_one(
        {"_id": ObjectId(event_id)},
        {"$set": update.dict(exclude_unset=True)}
    )

    return {
        "status": "success",
        "message": "Event updated successfully"
    }


@router.delete("/events/{event_id}", status_code=204)
def delete_event(event_id: str, current_user=Depends(get_current_user)):
    event = events_collection.find_one({"_id": ObjectId(event_id)})
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    if event["creator"] != current_user:
        raise HTTPException(status_code=403, detail="Not authorized")

    events_collection.delete_one({"_id": ObjectId(event_id)})
    return {
        "status": "success",
        "message": "Event deleted"
    }


router.get("/events")
def list_events(page: int = 1, limit: int = 10):
    if page < 1 or limit < 1:
        raise HTTPException(status_code=400, detail="page and limit must be >= 1")

    skip = (page - 1) * limit
    total = events_collection.count_documents({})
    events = list(events_collection.find().skip(skip).limit(limit))

    for e in events:
        e["id"] = str(e.pop("_id"))
        e["id"] = str(e["_id"])
        del e["_id"]

    return {
        "status": "success",
        "message": "List of events",
        "data": {
            "items": events,
            "pagination": {
                "total": total,
                "page": page,
                "limit": limit,
                "pages": (total + limit - 1) // limit
            }
        }
    }