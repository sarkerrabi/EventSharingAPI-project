from pymongo import MongoClient
from core.config import settings
import certifi
client = MongoClient(settings.MONGODB_URI,tlsCAFile=certifi.where())
db = client["event_app_db"]
users_collection = db["users"]