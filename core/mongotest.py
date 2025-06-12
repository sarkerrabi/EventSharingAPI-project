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