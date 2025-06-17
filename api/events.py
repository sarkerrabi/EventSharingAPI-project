from fastapi import APIRouter, HTTPException, Depends, status, Query
from fastapi.security import OAuth2PasswordBearer
from bson import ObjectId
from core.security import get_current_user
from db.mongodb import db
from schemas.event import EventCreate, EventUpdate
from datetime import datetime

router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/login")
events_collection = db["events"]


from datetime import datetime

def serialize_event(event: dict) -> dict:
    event["id"] = str(event.pop("_id", ""))
    if "created_at" in event and isinstance(event["created_at"], datetime):
        event["created_at"] = event["created_at"].isoformat()
    return event

@router.post("/events/create_event", status_code=201)
def create_event(event: EventCreate, current_user=Depends(get_current_user)):
    event_dict = event.dict()
    event_dict["creator"] = current_user["email"]
    event_dict["created_at"] = datetime.utcnow()

    result = events_collection.insert_one(event_dict)
    new_event = events_collection.find_one({"_id": result.inserted_id})
    new_event["id"] = str(new_event.pop("_id"))
    if "created_at" in new_event and isinstance(new_event["created_at"], datetime):
        new_event["created_at"] = new_event["created_at"].isoformat()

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


@router.get("/events")
def list_events(page: int = 1, limit: int = 10, user: str | None = Query(default=None)):
    if page < 1 or limit < 1:
        raise HTTPException(status_code=400, detail="page and limit must be >= 1")

    query = {"creator": user} if user else {}
    skip = (page - 1) * limit
    total = events_collection.count_documents(query)
    events_cursor = events_collection.find(query).skip(skip).limit(limit)

    events = [serialize_event(e) for e in events_cursor]  # ✅ serialize each event

    return {
        "status": "success",
        "message": "List of events",
        "data": {
            "events": events,
            "pagination": {
                "total": total,
                "page": page,
                "limit": limit,
                "pages": (total + limit - 1) // limit
            }
        }
    }


@router.get("/events/discover")
def discover_events(
    city: str | None = Query(None),
    category: str | None = Query(None),
    tag: str | None = Query(None),  # single tag filter
    page: int = 1,
    limit: int = 10
):
    if page < 1 or limit < 1:
        raise HTTPException(status_code=400, detail="page and limit must be >= 1")

    query = {}
    if city:
        query["city"] = city
    if category:
        query["category"] = category
    if tag:
        query["tags"] = tag  # tag must match exactly

    skip = (page - 1) * limit
    total = events_collection.count_documents(query)
    events = list(events_collection.find(query).skip(skip).limit(limit))

    for event in events:
        event["id"] = str(event.pop("_id"))
        if "created_at" in event and isinstance(event["created_at"], datetime):
            event["created_at"] = event["created_at"].isoformat()

    return {
        "status": "success",
        "message": "Filtered events",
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