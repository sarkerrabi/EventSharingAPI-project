from fastapi import APIRouter, HTTPException, Depends, status, Query
from fastapi.security import OAuth2PasswordBearer
from bson import ObjectId
from core.security import get_current_user
from db.mongodb import db
from schemas.event import EventCreate, EventUpdate
from datetime import datetime
from fastapi.encoders import jsonable_encoder

router = APIRouter(prefix="/events")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/login")
events_collection = db["events"]


# --- HELPER FUNCTION ---
# Centralized function to handle data serialization consistently
def serialize_event(event: dict) -> dict:
    """
    Converts MongoDB _id to a string 'id' and formats datetime objects.
    """
    if "_id" in event:
        event["id"] = str(event.pop("_id"))
    if "created_at" in event and isinstance(event["created_at"], datetime):
        event["created_at"] = event["created_at"].isoformat()
    return event


# --- ROUTE ORDERING: STATIC PATHS FIRST ---
# Routes with fixed paths like '/create_event' must come before
# dynamic paths like '/{event_id}' to be matched correctly.

@router.post("/create_event", status_code=201)
def create_event(event: EventCreate, current_user: dict = Depends(get_current_user)):
    event_dict = event.dict()
    event_dict["creator"] = current_user.get("email")  # Use .get() for safety
    event_dict["created_at"] = datetime.utcnow()

    if event.latitude is not None and event.longitude is not None:
        event_dict["location"] = {
            "type": "Point",
            "coordinates": [event.longitude, event.latitude]
        }

    # jsonable_encoder handles datetime conversion for MongoDB
    encoded_event = jsonable_encoder(event_dict)

    result = events_collection.insert_one(encoded_event)
    new_event = events_collection.find_one({"_id": result.inserted_id})

    return {
        "status": "success",
        "message": "Event created successfully",
        "data": serialize_event(new_event)  # Use the helper for consistent output
    }


@router.get("/all_events", status_code=200)
def list_events(page: int = 1, limit: int = 10, user: str | None = Query(default=None)):
    if page < 1 or limit < 1:
        raise HTTPException(status_code=400, detail="Page and limit must be >= 1")

    query = {"creator": user} if user else {}
    skip = (page - 1) * limit
    total = events_collection.count_documents(query)
    events_cursor = events_collection.find(query).skip(skip).limit(limit)

    # Use the helper for each event in the list
    events = [serialize_event(e) for e in events_cursor]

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


@router.get("/discover")
def discover_events(
        city: str | None = Query(None),
        category: str | None = Query(None),
        tag: str | None = Query(None),
        country: str | None = Query(None),
        page: int = 1,
        limit: int = 10
):
    if page < 1 or limit < 1:
        raise HTTPException(status_code=400, detail="Page and limit must be >= 1")

    query = {}
    if city:
        query["city"] = city
    if category:
        query["category"] = category
    if country:
        query["country"] = country
    if tag:
        query["tags"] = tag

    skip = (page - 1) * limit
    total = events_collection.count_documents(query)
    events_cursor = events_collection.find(query).skip(skip).limit(limit)

    # Use the helper here as well for consistency
    events = [serialize_event(e) for e in events_cursor]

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

@router.get("/recommend")
def recommend_events(current_user=Depends(get_current_user)):
    preferences = current_user.get("preferences", [])
    city = current_user.get("city", None)

    if not preferences and not city:
        return {
            "status": "success",
            "message": "No preferences or city found for recommendation",
            "data": []
        }

    query = {"$or": []}
    if preferences:
        query["$or"].append({"category": {"$in": preferences}})
    if city:
        query["$or"].append({"city": city})

    events = list(events_collection.find(query).limit(10))
    items = [serialize_event(e) for e in events]

    return {
        "status": "success",
        "message": "Recommended events based on your profile",
        "data": items
    }


# --- DYNAMIC PATHS LAST ---
# Routes with path parameters like {event_id} should be defined after all
# the static routes in this file.

@router.get("/{event_id}")
def get_event(event_id: str):
    if not ObjectId.is_valid(event_id):
        raise HTTPException(status_code=400, detail="Invalid event ID")

    event = events_collection.find_one({"_id": ObjectId(event_id)})
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")

    return {
        "status": "success",
        "message": "Event retrieved successfully",
        "data": serialize_event(event)  # Use the helper
    }


@router.put("/{event_id}")
def update_event(event_id: str, update: EventUpdate, current_user: dict = Depends(get_current_user)):
    if not ObjectId.is_valid(event_id):
        raise HTTPException(status_code=400, detail="Invalid event ID")

    event = events_collection.find_one({"_id": ObjectId(event_id)})
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    if event.get("creator") != current_user.get("email"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this event"
        )

    update_data = update.dict(exclude_unset=True)
    if not update_data:
        raise HTTPException(status_code=400, detail="No update data provided")

    events_collection.update_one(
        {"_id": ObjectId(event_id)},
        {"$set": update_data}
    )

    updated_event = events_collection.find_one({"_id": ObjectId(event_id)})

    return {
        "status": "success",
        "message": "Event updated successfully",
        "data": serialize_event(updated_event)
    }


@router.delete("/{event_id}", status_code=status.HTTP_200_OK)
def delete_event(event_id: str, current_user: dict = Depends(get_current_user)):
    if not ObjectId.is_valid(event_id):
        raise HTTPException(status_code=400, detail="Invalid event ID")

    event = events_collection.find_one({"_id": ObjectId(event_id)})
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    if event.get("creator") != current_user.get("email"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this event"
        )

    result = events_collection.delete_one({"_id": ObjectId(event_id)})

    if result.deleted_count == 1:
        return {
            "status": "success",
            "message": "Event deleted successfully"
        }

    # This case might happen in a race condition
    raise HTTPException(status_code=404, detail="Event not found for deletion")