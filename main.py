from fastapi import FastAPI
from api import auth, users, events, join, uploader
from api import feedbacks
from db.mongodb import db
app = FastAPI()
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(events.router)
app.include_router(join.router)
app.include_router(feedbacks.router)
app.include_router(uploader.router)


events_collection = db["events"]
@app.get("/")
async def root():
    return {"message": "Hello World"}


@app.get("/hello/{name}")
async def say_hello(name: str):
    return {"message": f"Hello {name}"}

# @app.on_event("startup")
# def create_geo_index():
#     events_collection.create_index([("location", "2dsphere")])