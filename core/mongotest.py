# from pymongo import MongoClient
# import certifi
#
# #client = MongoClient("mongodb+srv://monsarkerrabi:93NXAAH6c5YSHnpg@ac-6pmfkds.rkjmfhl.mongodb.net/?retryWrites=true&w=majority")
#
# client = MongoClient("mongodb+srv://monsarkerrabi:93NXAAH6c5YSHnpg@ac-6pmfkds.rkjmfhl.mongodb.net/?retryWrites=true&w=majority",
#     tlsCAFile=certifi.where()
# )
#
# try:
#     client.admin.command("ping")
#     print("✅ MongoDB connection successful!")
# except Exception as e:
#     print("❌ Connection failed:", e)





# from db.mongodb import db
#
# events_collection = db["events"]
# for event in events_collection.find({"location": {"$exists": False}}):
#     lat = event.get("latitude")
#     lon = event.get("longitude")
#     if lat is not None and lon is not None:
#         events_collection.update_one(
#             {"_id": event["_id"]},
#             {
#                 "$set": {
#                     "location": {
#                         "type": "Point",
#                         "coordinates": [lon, lat]
#                     }
#                 }
#             }
#         )
# print("✅ Location field added to existing events.")
