from fastapi import FastAPI
from api import auth, users, events, join
from api import feedbacks

app = FastAPI()
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(events.router)
app.include_router(join.router)
app.include_router(feedbacks.router)



@app.get("/")
async def root():
    return {"message": "Hello World"}


@app.get("/hello/{name}")
async def say_hello(name: str):
    return {"message": f"Hello {name}"}
