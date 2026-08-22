import os
from datetime import datetime

from pymongo import MongoClient
from dotenv import load_dotenv
import pandas as pd


# ==========================================================
# LOAD ENVIRONMENT VARIABLES
# ==========================================================

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI")

if not MONGO_URI:
    raise RuntimeError("❌ MONGO_URI is not set in .env")


# ==========================================================
# MONGODB CONNECTION
# ==========================================================

client = MongoClient(MONGO_URI)

db = client["MoraleDB"]

collection = db["feedback_logs"]


# ==========================================================
# INSERT FEEDBACK
# ==========================================================

def insert_feedback(feedback_dict):
    """
    Save one analyzed employee feedback record to MongoDB.
    """

    try:

        # Add timestamp if not already present
        if "Date" not in feedback_dict:
            feedback_dict["Date"] = datetime.utcnow()

        result = collection.insert_one(feedback_dict)

        print(
            f"✅ Successfully saved to MongoDB! "
            f"ID: {result.inserted_id}"
        )

        return True

    except Exception as e:

        print(f"❌ Failed to save to database: {e}")

        return False


# ==========================================================
# FETCH ALL FEEDBACK
# ==========================================================

def fetch_all_feedback():
    """
    Fetch all feedback records from MongoDB
    and return them as a Pandas DataFrame.
    """

    try:

        data = list(
            collection.find(
                {},
                {"_id": 0}
            )
        )

        if not data:
            return pd.DataFrame()

        df = pd.DataFrame(data)

        # Convert Date column
        if "Date" in df.columns:

            df["Date"] = pd.to_datetime(
                df["Date"],
                errors="coerce"
            )

            df = df.sort_values(
                by="Date"
            )

        return df

    except Exception as e:

        print(f"❌ Failed to fetch feedback: {e}")

        return pd.DataFrame()


# ==========================================================
# TEST DATABASE CONNECTION
# ==========================================================

if __name__ == "__main__":

    print("🔌 Testing MongoDB Connection...")

    try:

        info = client.server_info()

        print(
            f"✅ Connected to MongoDB!"
        )

        print(
            f"MongoDB version: {info['version']}"
        )

        print(
            "Databases:",
            client.list_database_names()
        )

    except Exception as e:

        print(
            "❌ MongoDB connection failed:",
            e
        )