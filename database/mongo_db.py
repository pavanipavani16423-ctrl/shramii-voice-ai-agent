import os
from datetime import datetime, timezone
from pymongo import MongoClient
from pymongo.errors import PyMongoError

MONGODB_URI = os.getenv(
    "MONGODB_URI",
    "mongodb://localhost:27017"
)

DATABASE_NAME = "shramii_voice_ai"

client = MongoClient(MONGODB_URI, serverSelectionTimeoutMS=5000)
db = client[DATABASE_NAME]

call_transcripts = db["call_transcripts"]
extracted_details = db["extracted_details"]
agent_decision_logs = db["agent_decision_logs"]


def test_connection():
    try:
        client.admin.command("ping")
        print("MongoDB connection successful!")
        print("Database:", DATABASE_NAME)
        print("Collections:")
        for name in db.list_collection_names():
            print("-", name)
        return True
    except PyMongoError as error:
        print("MongoDB connection failed:", error)
        return False


def save_call_transcript(data):
    document = dict(data)
    document.setdefault("created_at", datetime.now(timezone.utc))
    return call_transcripts.insert_one(document).inserted_id


def save_extracted_details(data):
    document = dict(data)
    document.setdefault("created_at", datetime.now(timezone.utc))
    return extracted_details.insert_one(document).inserted_id


def save_decision_log(data):
    document = dict(data)
    document.setdefault("created_at", datetime.now(timezone.utc))
    return agent_decision_logs.insert_one(document).inserted_id


def get_human_handoff_cases():
    return list(
        agent_decision_logs.find({
            "$or": [
                {"status": "human_handoff"},
                {"decision": "human_handoff"},
                {"requires_human": True}
            ]},
            {"_id": 0}
        )
    )


if __name__ == "__main__":
    test_connection()