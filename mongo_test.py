from pymongo import MongoClient
import os
from dotenv import load_dotenv

load_dotenv()

uri = os.getenv("MONGO_URI")

print("=" * 50)
print("Testing MongoDB Connection...")
print(f"URI: {uri[:50]}...")  # Only show first 50 chars for security
print("=" * 50)

if not uri:
    print("❌ MONGO_URI is empty or not found!")
    print("Make sure .env file exists and has MONGO_URI=")
    exit()

try:
    client = MongoClient(uri, serverSelectionTimeoutMS=5000)
    client.admin.command('ping')
    print("✅ SUCCESS! MongoDB is connected!")
    
    db = client.smart_dashboard
    print(f"✅ Database: {db.name}")
    print(f"✅ Collections: {db.list_collection_names()}")
    
except Exception as e:
    print(f"❌ FAILED: {e}")
    print("\nCommon fixes:")
    print("1. Check username/password in URI")
    print("2. Add your IP to Network Access in Atlas")
    print("3. Make sure cluster name is correct")
    print("4. Try local MongoDB: mongodb://localhost:27017/smart_dashboard")

print("=" * 50)